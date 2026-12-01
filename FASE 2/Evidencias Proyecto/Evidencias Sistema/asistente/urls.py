"""Rutas de la API del chatbot de clientes."""
from django.urls import path

from .views import ChatClienteAPI

app_name = 'asistente'

# Chat del cliente: POST envía una pregunta, DELETE reinicia la conversación
urlpatterns = [
    path('cliente/', ChatClienteAPI.as_view(), name='chat_cliente'),
]
