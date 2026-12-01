from django.apps import AppConfig


class UsuariosConfig(AppConfig):
    name = 'usuarios'

    def ready(self):
        from . import superadmin  # noqa: F401  (registra la señal que marca la sesión SuperAdmin)
