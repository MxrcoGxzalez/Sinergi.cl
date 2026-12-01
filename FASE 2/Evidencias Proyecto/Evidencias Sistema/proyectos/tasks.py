"""Tareas de Celery: purgas diarias, ZIP de documentos y correos de aviso."""
import logging
import os
import time
import zipfile
from datetime import timedelta
from pathlib import Path

from celery import shared_task
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from django.utils.text import slugify

from . import notificaciones
from .models import Peticion, Proyecto, RegistroActividad, SolicitudProyecto

log = logging.getLogger(__name__)


@shared_task
def purgar_archivados():
    """Diaria (CELERY_BEAT_SCHEDULE): elimina lo archivado hace más de DIAS_ARCHIVO días."""
    total = 0
    for modelo in (Proyecto, SolicitudProyecto):
        for obj in modelo.objects.vencidos():
            obj.eliminar_definitivamente(detalle=f'Automático: {settings.DIAS_ARCHIVO} días archivado')
            total += 1
    return total


@shared_task
def purgar_chats():
    """Diaria (CELERY_BEAT_SCHEDULE): elimina las peticiones sin actividad hace más de DIAS_CHAT días, con todos
    sus mensajes (CASCADE). Cuenta como actividad un mensaje nuevo o un cambio de estado (ultima_actividad), así
    una conversación en curso nunca se corta a la mitad. Deja constancia en el Registro de Actividad."""
    limite = timezone.now() - timedelta(days=settings.DIAS_CHAT)
    total = 0
    for peticion in Peticion.objects.filter(ultima_actividad__lt=limite):
        RegistroActividad.anotar('ELIMINAR', f'{peticion.codigo} {peticion.asunto}',
                                 f'Automático: {settings.DIAS_CHAT} días sin actividad ({peticion.mensajes.count()} mensajes)')
        peticion.delete()
        total += 1
    return total


# ==================== Descargar todo en ZIP (ver views.preparar_zip) ====================

VENCE_ZIP = 60 * 60  # segundos: el ZIP y su estado duran una hora


def carpeta_zip():
    """Carpeta de MEDIA donde se guardan los ZIP de descarga."""
    return Path(settings.MEDIA_ROOT) / 'descargas_zip'


@shared_task
def preparar_zip(proyecto_id, token):
    """Arma el ZIP con todos los documentos del proyecto, en su formato original. Los nombres son los mismos de
    la descarga individual; si dos se repiten, el segundo queda como "nombre (2).ext"."""
    from .views import clave_zip
    datos = cache.get(clave_zip(token))
    proyecto = Proyecto.objects.filter(pk=proyecto_id).first()
    if datos is None or proyecto is None:
        return 0
    carpeta_zip().mkdir(parents=True, exist_ok=True)
    total, usados = 0, set()
    try:
        with zipfile.ZipFile(carpeta_zip() / f'{token}.zip', 'w', zipfile.ZIP_DEFLATED) as archivo_zip:
            for documento in proyecto.documentos.order_by('fecha_subida', 'id'):
                base, ext = os.path.splitext(documento.nombre_descarga)
                nombre, n = documento.nombre_descarga, 2
                while nombre in usados:
                    nombre, n = f'{base} ({n}){ext}', n + 1
                try:
                    archivo_zip.write(documento.archivo.path, nombre)
                except FileNotFoundError:  # el registro existe pero el archivo físico no: se omite
                    continue
                usados.add(nombre)
                total += 1
        if not total:  # ningún archivo físico disponible: no se entrega un ZIP vacío
            log.warning('ZIP: el proyecto %s no tiene archivos físicos disponibles', proyecto_id)
            (carpeta_zip() / f'{token}.zip').unlink(missing_ok=True)
            cache.set(clave_zip(token), {**datos, 'estado': 'vacio'}, VENCE_ZIP)
            return 0
        cache.set(clave_zip(token), {**datos, 'estado': 'listo',
                                     'nombre': f"{slugify(f'{proyecto.codigo} {proyecto.nombre}')}-documentos.zip"},
                  VENCE_ZIP)
    except Exception:
        log.exception('ZIP: no se pudo armar el del proyecto %s', proyecto_id)
        cache.set(clave_zip(token), {**datos, 'estado': 'error'}, VENCE_ZIP)
    return total


@shared_task
def limpiar_zips():
    """Cada hora (CELERY_BEAT_SCHEDULE): borra los ZIP de más de una hora, ya descargados o abandonados."""
    limite = time.time() - VENCE_ZIP
    borrados = 0
    for archivo in carpeta_zip().glob('*.zip') if carpeta_zip().exists() else []:
        if archivo.stat().st_mtime < limite:
            archivo.unlink(missing_ok=True)
            borrados += 1
    return borrados


# ==================== Notificaciones por correo (ver notificaciones.py) ====================
# Si el SMTP falla (OSError incluye los errores de smtplib), reintenta a los 1, 2 y 4 minutos.

REINTENTOS = {'autoretry_for': (OSError,), 'retry_backoff': 60, 'max_retries': 3}


@shared_task(**REINTENTOS)
def aviso_cuenta(modelo, pk):
    """Envía en segundo plano el correo de cuenta creada."""
    return notificaciones.aviso_cuenta(modelo, pk)


@shared_task(**REINTENTOS)
def aviso_peticion(pk):
    """Envía en segundo plano el aviso de petición nueva."""
    return notificaciones.aviso_peticion(pk)


@shared_task(**REINTENTOS)
def aviso_mensaje(mensaje_id):
    """Envía en segundo plano la respuesta del equipo al cliente."""
    return notificaciones.aviso_mensaje(mensaje_id)


@shared_task(**REINTENTOS)
def aviso_avance(proyecto_id, desde_id):
    """Envía el resumen de avance agrupado, liberando antes su clave de caché."""
    # Libera la clave antes de leer la bitácora: lo que se anote desde ahora programa el siguiente correo
    cache.delete(notificaciones.clave_avance(proyecto_id))
    return notificaciones.aviso_avance(proyecto_id, desde_id)
