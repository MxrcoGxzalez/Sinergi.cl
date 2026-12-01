"""Activación de cuentas nuevas por enlace (usuarios/activacion.py): el admin crea la cuenta sin contraseña y la
persona define la suya desde el correo. Enlace de un solo uso que vence en 48 horas."""
import re
from datetime import datetime, timedelta
from unittest import mock

from django.core import mail
from django.test import override_settings
from django.urls import reverse

from proyectos.models import RegistroActividad, SolicitudProyecto
from sinergi.pruebas import TestCase
from .activacion import TokenActivacion
from .models import Cliente, CustomUser, Empresa

CLAVE = 'Clave-segura-123'
NUEVA = 'Mi-clave-propia-789'


@override_settings(SITIO_URL='https://sinergi.test', CELERY_TASK_ALWAYS_EAGER=True)
class ActivacionCuentaTests(TestCase):
    """Pruebas del alta sin contraseña y la activación por enlace."""

    def setUp(self):
        """Crea un admin y una empresa, y vacía el buzón de prueba."""
        self.admin = CustomUser.objects.create_user('jefa', password=CLAVE, role='ADMIN', email='jefa@sinergi.cl')
        self.empresa = Empresa.objects.create(razon_social='Bodegas SpA')
        mail.outbox.clear()

    def crear(self, tipo='cliente', **datos):
        """Crea una cuenta desde el panel del admin y cierra su sesión."""
        self.client.force_login(self.admin)
        base = {'cliente': {'empresa': self.empresa.id}, 'personal': {'role': 'EMPLEADO'}}[tipo]
        with self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(reverse('crear_usuario', args=[tipo]), {**base, **datos})
        self.client.logout()
        return r

    def enlace(self, correo=None):
        """Extrae la ruta de activación del último correo (o del indicado)."""
        correo = correo or mail.outbox[-1]
        return re.search(r'https://sinergi\.test(/usuarios/activar/\S+/)', correo.body).group(1)

    def entrar(self, usuario, clave):
        """Intenta iniciar sesión con usuario y contraseña."""
        return self.client.post(reverse('login'), {'username': usuario, 'password': clave, 'siguiente': '/'})

    def test_flujo_completo_desde_una_solicitud_web(self):
        sol = SolicitudProyecto.objects.create(nombre_contacto='Roberto Salas', empresa='Bodegas SpA',
                                               email='rsalas@bodegas.cl', descripcion='Clima de bodega de 2.000 m2')
        self.client.force_login(self.admin)
        with self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(reverse('proyectos:asignar_solicitud', args=[sol.id]), {
                'accion': 'nuevo', 'username': 'rsalas', 'first_name': 'Roberto', 'last_name': 'Salas',
                'email': 'rsalas@bodegas.cl', 'empresa': self.empresa.id})
        self.assertEqual(r.status_code, 302)
        self.client.logout()
        cliente = Cliente.objects.get(username='rsalas')
        self.assertTrue(cliente.pendiente_activacion)
        self.assertEqual(mail.outbox[-1].to, ['rsalas@bodegas.cl'])

        # Sin activar no puede entrar con ninguna contraseña
        self.entrar('rsalas', '')
        self.assertNotIn('_auth_user_id', self.client.session)

        # El enlace muestra su usuario y le deja crear su contraseña
        url = self.enlace()
        self.assertContains(self.client.get(url), 'rsalas')
        r = self.client.post(url, {'new_password1': NUEVA, 'new_password2': NUEVA})
        self.assertRedirects(r, f"{reverse('inicio')}?login=1", fetch_redirect_response=False)
        cliente.refresh_from_db()
        self.assertFalse(cliente.pendiente_activacion)
        self.assertTrue(cliente.password.startswith('argon2$argon2id$'))
        self.assertTrue(cliente.email_verificado)  # abrió el enlace de su correo
        self.assertTrue(RegistroActividad.objects.filter(cliente=cliente, detalle__startswith='Cuenta activada').exists())

        # Un solo uso: el mismo enlace ya no sirve
        self.assertEqual(self.client.get(url).status_code, 400)
        # Y ahora entra con su contraseña
        self.entrar('rsalas', NUEVA)
        self.assertIn('_auth_user_id', self.client.session)

    def test_contrasena_debil_se_rechaza_y_el_enlace_sigue_valiendo(self):
        self.crear(username='ana', email='ana@bodegas.cl')
        url = self.enlace()
        r = self.client.post(url, {'new_password1': '123', 'new_password2': '123'})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(Cliente.objects.get(username='ana').pendiente_activacion)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_el_enlace_vence_a_las_48_horas(self):
        self.crear(username='ana', email='ana@bodegas.cl')
        url = self.enlace()
        with mock.patch.object(TokenActivacion, '_now', return_value=datetime.now() + timedelta(hours=49)):
            self.assertEqual(self.client.get(url).status_code, 400)
        with mock.patch.object(TokenActivacion, '_now', return_value=datetime.now() + timedelta(hours=47)):
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_personal_tambien_se_activa_por_enlace(self):
        self.crear('personal', username='tecnico', email='tecnico@sinergi.cl')
        tecnico = CustomUser.objects.get(username='tecnico')
        self.assertTrue(tecnico.pendiente_activacion)
        url = self.enlace()
        self.assertIn('/activar/personal/', url)
        self.client.post(url, {'new_password1': NUEVA, 'new_password2': NUEVA})
        self.entrar('tecnico', NUEVA)
        self.assertIn('_auth_user_id', self.client.session)

    def test_el_correo_es_obligatorio_al_crear(self):
        r = self.crear(username='sincorreo')
        self.assertContains(r, 'Este campo es requerido')
        self.assertFalse(Cliente.objects.filter(username='sincorreo').exists())

    def test_reenviar_invalida_el_enlace_anterior(self):
        self.crear(username='ana', email='ana@bodegas.cl')
        viejo = self.enlace()
        ana = Cliente.objects.get(username='ana')
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(f"{reverse('dashboard')}?tab=usuarios"), 'Pendiente de activación')
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse('reenviar_activacion', args=['cliente', ana.id]))
        self.client.logout()
        nuevo = self.enlace()
        self.assertNotEqual(viejo, nuevo)
        self.assertEqual(self.client.get(viejo).status_code, 400)
        self.assertEqual(self.client.get(nuevo).status_code, 200)

    def test_solo_el_admin_reenvia_y_solo_cuentas_pendientes(self):
        self.crear(username='ana', email='ana@bodegas.cl')
        ana = Cliente.objects.get(username='ana')
        url = reverse('reenviar_activacion', args=['cliente', ana.id])
        empleado = CustomUser.objects.create_user('ing', password=CLAVE, role='EMPLEADO')
        self.client.force_login(empleado)
        self.assertEqual(self.client.post(url).status_code, 403)

        activa = Cliente.objects.create_user('activa', password=CLAVE, empresa=self.empresa, email='a@b.cl')
        self.client.force_login(self.admin)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse('reenviar_activacion', args=['cliente', activa.id]))
        self.assertEqual(mail.outbox, [])  # ya tiene contraseña: no se envía nada
        activa.refresh_from_db()
        self.assertTrue(activa.check_password(CLAVE))

    def test_enlace_de_un_cliente_no_activa_al_personal_con_el_mismo_id(self):
        self.crear(username='ana', email='ana@bodegas.cl')
        url = self.enlace().replace('/activar/cliente/', '/activar/personal/')
        self.assertEqual(self.client.get(url).status_code, 400)
        self.assertEqual(self.client.get('/usuarios/activar/cliente/xx/token-falso/').status_code, 400)
