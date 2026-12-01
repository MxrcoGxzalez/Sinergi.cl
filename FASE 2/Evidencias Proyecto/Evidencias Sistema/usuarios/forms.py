"""Formularios de empresas, cuentas de personal y clientes, y Mi perfil."""
from django import forms
from django.contrib.auth.password_validation import validate_password

from proyectos.forms import _estilizar
from .models import Cliente, CustomUser, Empresa, nombre_usuario_ocupado, normalizar_rut

CAMPOS_PERSONAL = ['username', 'first_name', 'last_name', 'email', 'role']
CAMPOS_CLIENTE = ['username', 'first_name', 'last_name', 'email', 'empresa']


class EmpresaForm(forms.ModelForm):
    """Formulario para crear o editar una empresa mandante."""
    class Meta:
        """Campos de la empresa que se muestran en el formulario."""
        model = Empresa
        fields = ['razon_social', 'rut', 'giro', 'direccion', 'telefono', 'email', 'activa']
        labels = {'activa': 'Empresa activa'}

    def __init__(self, *args, **kwargs):
        """Agrega la ayuda del RUT y aplica los estilos."""
        super().__init__(*args, **kwargs)
        self.fields['rut'].help_text = 'Opcional. Ej: 76.123.456-7'
        _estilizar(self)

    def clean_razon_social(self):
        """Normaliza espacios y evita razones sociales repetidas."""
        nombre = ' '.join(self.cleaned_data['razon_social'].split())
        if Empresa.objects.filter(razon_social__iexact=nombre).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Ya existe una empresa con esa razón social.')
        return nombre

    def clean_rut(self):
        """Normaliza y valida el RUT si se ingresó."""
        rut = self.cleaned_data.get('rut')
        return normalizar_rut(rut) if rut else None


class UsuarioUnicoMixin:
    """El nombre de usuario no puede existir en ninguna de las dos tablas (login único)."""

    def clean_username(self):
        """Rechaza el nombre de usuario si ya existe en alguna de las dos tablas."""
        username = self.cleaned_data['username']
        if nombre_usuario_ocupado(username, excluir=self.instance if self.instance.pk else None):
            raise forms.ValidationError('Ya existe una cuenta (cliente o personal) con ese nombre de usuario.')
        return username


class EmpresaClienteMixin:
    """Empresa del cliente: se elige una existente o se escribe una nueva (se crea, o se
    reutiliza si ya existe con esa razón social), así no hay que registrarla en otro paso."""

    def _preparar_empresa(self):
        """Limita la lista a empresas activas y pone 'nueva empresa' justo después."""
        self.fields['empresa'].queryset = Empresa.objects.filter(activa=True)
        if 'nueva_empresa' in self.fields:
            orden = list(self.fields)
            orden.remove('nueva_empresa')
            orden.insert(orden.index('empresa') + 1, 'nueva_empresa')
            self.order_fields(orden)

    def clean(self):
        """Exige elegir una empresa o escribir una nueva."""
        datos = super().clean()
        if not datos.get('empresa') and not datos.get('nueva_empresa', '').strip():
            self.add_error('empresa', 'Los clientes deben tener una empresa asociada.')
        return datos

    def save(self, commit=True):
        """Asigna la empresa nueva (o la existente con ese nombre) antes de guardar."""
        cliente = super().save(commit=False)
        nombre = ' '.join(self.cleaned_data.get('nueva_empresa', '').split())
        if not cliente.empresa_id and nombre:
            cliente.empresa = (Empresa.objects.filter(razon_social__iexact=nombre).first()
                               or Empresa.objects.create(razon_social=nombre))
        if commit:
            cliente.save()
        return cliente


class EdicionCuentaMixin:
    """Si cambia el correo, deja de estar verificado. `reiniciar_2fa` (solo el admin) lo desactiva:
    celular perdido; la persona lo vuelve a activar desde su perfil."""

    def save(self, commit=True):
        """Desmarca el correo verificado si cambió y reinicia el 2FA si se pidió."""
        if 'email' in self.changed_data:
            self.instance.email_verificado = False
        if self.cleaned_data.get('reiniciar_2fa'):
            self.instance.totp_secreto = ''
        return super().save(commit)


def _campo_reiniciar_2fa():
    """Crea la casilla opcional para reiniciar el 2FA."""
    return forms.BooleanField(
        label='Reiniciar 2FA', required=False,
        help_text='Si perdió o cambió su celular: se desactiva y podrá activarlo de nuevo desde su perfil.')


class NuevaPasswordMixin:
    """Edición: contraseña opcional. Se guarda con el hash configurado (Argon2id)."""

    def clean_nueva_password(self):
        """Valida la nueva contraseña si se escribió."""
        password = self.cleaned_data.get('nueva_password')
        if password:
            validate_password(password, self.instance)
        return password

    def save(self, commit=True):
        """Guarda la nueva contraseña con hash si se escribió."""
        cuenta = super().save(commit=False)
        if self.cleaned_data.get('nueva_password'):
            cuenta.set_password(self.cleaned_data['nueva_password'])
        if commit:
            cuenta.save()
        return cuenta


class AltaSinContrasenaMixin:
    """Cuenta nueva SIN contraseña: queda pendiente de activación y la persona define la suya desde el enlace
    que le llega por correo (usuarios/activacion.py). El admin nunca escribe ni conoce la contraseña.
    Por eso el correo es obligatorio."""

    def _preparar_correo(self):
        """Hace obligatorio el correo y explica para qué se usa."""
        self.fields['email'].required = True
        self.fields['email'].help_text = 'Aquí llegará el enlace para que cree su contraseña (vale 48 horas, un solo uso).'

    def save(self, commit=True):
        """Guarda la cuenta con contraseña inutilizable hasta que se active."""
        cuenta = super().save(commit=False)
        cuenta.set_unusable_password()  # aleatoria e inutilizable: nadie entra hasta activar la cuenta
        if commit:
            cuenta.save()
        return cuenta


def _campo_nueva_password():
    """Crea el campo opcional de nueva contraseña."""
    return forms.CharField(
        label='Nueva contraseña', required=False, strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text='Déjala en blanco para mantener la actual.',
    )


class PersonalCrearForm(UsuarioUnicoMixin, AltaSinContrasenaMixin, forms.ModelForm):
    """Alta de personal Sinergi (empleado o admin de la página) desde el panel web, sin contraseña
    (activación por correo). Nunca expone is_staff / is_superuser."""

    class Meta:
        """Modelo y campos del alta de personal."""
        model = CustomUser
        fields = CAMPOS_PERSONAL

    def __init__(self, *args, **kwargs):
        """Hace obligatorio el correo y aplica los estilos."""
        super().__init__(*args, **kwargs)
        self._preparar_correo()
        _estilizar(self)


class ClienteCrearForm(UsuarioUnicoMixin, EmpresaClienteMixin, AltaSinContrasenaMixin, forms.ModelForm):
    """Alta de una cuenta de cliente (tabla Cliente) desde el panel o desde una solicitud web, sin contraseña
    (activación por correo)."""

    nueva_empresa = forms.CharField(label='…o registrar empresa nueva', max_length=150, required=False,
                                    help_text='Solo si no aparece en la lista anterior.')

    class Meta:
        """Modelo y campos del alta de cliente."""
        model = Cliente
        fields = CAMPOS_CLIENTE

    def __init__(self, *args, **kwargs):
        """Prepara la empresa y el correo, y aplica los estilos."""
        super().__init__(*args, **kwargs)
        self._preparar_empresa()
        self._preparar_correo()
        _estilizar(self)



class PersonalEditarForm(EdicionCuentaMixin, UsuarioUnicoMixin, NuevaPasswordMixin, forms.ModelForm):
    """Formulario para que el admin edite una cuenta del personal."""
    nueva_password = _campo_nueva_password()
    reiniciar_2fa = _campo_reiniciar_2fa()

    class Meta:
        """Modelo y campos de la edición de personal."""
        model = CustomUser
        fields = CAMPOS_PERSONAL + ['is_active']
        labels = {'is_active': 'Cuenta activa'}

    def __init__(self, *args, **kwargs):
        """Aplica los estilos del panel al formulario."""
        super().__init__(*args, **kwargs)
        _estilizar(self)


class ClienteEditarForm(EdicionCuentaMixin, UsuarioUnicoMixin, EmpresaClienteMixin, NuevaPasswordMixin, forms.ModelForm):
    """Formulario para que el admin edite una cuenta de cliente."""
    nueva_password = _campo_nueva_password()
    reiniciar_2fa = _campo_reiniciar_2fa()

    class Meta:
        """Modelo y campos de la edición de cliente."""
        model = Cliente
        fields = CAMPOS_CLIENTE + ['is_active']

    def __init__(self, *args, **kwargs):
        """Prepara la elección de empresa y aplica los estilos."""
        super().__init__(*args, **kwargs)
        self._preparar_empresa()
        _estilizar(self)


class ClienteExistenteForm(forms.Form):
    """Formulario para elegir un cliente activo ya registrado."""
    cliente = forms.ModelChoiceField(
        queryset=(Cliente.objects.filter(is_active=True)
                  .select_related('empresa').order_by('empresa__razon_social', 'username')),
        label='Cliente existente',
    )

    def __init__(self, *args, **kwargs):
        """Aplica los estilos del panel al formulario."""
        super().__init__(*args, **kwargs)
        _estilizar(self)


# ==================== MI PERFIL (usuarios/perfil.py) ====================

class FotoPerfilForm(forms.Form):
    """Formulario para subir una nueva foto de perfil."""
    foto = forms.ImageField(label='Nueva foto', help_text='JPG, PNG o WEBP, máximo 5 MB.')

    def clean_foto(self):
        """Rechaza fotos de más de 5 MB o que no sean JPG, PNG o WEBP."""
        foto = self.cleaned_data['foto']
        if foto.size > 5 * 1024 * 1024:
            raise forms.ValidationError('La foto no puede superar los 5 MB.')
        if foto.image.format not in ('JPEG', 'PNG', 'WEBP'):  # contenido real, no la extensión
            raise forms.ValidationError('Formato no permitido. Usa JPG, PNG o WEBP.')
        return foto


class DatosPerfilForm(EdicionCuentaMixin, UsuarioUnicoMixin, forms.ModelForm):
    """Datos propios. Empleado: solo su nombre. Admin: también usuario y correo."""

    class Meta:
        """Modelo y campos de los datos propios del personal."""
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        """Quita usuario y correo si no es admin, y aplica los estilos."""
        super().__init__(*args, **kwargs)
        if not self.instance.es_admin:
            del self.fields['username'], self.fields['email']
        _estilizar(self)
