"""Configuración de la app usuarios."""
from django.apps import AppConfig


class UsuariosConfig(AppConfig):
    """Registro de la app usuarios en Django."""
    name = 'usuarios'

    def ready(self):
        """Carga la señal que marca la sesión SuperAdmin al iniciar la app."""
        from . import superadmin  # noqa: F401  (registra la señal que marca la sesión SuperAdmin)
