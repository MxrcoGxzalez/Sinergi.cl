from django.apps import AppConfig


class ProyectosConfig(AppConfig):
    name = 'proyectos'

    def ready(self):
        from . import notificaciones  # noqa: F401  registra las señales de los avisos por correo
