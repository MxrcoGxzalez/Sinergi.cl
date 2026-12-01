"""Registro de la app proyectos en Django."""
from django.apps import AppConfig


class ProyectosConfig(AppConfig):
    """Configuración de la app proyectos."""
    name = 'proyectos'

    def ready(self):
        """Carga las señales de avisos por correo al iniciar la app."""
        from . import notificaciones  # noqa: F401  registra las señales de los avisos por correo
