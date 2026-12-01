"""Vistas de login, 2FA, panel por rol y gestión de usuarios."""
import time

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, load_backend, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.conf import settings
from django.db.models import Count, ProtectedError, Q
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from proyectos import notificaciones
from proyectos.models import Proyecto, Documento, RegistroActividad, SolicitudProyecto
from proyectos.views import _bandeja, _proyectos_editables, _volver_panel, a_pestana
from .forms import ClienteCrearForm, ClienteEditarForm, EmpresaForm, PersonalCrearForm, PersonalEditarForm
from . import dos_factores
from .models import Cliente, CustomUser, Empresa
from sinergi.seguridad import ip_cliente, log, registrar, superado, ventana_interna
from web import noticias

# Fuerza bruta: tras N fallos se bloquea el login desde esa IP durante la ventana.
MAX_FALLOS_USUARIO = 5    # por IP + usuario
MAX_FALLOS_IP = 20        # por IP, contra cualquier usuario (credential stuffing)
MAX_FALLOS_2FA = 5        # códigos de 6 dígitos incorrectos por cuenta
VENTANA_BLOQUEO = 60 * 15  # segundos

# Login en dos pasos (solo con 2FA activado): contraseña correcta -> datos en la sesión -> código
SESION_2FA = '2fa_pendiente'
VENCE_2FA = 60 * 5  # segundos para ingresar el código


def vista_login(request):
    """
    Procesa el inicio de sesión desde el modal en el header (base_paginas.html).
    Si es exitoso, va a 'dashboard'.
    Si falla, se queda en la misma página con el modal abierto.
    """
    if request.method == 'POST':
        usuario = request.POST.get('username', '')[:150]
        clave = request.POST.get('password', '')
        ip = ip_cliente(request)
        clave_usuario, clave_ip = f'login:u:{ip}:{usuario.lower()}', f'login:ip:{ip}'

        if superado(clave_usuario, MAX_FALLOS_USUARIO) or superado(clave_ip, MAX_FALLOS_IP):
            log.warning('Login bloqueado por fuerza bruta: ip=%s usuario=%s', ip, usuario)
            return render(request, 'bloqueo.html', {'minutos': VENTANA_BLOQUEO // 60}, status=429)

        # 1. Obtener la página en la que estaba el usuario (solo rutas de este mismo sitio:
        #    evita redirecciones abiertas hacia dominios maliciosos)
        siguiente = request.POST.get('siguiente') or request.META.get('HTTP_REFERER') or '/'
        if not url_has_allowed_host_and_scheme(siguiente, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
            siguiente = '/'

        user = authenticate(request, username=usuario, password=clave)

        if user is not None:
            cache.delete(clave_usuario)
            if not user.tiene_2fa:
                return _iniciar_sesion(request, user, user.backend)
            # Con 2FA activado la sesión NO se abre hasta validar el código de 6 dígitos (vista_2fa).
            # Mientras tanto no está autenticado: ninguna vista ni /admin/ lo deja pasar.
            request.session[SESION_2FA] = {'backend': user.backend, 'id': user.pk, 'vence': time.time() + VENCE_2FA}
            return redirect('login_2fa')
        else:
            registrar(clave_usuario, VENTANA_BLOQUEO)
            registrar(clave_ip, VENTANA_BLOQUEO)
            log.warning('Login fallido: usuario=%s ip=%s', usuario, ip)
            messages.error(request, 'Usuario o contraseña incorrectos. Intenta nuevamente.')

            # Limpiar parámetros previos si existieran y agregar login_error=1
            base_url = siguiente.split('?')[0]
            return redirect(f"{base_url}?login_error=1")

    # GET a /login/ (p. ej. sesión expirada o @login_required): inicio con el modal de acceso abierto
    return redirect(f"{reverse('inicio')}?login=1")


def _iniciar_sesion(request, user, backend):
    """Abre la sesión, la registra en el log y va al panel."""
    login(request, user, backend)  # rota el ID de sesión (anti session fixation)
    log.info('Login correcto: usuario=%s ip=%s', user.username, ip_cliente(request))
    return redirect('dashboard')


def vista_2fa(request):
    """Paso 2 del login de quien activó el 2FA en su perfil: código de 6 dígitos de la app."""
    pendiente = request.session.get(SESION_2FA)
    user = None
    if pendiente and time.time() < pendiente['vence']:
        # Mismo backend (misma tabla) que validó la contraseña. None si la cuenta se desactivó.
        user = load_backend(pendiente['backend']).get_user(pendiente['id'])
    if user is None or not user.tiene_2fa:
        request.session.pop(SESION_2FA, None)
        messages.error(request, 'La verificación expiró. Ingresa nuevamente tu usuario y contraseña.')
        return redirect('login')

    clave_fallos = dos_factores.clave_fallos(user)  # por cuenta: con la contraseña no se prueban códigos sin fin
    if superado(clave_fallos, MAX_FALLOS_2FA):
        request.session.pop(SESION_2FA, None)
        log.warning('2FA bloqueado por fuerza bruta: usuario=%s ip=%s', user.username, ip_cliente(request))
        return render(request, 'bloqueo.html', {'minutos': VENTANA_BLOQUEO // 60}, status=429)

    error = None
    if request.method == 'POST':
        if dos_factores.usar_codigo(user, request.POST.get('codigo', '')):
            del request.session[SESION_2FA]
            cache.delete(clave_fallos)
            return _iniciar_sesion(request, user, pendiente['backend'])
        registrar(clave_fallos, VENTANA_BLOQUEO)
        log.warning('Código 2FA incorrecto: usuario=%s ip=%s', user.username, ip_cliente(request))
        error = 'Código incorrecto o vencido. Ingresa el código que muestra la app en este momento.'

    return render(request, 'login_2fa.html', {'error': error})

def _resumen_obras(proyectos):
    """Cuadro 2x2 de la pestaña Inicio. Las 3 categorías suman el total:
    completados = Finalizado · en curso = En Curso con avance > 0 % · pendientes = sin iniciar (En Curso con
    0 %) o Pausado."""
    completados = en_curso = pendientes = 0
    for p in proyectos:
        if p.estado == 'Finalizado':
            completados += 1
        elif p.estado == 'En Curso' and p.porcentaje_avance > 0:
            en_curso += 1
        else:
            pendientes += 1
    return {'total': completados + en_curso + pendientes, 'completados': completados,
            'en_curso': en_curso, 'pendientes': pendientes}


@login_required(login_url='login')
def dashboard(request):
    """Panel según el rol (cliente, empleado o admin) con sus proyectos y datos."""
    peticiones = _bandeja(request.user)  # bandeja "Peticiones & Chat" de cualquiera de los tres paneles
    no_leidas = sum(p.no_leida for p in peticiones)

    # 1. CLIENTE
    if request.user.role == 'CLIENTE':
        proyectos_del_cliente = (Proyecto.objects.activos().filter(cliente=request.user)
                                 .select_related('empleado_encargado', 'cliente', 'empresa')
                                 .prefetch_related('documentos', 'actualizaciones', 'fases__subfases'))

        contexto = {
            'proyectos': proyectos_del_cliente,
            'solicitudes': (SolicitudProyecto.objects.activos().filter(cliente=request.user)
                            .select_related('proyecto')),
            'peticiones': peticiones,
            'peticiones_no_leidas': no_leidas,
            'resumen': _resumen_obras(proyectos_del_cliente),
        }
        return render(request, 'usuario_cliente.html', contexto)

    # 2. EMPLEADO
    elif request.user.role == 'EMPLEADO':
        proyectos_del_empleado = (Proyecto.objects.activos().filter(empleado_encargado=request.user)
                                  .select_related('cliente', 'empresa', 'empleado_encargado')
                                  .prefetch_related('documentos__subido_por', 'actualizaciones', 'fases__subfases'))
        contexto = {'proyectos': proyectos_del_empleado, 'resumen': _resumen_obras(proyectos_del_empleado),
                    'peticiones': peticiones, 'peticiones_no_leidas': no_leidas}
        return render(request, 'usuario_empresa.html', contexto)

    # 3. ADMIN (admin de la empresa y superusuario Django; ambos tienen role ADMIN)
    elif request.user.role == 'ADMIN':
        proyectos_todos = (Proyecto.objects.activos()
                           .select_related('cliente', 'empresa', 'empleado_encargado').prefetch_related('documentos'))
        solicitudes = SolicitudProyecto.objects.activos()
        resumen = _resumen_obras(proyectos_todos)  # recorre la lista una vez; los totales salen de ahí

        contexto = {
            'total_proyectos': resumen['total'],
            'proyectos_activos': sum(p.estado == 'En Curso' for p in proyectos_todos),
            'total_clientes': Cliente.objects.filter(is_active=True).count(),
            'proyectos': proyectos_todos,
            'resumen': resumen,
            'administradores': _usuarios_gestionables(request.user).filter(role='ADMIN').order_by('username'),
            'empleados': _usuarios_gestionables(request.user).filter(role='EMPLEADO').order_by('username'),
            'clientes': _usuarios_gestionables(request.user, 'cliente').select_related('empresa'),
            'empresas': Empresa.objects.annotate(
                n_clientes=Count('clientes', distinct=True),
                n_proyectos=Count('proyectos', filter=Q(proyectos__archivado_en__isnull=True), distinct=True)),
            'solicitudes_pendientes': solicitudes.filter(estado=SolicitudProyecto.PENDIENTE).select_related('cliente'),
            'solicitudes_revisadas': (solicitudes.exclude(estado=SolicitudProyecto.PENDIENTE)
                                      .select_related('cliente', 'revisada_por', 'proyecto')),
            'proyectos_archivados': Proyecto.objects.archivados().select_related('cliente', 'empresa', 'archivado_por'),
            'solicitudes_archivadas': SolicitudProyecto.objects.archivados().select_related('archivado_por'),
            'dias_archivo': settings.DIAS_ARCHIVO,
            'peticiones': peticiones,
            'peticiones_no_leidas': no_leidas,
            'actividad': RegistroActividad.objects.all()[:150],
        }
        if request.headers.get('X-En-Vivo'):
            # Refresco en vivo (_en_vivo.html y _ventana.html): solo se reemplazan las zonas data-vivo (proyectos,
            # documentos, indicadores, Inicio y bandeja). Lo que solo usan otras pestañas no se consulta.
            for clave in ('administradores', 'empleados', 'clientes', 'empresas', 'solicitudes_pendientes',
                          'solicitudes_revisadas', 'proyectos_archivados', 'solicitudes_archivadas', 'actividad'):
                contexto[clave] = []
            return render(request, 'usuario_admin.html', contexto)
        # Curaduría del feed de noticias: todo lo guardado, marcando lo que el admin ocultó
        ocultas = noticias.ocultas()
        contexto['noticias_feed'] = [{**n, 'oculta': n['url'] in ocultas} for n in noticias.todas()]
        contexto['noticias_ocultas'] = sum(n['oculta'] for n in contexto['noticias_feed'])
        contexto['noticias_actualizado'] = noticias.actualizado()
        return render(request, 'usuario_admin.html', contexto)

    raise PermissionDenied

@require_POST  # por GET, un sitio externo podría cerrar la sesión con un <img> (CSRF)
def vista_logout(request):
    """Cierra la sesión (solo por POST) y vuelve al inicio."""
    logout(request)
    return redirect('inicio')

@login_required(login_url='login')
def actualizar_proyecto(request, proyecto_id):
    """Cambio rápido de estado (p. ej. "Marcar como Finalizado"). Empleado a cargo o admin.
    El avance no se ingresa: se calcula desde las fases."""
    if request.method == 'POST' and request.user.role in ('EMPLEADO', 'ADMIN'):
        proyecto = get_object_or_404(_proyectos_editables(request.user), id=proyecto_id)
        estado = request.POST.get('estado')
        if estado in dict(Proyecto.ESTADOS) and estado != proyecto.estado:
            proyecto.estado = estado
            proyecto.save()
            proyecto.cambio_de_estado(request.user)
            messages.success(request, f'Proyecto "{proyecto.nombre}": {estado} ({proyecto.porcentaje_avance}%).')

    # Vuelve a la pestaña de proyectos (sin ?tab= el panel abre en Inicio)
    return _volver_panel(request.user)

@login_required(login_url='login')
def eliminar_documento(request, doc_id):
    """Elimina un documento y su archivo (empleado a cargo o admin)."""
    if request.method == 'POST' and request.user.role in ('EMPLEADO', 'ADMIN'):
        documentos = Documento.objects.select_related('proyecto')
        if request.user.role == 'EMPLEADO':
            documentos = documentos.filter(proyecto__empleado_encargado=request.user, proyecto__archivado_en__isnull=True)
        documento = get_object_or_404(documentos, id=doc_id)
        RegistroActividad.anotar('ELIMINAR', f'{documento.nombre_archivo} ({documento.proyecto.codigo})', 'Documento', request)
        documento.archivo.delete()
        documento.delete()
        messages.warning(request, 'Archivo eliminado correctamente de la plataforma.')
        return a_pestana('documentos-admin' if request.user.role == 'ADMIN' else 'documentos')

    return redirect('dashboard')

# ==================== GESTIÓN DE USUARIOS (ADMIN DE LA PÁGINA) ====================
# El admin de la empresa gestiona cuentas desde su panel, sin pasar por Django Admin.
# Los superusuarios solo se gestionan desde Django Admin, y nadie se edita a sí mismo aquí.

def _usuarios_gestionables(admin, tipo='personal'):
    """Cuentas que el admin de la página puede gestionar, según la tabla: 'personal' o 'cliente'."""
    if admin.role != 'ADMIN':
        raise PermissionDenied
    if tipo == 'cliente':
        return Cliente.objects.all()
    if tipo == 'personal':
        return CustomUser.objects.filter(is_superuser=False).exclude(pk=admin.pk)
    raise Http404


FORMS_CREAR = {'cliente': ClienteCrearForm, 'personal': PersonalCrearForm}
FORMS_EDITAR = {'cliente': ClienteEditarForm, 'personal': PersonalEditarForm}


def _volver_usuarios():
    """Redirige a la pestaña Usuarios del panel."""
    return a_pestana('usuarios')


@ventana_interna
@login_required(login_url='login')
def crear_usuario(request, tipo):
    """Crea una cuenta de cliente o personal sin contraseña (solo admin)."""
    _usuarios_gestionables(request.user, tipo)
    form = FORMS_CREAR[tipo](request.POST or None, initial={'role': request.GET.get('rol')})  # ?rol= preselecciona
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()  # sin contraseña: el correo de cuenta creada lleva el enlace de activación
        RegistroActividad.anotar('CREAR', f'Usuario {usuario.username}', usuario.get_role_display(), request)
        messages.success(request, f'Usuario "{usuario.username}" creado como {usuario.get_role_display()}. '
                                  f'Le enviamos a {usuario.email} el enlace para crear su contraseña (vale 48 horas).')
        return _volver_usuarios()
    return render(request, 'panel_form.html', {
        'form': form,
        'titulo': 'Nueva Cuenta de Cliente' if tipo == 'cliente' else 'Nueva Cuenta de Personal Sinergi',
        'subtitulo': ('Usuario de la página web de una empresa mandante (tabla de clientes).' if tipo == 'cliente' else
                      'Empleado o administrador de la página (tabla del personal). No otorga acceso a Django Admin.'),
        'boton': 'Crear Usuario',
    })


@ventana_interna
@login_required(login_url='login')
def editar_usuario(request, tipo, user_id):
    """Edita una cuenta de cliente o personal (solo admin)."""
    usuario = get_object_or_404(_usuarios_gestionables(request.user, tipo), pk=user_id)
    form = FORMS_EDITAR[tipo](request.POST or None, instance=usuario)
    if request.method == 'POST' and form.is_valid():
        form.save()
        cambios = [c for c in form.changed_data if c != 'nueva_password']
        if form.cleaned_data.get('nueva_password'):
            cambios.append('contraseña')
        RegistroActividad.anotar('EDITAR', f'Usuario {usuario.username}', ', '.join(cambios), request)
        messages.success(request, f'Usuario "{usuario.username}" actualizado.')
        return _volver_usuarios()
    return render(request, 'panel_form.html', {
        'form': form,
        'titulo': f'Editar {"Cliente" if tipo == "cliente" else "Personal"}: {usuario.username}',
        'boton': 'Guardar Cambios',
    })


@login_required(login_url='login')
@require_POST
def reenviar_activacion(request, tipo, user_id):
    """Nuevo enlace de activación (el anterior venció, se perdió o se corrigió el correo). Regenerar la
    contraseña inutilizable invalida cualquier enlace enviado antes: solo vale el último."""
    usuario = get_object_or_404(_usuarios_gestionables(request.user, tipo), pk=user_id)
    if not usuario.pendiente_activacion:
        messages.error(request, f'"{usuario.username}" ya activó su cuenta.')
    elif not usuario.email or not usuario.is_active:
        messages.error(request, f'"{usuario.username}" necesita un correo y la cuenta activa para recibir el enlace. Edítala primero.')
    else:
        usuario.set_unusable_password()
        usuario.save(update_fields=['password'])
        notificaciones.avisar_cuenta(usuario)
        RegistroActividad.anotar('EDITAR', f'Usuario {usuario.username}', 'Enlace de activación reenviado', request)
        messages.success(request, f'Enviamos un nuevo enlace de activación a {usuario.email}. El anterior ya no sirve.')
    return _volver_usuarios()


@login_required(login_url='login')
@require_POST
def eliminar_usuario(request, tipo, user_id):
    """Elimina una cuenta si no tiene proyectos ni peticiones asociadas."""
    usuario = get_object_or_404(_usuarios_gestionables(request.user, tipo), pk=user_id)
    try:
        usuario.delete()
        usuario.foto.delete(save=False)
        RegistroActividad.anotar('ELIMINAR', f'Usuario {usuario.username}', usuario.get_role_display(), request)
        messages.warning(request, f'Usuario "{usuario.username}" eliminado.')
    except ProtectedError:
        messages.error(request, f'"{usuario.username}" tiene proyectos o peticiones asociadas. Desactiva la cuenta en lugar de eliminarla.')
    return _volver_usuarios()


# ==================== EMPRESAS (ADMIN DE LA PÁGINA) ====================
# No se eliminan: tienen usuarios y proyectos asociados (PROTECT). Se desactivan.

@ventana_interna
@login_required(login_url='login')
def gestionar_empresa(request, empresa_id=None):
    """Crea o edita una empresa mandante (solo admin)."""
    _usuarios_gestionables(request.user)  # solo ADMIN
    empresa = get_object_or_404(Empresa, pk=empresa_id) if empresa_id else None
    form = EmpresaForm(request.POST or None, instance=empresa)
    if request.method == 'POST' and form.is_valid():
        empresa = form.save()
        RegistroActividad.anotar('EDITAR' if empresa_id else 'CREAR', f'Empresa {empresa}', ', '.join(form.changed_data), request)
        messages.success(request, f'Empresa "{empresa}" guardada.')
        return a_pestana('empresas')
    return render(request, 'panel_form.html', {
        'form': form,
        'titulo': f'Editar Empresa: {empresa}' if empresa else 'Registrar Empresa',
        'subtitulo': 'Empresa mandante. Sus usuarios cliente y proyectos quedan asociados a ella.',
        'boton': 'Guardar Empresa',
    })
