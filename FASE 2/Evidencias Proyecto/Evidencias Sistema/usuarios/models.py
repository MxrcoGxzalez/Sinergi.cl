"""Modelos de empresas, personal Sinergi y clientes (dos tablas de usuarios)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Lower
from django.urls import reverse
from django.utils import timezone


def normalizar_rut(valor):
    """'12.345.678-k' -> '12345678-K'. Valida el dígito verificador (módulo 11)."""
    rut = valor.replace('.', '').replace('-', '').replace(' ', '').upper()
    cuerpo, dv = rut[:-1], rut[-1:]
    if not cuerpo.isdigit() or not 7 <= len(cuerpo) <= 8:
        raise ValidationError('RUT inválido. Formato esperado: 12.345.678-9')
    suma, factor = 0, 2
    for digito in reversed(cuerpo):
        suma += int(digito) * factor
        factor = 2 if factor == 7 else factor + 1
    esperado = {11: '0', 10: 'K'}.get(11 - suma % 11, str(11 - suma % 11))
    if dv != esperado:
        raise ValidationError('RUT inválido: el dígito verificador no corresponde.')
    return f'{cuerpo}-{dv}'


class Empresa(models.Model):
    """Empresa mandante. Agrupa a sus usuarios CLIENTE y queda como registro en cada proyecto."""
    razon_social = models.CharField(max_length=150, verbose_name='Razón Social')
    rut = models.CharField(max_length=12, unique=True, null=True, blank=True, verbose_name='RUT')
    giro = models.CharField(max_length=150, blank=True)
    direccion = models.CharField(max_length=200, blank=True, verbose_name='Dirección')
    telefono = models.CharField(max_length=30, blank=True, verbose_name='Teléfono')
    email = models.EmailField(blank=True, verbose_name='Correo de contacto')
    activa = models.BooleanField(default=True)
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Orden por razón social y razón social única sin importar mayúsculas."""
        ordering = ['razon_social']
        constraints = [models.UniqueConstraint(Lower('razon_social'), name='empresa_razon_social_unica')]

    def __str__(self):
        """Muestra la razón social."""
        return self.razon_social


def nombre_usuario_ocupado(username, excluir=None):
    """Los clientes y el personal viven en tablas separadas pero comparten un solo login,
    así que un nombre de usuario no puede repetirse entre ambas. `excluir`: la cuenta que se edita."""
    ocupado = [
        modelo.objects.filter(username__iexact=username).exclude(pk=excluir.pk if isinstance(excluir, modelo) else None)
        for modelo in (CustomUser, Cliente)
    ]
    return any(qs.exists() for qs in ocupado)


class Perfil(models.Model):
    """Campos de "Mi perfil" comunes al personal y a los clientes (ver usuarios/perfil.py)."""
    # Siempre JPEG cuadrado reprocesado con nombre aleatorio; se sirve solo con sesión (perfil.foto)
    foto = models.ImageField('Foto de perfil', upload_to='fotos_perfil/', blank=True, editable=False)
    # El dueño confirmó el correo abriendo el enlace firmado. Cambiar el correo lo desmarca.
    email_verificado = models.BooleanField('Correo verificado', default=False, editable=False)
    # Doble factor opcional (ver usuarios/dos_factores.py). Vacío = desactivado. Se activa desde
    # "Mi perfil" y, si se pierde el celular, el admin lo reinicia.
    totp_secreto = models.CharField('Secreto 2FA', max_length=32, blank=True, editable=False)
    totp_ultimo_paso = models.PositiveBigIntegerField(default=0, editable=False)  # anti reutilización de códigos

    class Meta:
        """Modelo abstracto: sus campos se copian en cada tabla de usuarios."""
        abstract = True

    @property
    def tiene_2fa(self):
        """True si la cuenta tiene el 2FA activado."""
        return bool(self.totp_secreto)

    @property
    def pendiente_activacion(self):
        """Cuenta nueva que aún no define su contraseña desde el enlace del correo (usuarios/activacion.py).
        Las vistas Empleado/Cliente del SuperAdmin de demostración tampoco tienen contraseña, pero a propósito
        (solo se entra desde la sesión SuperAdmin): no cuentan como pendientes."""
        from .superadmin import nombres
        vinculadas = (nombres()['EMPLEADO'], nombres()['CLIENTE'])
        return not self.has_usable_password() and self.username not in vinculadas

    @property
    def foto_url(self):
        """URL protegida de la foto de perfil, o vacío si no tiene."""
        return reverse('foto_perfil', args=[self.foto.name.rsplit('/', 1)[-1]]) if self.foto else ''


class CustomUser(Perfil, AbstractUser):
    """Personal de Sinergi (empleados y administradores) y superusuario Django.
    Los clientes NO están aquí: tienen su propia tabla (Cliente)."""
    ROLE_CHOICES = (
        ('ADMIN', 'Administrador'),
        ('EMPLEADO', 'Empleado Sinergi'),
    )

    role = models.CharField(
        max_length=15,
        choices=ROLE_CHOICES,
        default='EMPLEADO',
        verbose_name='Rol de Usuario'
    )

    class Meta(AbstractUser.Meta):
        """Nombres en el admin y regla de que en esta tabla solo hay personal."""
        verbose_name = 'Personal Sinergi'
        verbose_name_plural = 'Personal Sinergi'
        # Regla "rol = tabla": aquí solo hay personal, garantizado por la base de datos
        constraints = [models.CheckConstraint(condition=models.Q(role__in=['ADMIN', 'EMPLEADO']),
                                              name='personal_rol_valido')]

    def save(self, *args, **kwargs):
        """Ajusta rol y acceso a /admin/ según sea superusuario, y guarda."""
        # Separación de privilegios:
        # - Superusuario Django: único con acceso a /admin/. También es ADMIN de la página.
        # - Admin de la empresa (role ADMIN): administra la página, NUNCA entra a /admin/.
        if self.is_superuser:
            self.role = 'ADMIN'
            self.is_staff = True
        else:
            self.is_staff = False
        super().save(*args, **kwargs)

    @property
    def es_admin(self):
        """True si la cuenta tiene rol ADMIN."""
        return self.role == 'ADMIN'

    def __str__(self):
        """Muestra el usuario y su rol."""
        return f"{self.username} - {self.get_role_display()}"


class ClienteManager(BaseUserManager):
    """Manager que crea clientes con la contraseña en hash."""
    def create_user(self, username, password=None, **campos):
        """Crea y guarda un cliente (sin contraseña queda inutilizable)."""
        cliente = self.model(username=username, **campos)
        cliente.set_password(password)  # sin contraseña: queda inutilizable (no puede entrar)
        cliente.save(using=self._db)
        return cliente


class Cliente(Perfil, AbstractBaseUser):
    """Usuarios de la página web (clientes de las empresas mandantes). Tabla propia, separada
    del personal de Sinergi. La contraseña usa el mismo hash (Argon2id) y el mismo login."""
    username = models.CharField('Nombre de usuario', max_length=150, unique=True,
                                validators=[UnicodeUsernameValidator()],
                                help_text='150 caracteres como máximo. Letras, dígitos y @/./+/-/_')
    first_name = models.CharField('Nombre', max_length=150, blank=True)
    last_name = models.CharField('Apellido', max_length=150, blank=True)
    email = models.EmailField('Correo', blank=True)
    # PROTECT: una empresa con clientes no se puede borrar (se desactiva)
    empresa = models.ForeignKey(Empresa, on_delete=models.PROTECT, null=True, blank=True,
                                related_name='clientes', verbose_name='Empresa')
    is_active = models.BooleanField('Cuenta activa', default=True)
    date_joined = models.DateTimeField('Fecha de alta', default=timezone.now)

    objects = ClienteManager()

    USERNAME_FIELD = 'username'
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = ['email']

    # Mismo "contrato" que el personal, para que vistas y plantillas no distingan tablas
    role = 'CLIENTE'
    is_staff = False
    is_superuser = False
    es_admin = False

    class Meta:
        """Nombres en el admin y orden por usuario."""
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['username']

    def get_role_display(self):
        """Nombre del rol del cliente."""
        return 'Cliente'

    def get_full_name(self):
        """Nombre y apellido del cliente."""
        return f'{self.first_name} {self.last_name}'.strip()

    def get_short_name(self):
        """Nombre de pila del cliente."""
        return self.first_name

    def has_perm(self, perm, obj=None):
        """Los clientes no tienen permisos de Django."""
        return False

    def has_module_perms(self, app_label):
        """Los clientes no acceden a ningún módulo de Django Admin."""
        return False

    def __str__(self):
        """Muestra el usuario y su empresa, si tiene."""
        return f"{self.username} ({self.empresa})" if self.empresa_id else self.username
