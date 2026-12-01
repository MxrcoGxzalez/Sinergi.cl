"""Descargas de documentos (todo en ZIP con Celery; los seleccionados se bajan uno a uno con la descarga de
siempre) y el resumen 2x2 de la pestaña Inicio."""
import io
import os
import shutil
import tempfile
import time
import zipfile

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse

from sinergi.pruebas import TestCase
from usuarios.models import Cliente, CustomUser, Empresa
from usuarios.views import _resumen_obras
from .models import Documento, Fase, Proyecto
from .tasks import carpeta_zip, limpiar_zips

CLAVE = 'Clave-segura-123'


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(), CELERY_TASK_ALWAYS_EAGER=True)
class DescargaZipTests(TestCase):
    """Descarga de todos los documentos de una obra en un ZIP armado por Celery."""

    @classmethod
    def tearDownClass(cls):
        """Borra la carpeta MEDIA temporal usada por las pruebas."""
        super().tearDownClass()
        shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        """Crea una obra con tres documentos, su cliente, otro cliente y el ingeniero."""
        empresa = Empresa.objects.create(razon_social='ACME')
        self.emp = CustomUser.objects.create_user('ing', password=CLAVE, role='EMPLEADO')
        self.dueno = Cliente.objects.create_user('dueno', password=CLAVE, empresa=empresa)
        self.otro = Cliente.objects.create_user('otro', password=CLAVE, empresa=empresa)
        self.obra = Proyecto.objects.create(nombre='Obra Norte', cliente=self.dueno, empleado_encargado=self.emp)
        for nombre, contenido in (('Plano', b'%PDF-1.4 uno'), ('Plano', b'%PDF-1.4 dos'), ('Memoria', b'%PDF-1.4 tres')):
            Documento.objects.create(proyecto=self.obra, nombre_archivo=nombre, subido_por=self.emp,
                                     archivo=SimpleUploadedFile('x.pdf', contenido))

    def pedir_zip(self):
        """Pide armar el ZIP de la obra de prueba."""
        return self.client.post(reverse('proyectos:preparar_zip', args=[self.obra.id]))

    def test_el_cliente_baja_todo_en_un_zip(self):
        self.client.force_login(self.dueno)
        datos = self.pedir_zip().json()
        self.assertEqual(self.client.get(datos['url'], {'estado': 1}).json(), {'estado': 'listo'})
        r = self.client.get(datos['url'])
        self.assertEqual(r.status_code, 200)
        self.assertIn(f'sng-{self.obra.id}-obra-norte-documentos.zip', r['Content-Disposition'])
        with zipfile.ZipFile(io.BytesIO(b''.join(r.streaming_content))) as z:
            self.assertEqual(sorted(z.namelist()), ['memoria.pdf', 'plano (2).pdf', 'plano.pdf'])  # sin pisarse
            self.assertEqual(z.read('plano (2).pdf'), b'%PDF-1.4 dos')

    def test_sin_archivos_fisicos_no_entrega_un_zip_vacio(self):
        for documento in self.obra.documentos.all():
            documento.archivo.delete(save=False)  # el registro queda, el archivo no
        self.client.force_login(self.dueno)
        url = self.pedir_zip().json()['url']
        self.assertEqual(self.client.get(url, {'estado': 1}).json(), {'estado': 'vacio'})
        self.assertEqual(self.client.get(url).json(), {'estado': 'vacio'})  # nada que descargar

    def test_solo_quien_tiene_acceso_y_solo_quien_lo_pidio(self):
        self.client.force_login(self.otro)
        self.assertEqual(self.pedir_zip().status_code, 404)  # obra ajena
        self.client.force_login(self.emp)
        url = self.pedir_zip().json()['url']  # el ingeniero a cargo sí puede
        self.client.force_login(self.dueno)
        self.assertEqual(self.client.get(url).status_code, 404)  # el ZIP de otro no se comparte
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)  # sin sesión -> login

    def test_obra_sin_documentos_o_metodo_get(self):
        vacia = Proyecto.objects.create(nombre='Vacía', cliente=self.dueno)
        self.client.force_login(self.dueno)
        self.assertEqual(self.client.post(reverse('proyectos:preparar_zip', args=[vacia.id])).status_code, 404)
        self.assertEqual(self.client.get(reverse('proyectos:preparar_zip', args=[self.obra.id])).status_code, 405)

    def test_panel_muestra_la_barra_de_descargas(self):
        self.client.force_login(self.dueno)
        r = self.client.get(reverse('dashboard'))
        self.assertContains(r, 'Descargar todo (ZIP)')
        self.assertContains(r, 'aria-label="Seleccionar ', count=3)  # una casilla por documento

    def test_limpieza_borra_los_zip_de_mas_de_una_hora(self):
        shutil.rmtree(carpeta_zip(), ignore_errors=True)  # MEDIA_ROOT temporal compartido por la clase
        self.client.force_login(self.dueno)
        self.pedir_zip()
        reciente, = carpeta_zip().glob('*.zip')
        viejo = carpeta_zip() / 'viejo.zip'
        viejo.write_bytes(b'x')
        hace_dos_horas = time.time() - 7200
        os.utime(viejo, (hace_dos_horas, hace_dos_horas))
        self.assertEqual(limpiar_zips(), 1)
        self.assertFalse(viejo.exists())
        self.assertTrue(reciente.exists())


class ResumenInicioTests(TestCase):
    """Cuadro resumen 2x2 de obras en la pestaña Inicio."""

    def test_cuadro_2x2_suma_el_total(self):
        cli = Cliente.objects.create_user('cli', password=CLAVE)
        en_curso = Proyecto.objects.create(nombre='Con avance', cliente=cli)
        Fase.objects.create(proyecto=en_curso, nombre='Única', estado=Fase.COMPLETADA)
        en_curso.recalcular_avance(None, 'test')
        Proyecto.objects.create(nombre='Sin iniciar', cliente=cli)                     # En Curso, 0 %
        Proyecto.objects.create(nombre='Pausada', cliente=cli, estado='Pausado')
        Proyecto.objects.create(nombre='Lista', cliente=cli, estado='Finalizado')
        resumen = _resumen_obras(Proyecto.objects.all())
        self.assertEqual(resumen, {'total': 4, 'completados': 1, 'en_curso': 1, 'pendientes': 2})
        self.client.force_login(cli)
        self.assertContains(self.client.get(reverse('dashboard')), 'Resumen de obras')
