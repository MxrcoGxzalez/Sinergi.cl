"""Configuración de la app asistente (chatbot de clientes)."""
from django.apps import AppConfig


class AsistenteConfig(AppConfig):
    """Registro de la app del asistente IA en Django."""
    name = 'asistente'
    verbose_name = 'Asistente IA (chatbot de clientes)'
