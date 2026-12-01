"""Rutas de proyectos, control de obra, documentos, solicitudes y peticiones."""
from django.urls import path
from . import views

app_name = 'proyectos'

urlpatterns = [
    # Registro y edición de proyectos
    path('nuevo/', views.crear_proyecto, name='crear'),
    path('<int:proyecto_id>/editar/', views.editar_proyecto, name='editar'),
    # Control de obra (empleado a cargo y admin)
    path('<int:proyecto_id>/control/', views.control_proyecto, name='control'),
    path('<int:proyecto_id>/diagrama/', views.diagrama_proyecto, name='diagrama'),
    path('<int:proyecto_id>/portafolio/', views.portafolio_proyecto, name='portafolio'),
    path('<int:proyecto_id>/fases/nueva/', views.fase_form, name='fase_nueva'),
    path('<int:proyecto_id>/fases/<int:fase_id>/editar/', views.fase_form, name='fase_editar'),
    path('<int:proyecto_id>/fases/estandar/', views.cargar_fases_estandar, name='fases_estandar'),
    path('fases/<int:fase_id>/subfases/nueva/', views.subfase_form, name='subfase_nueva'),
    path('fases/<int:fase_id>/subfases/<int:subfase_id>/editar/', views.subfase_form, name='subfase_editar'),
    path('etapa/<str:tipo>/<int:pk>/<str:accion>/', views.accion_etapa, name='etapa'),
    path('documentos/subir/', views.subir_documento, name='subir_documento'),
    # Descargar todos los documentos de una obra en un ZIP (lo arma celery-worker)
    path('<int:proyecto_id>/documentos/zip/', views.preparar_zip, name='preparar_zip'),
    path('documentos/zip/<str:token>/', views.descargar_zip, name='descargar_zip'),
    # Huellas para la actualización automática de los paneles (polling)
    path('en-vivo/', views.firmas_proyectos, name='firmas'),
    # Archivar / restaurar / eliminar definitivamente (proyectos y solicitudes)
    path('archivo/<str:tipo>/<int:pk>/<str:accion>/', views.gestionar_archivo, name='archivo'),
    # Solicitudes de proyectos
    path('solicitar/', views.solicitar_proyecto, name='solicitar'),
    path('solicitudes/<int:solicitud_id>/asignar/', views.asignar_cliente_solicitud, name='asignar_solicitud'),
    path('solicitudes/<int:solicitud_id>/rechazar/', views.rechazar_solicitud, name='rechazar_solicitud'),
    # Peticiones (chat cliente <-> Sinergi)
    path('peticiones/nueva/', views.nueva_peticion, name='nueva_peticion'),
    path('peticiones/no-leidas/', views.peticiones_no_leidas, name='peticiones_no_leidas'),
    path('peticiones/<int:peticion_id>/', views.detalle_peticion, name='peticion'),
    path('peticiones/<int:peticion_id>/mensajes/', views.mensajes_peticion, name='mensajes_peticion'),
    path('peticiones/<int:peticion_id>/estado/', views.estado_peticion, name='estado_peticion'),
    path('peticiones/<int:peticion_id>/eliminar/', views.borrar_peticion, name='borrar_peticion'),  # solo para mí
    path('peticiones/mensajes/<int:mensaje_id>/editar/', views.editar_mensaje, name='editar_mensaje'),
    path('peticiones/mensajes/<int:mensaje_id>/eliminar/', views.eliminar_mensaje, name='eliminar_mensaje'),
]
