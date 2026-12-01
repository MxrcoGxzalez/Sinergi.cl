"""
Activación de cuentas nuevas (Definición del proyecto, sección 2.1, paso 4).

1. El admin crea la cuenta (cliente o personal) con usuario y correo, SIN contraseña: queda "pendiente de
   activación" (contraseña inutilizable, nadie puede entrar con ella).
2. La señal de cuenta creada encola el correo (proyectos/notificaciones.py → Celery → SMTP) con un enlace
   personal a `activar_cuenta`.
3. La persona abre el enlace, ve su nombre de usuario y define su propia contraseña. La cuenta queda activa
   y el correo verificado (abrió el enlace que llegó a ese correo).

El enlace:
- va firmado con SECRET_KEY (PasswordResetTokenGenerator de Django): no se puede inventar ni modificar;
- vence en 48 horas (PASSWORD_RESET_TIMEOUT en settings);
- sirve UNA sola vez: la firma incluye el hash de la contraseña, así que al definirla deja de valer. También
  deja de valer si el admin reenvía otro enlace (se regenera la contraseña inutilizable) o cambia el correo.
"""
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from proyectos.models import RegistroActividad
from sinergi.seguridad import ip_cliente, log
from .forms import _estilizar
from .models import Cliente, CustomUser

TABLAS = {'cliente': Cliente, 'personal': CustomUser}


class TokenActivacion(PasswordResetTokenGenerator):
    """Token firmado de activación, separado de los demás tokens del sitio."""
    key_salt = 'usuarios.activacion.TokenActivacion'  # distinto de cualquier otro token firmado del sitio


token_activacion = TokenActivacion()


def tabla(cuenta):
    """Nombre de la tabla de la cuenta: 'cliente' o 'personal'."""
    return 'cliente' if isinstance(cuenta, Cliente) else 'personal'


def enlace(cuenta):
    """Enlace absoluto para el correo (lo arma el worker de Celery, que no tiene la petición: usa SITIO_URL)."""
    ruta = reverse('activar_cuenta', args=[tabla(cuenta), urlsafe_base64_encode(force_bytes(cuenta.pk)),
                                           token_activacion.make_token(cuenta)])
    return f"{settings.SITIO_URL.rstrip('/')}{ruta}"


def _cuenta_del_enlace(nombre_tabla, uid, token):
    """La cuenta si el enlace es válido, vigente, sin usar y la cuenta sigue activa y pendiente; si no, None."""
    try:
        cuenta = TABLAS[nombre_tabla].objects.get(pk=force_str(urlsafe_base64_decode(uid)), is_active=True)
    except (KeyError, ValueError, TypeError, OverflowError, Cliente.DoesNotExist, CustomUser.DoesNotExist):
        return None
    if cuenta.pendiente_activacion and token_activacion.check_token(cuenta, token):
        return cuenta
    return None


def activar_cuenta(request, tabla, uid, token):
    """Página del enlace. No exige sesión (es una cuenta que todavía no puede entrar): el enlace firmado es la prueba."""
    cuenta = _cuenta_del_enlace(tabla, uid, token)
    if cuenta is None:
        log.warning('Enlace de activación inválido o vencido: tabla=%s ip=%s', tabla, ip_cliente(request))
        return render(request, 'activar_cuenta.html', {'invalido': True}, status=400)

    form = SetPasswordForm(cuenta, request.POST or None)
    _estilizar(form)
    form.fields['new_password1'].label = 'Crea tu contraseña'
    form.fields['new_password2'].label = 'Repite la contraseña'
    if request.method == 'POST' and form.is_valid():
        cuenta.email_verificado = True  # abrió el enlace que llegó a su correo
        form.save()  # guarda la contraseña (Argon2id): desde aquí el enlace ya no vale
        RegistroActividad.objects.create(
            usuario=cuenta if tabla == 'personal' else None, cliente=cuenta if tabla == 'cliente' else None,
            usuario_nombre=cuenta.username, accion='EDITAR', objeto=f'Usuario {cuenta.username}',
            detalle='Cuenta activada: definió su contraseña', ip=ip_cliente(request))
        log.info('Cuenta activada: usuario=%s ip=%s', cuenta.username, ip_cliente(request))
        messages.success(request, f'Tu cuenta quedó activada. Ingresa con tu usuario "{cuenta.username}" y tu nueva contraseña.')
        return redirect(f"{reverse('inicio')}?login=1")

    return render(request, 'activar_cuenta.html', {'cuenta': cuenta, 'form': form})
