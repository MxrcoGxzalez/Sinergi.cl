"""Optimizaciones de la auditoría: mismos resultados con menos consultas y escrituras."""
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from sinergi.pruebas import TestCase
from usuarios.models import Cliente, CustomUser, Empresa
from .models import ActualizacionProyecto, Documento, MensajePeticion, Peticion, Proyecto

CLAVE = 'Clave-segura-123'


class RendimientoTests(TestCase):
    """Consultas y escrituras optimizadas dan los mismos resultados."""

    def setUp(self):
        """Crea la empresa, un ingeniero y un cliente de prueba."""
        self.acme = Empresa.objects.create(razon_social='ACME')
        self.emp = CustomUser.objects.create_user('ing', password=CLAVE, role='EMPLEADO')
        self.cli = Cliente.objects.create_user('cli', password=CLAVE, empresa=self.acme)

    def obra(self, nombre, n_bitacora=0, n_docs=0):
        """Crea una obra con la cantidad indicada de bitácora y documentos."""
        p = Proyecto.objects.create(nombre=nombre, cliente=self.cli, empresa=self.acme, empleado_encargado=self.emp)
        for i in range(n_bitacora):
            ActualizacionProyecto.objects.create(proyecto=p, porcentaje=0, estado='En Curso', comentario=f'c{i}')
        for i in range(n_docs):
            Documento.objects.create(proyecto=p, nombre_archivo=f'd{i}', archivo=f'documentos_obras/x{p.id}_{i}.pdf')
        return p

    def test_firmas_iguales_a_contar_a_mano(self):
        obras = [self.obra('A', 3, 2), self.obra('B', 0, 0), self.obra('C', 4, 1)]
        self.client.force_login(self.cli)
        firmas = self.client.get(reverse('proyectos:firmas')).json()['firmas']
        for p in obras:
            p.refresh_from_db()
            bitacora = max(p.actualizaciones.values_list('id', flat=True), default=0)
            doc = max(p.documentos.values_list('id', flat=True), default=0)
            self.assertEqual(firmas[str(p.id)], f'{p.actualizado_en.timestamp()}:{bitacora}:{doc}:{p.documentos.count()}')

    def test_panel_del_cliente_no_crece_con_las_obras(self):
        self.obra('A', 1, 1)
        self.client.force_login(self.cli)
        self.client.get(reverse('dashboard'))  # calentamiento: la primera petición carga sesión y cachés
        with CaptureQueriesContext(connection) as una:
            self.client.get(reverse('dashboard'))
        for nombre in 'BCDE':
            self.obra(nombre, 1, 1)
        with CaptureQueriesContext(connection) as cinco:
            self.client.get(reverse('dashboard'))
        self.assertEqual(len(una), len(cinco))

    def test_refresco_en_vivo_del_admin_trae_las_mismas_zonas_con_menos_consultas(self):
        import re
        self.obra('A', 2, 1)
        admin = CustomUser.objects.create_user('jefa', password=CLAVE, role='ADMIN')
        self.client.force_login(admin)
        self.client.get(reverse('dashboard'))
        zonas = lambda html: re.findall(r'data-vivo="([^"]+)"', html)
        with CaptureQueriesContext(connection) as completo:
            r1 = self.client.get(reverse('dashboard')).content.decode()
        with CaptureQueriesContext(connection) as vivo:
            r2 = self.client.get(reverse('dashboard'), HTTP_X_EN_VIVO='1').content.decode()
        self.assertEqual(zonas(r1), zonas(r2))
        self.assertLess(len(vivo), len(completo))

    def test_marca_de_leido_solo_escribe_con_mensajes_nuevos(self):
        pet = Peticion.objects.create(cliente=self.cli, proyecto=self.obra('A'), asunto='Consulta', tipo='CONSULTA')
        MensajePeticion.objects.create(peticion=pet, autor=self.emp, texto='Hola')
        pet.marcar_leida(self.cli)
        primera = Peticion.objects.get(pk=pet.pk).leida_cliente_en
        self.assertIsNotNone(primera)
        pet.marcar_leida(self.cli)  # nada nuevo: no cambia
        self.assertEqual(Peticion.objects.get(pk=pet.pk).leida_cliente_en, primera)
        MensajePeticion.objects.create(peticion=pet, autor=self.emp, texto='Otro')
        pet.marcar_leida(self.cli)  # mensaje nuevo del personal: se actualiza y cubre el mensaje
        segunda = Peticion.objects.get(pk=pet.pk).leida_cliente_en
        self.assertGreater(segunda, primera)
        self.assertGreaterEqual(segunda, pet.mensajes.latest('fecha').fecha)
