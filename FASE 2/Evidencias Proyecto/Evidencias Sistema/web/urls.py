"""Rutas del sitio público, la API de noticias y su curaduría."""
from django.urls import path
from . import views

# Páginas públicas, API de noticias y curaduría del admin
urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('servicios/', views.servicios, name='servicios'),
    path('contacto/', views.contacto, name='contacto'),
    path('proyectos/', views.proyectos, name='proyectos'),
    path('api/noticias/', views.NoticiasAPI.as_view(), name='api_noticias'),
    path('noticias/curar/', views.curar_noticia, name='curar_noticia'),  # solo admin (panel, pestaña Noticias)
]