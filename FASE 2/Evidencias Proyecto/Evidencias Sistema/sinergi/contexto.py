"""Context processor: ajustes que muestran los templates (TEMPLATES en settings.py)."""
from django.conf import settings

CSS = settings.BASE_DIR / 'static' / 'css'


def _version_css(nombre):
    """Cambia cada vez que se modifica el archivo CSS: se agrega a su URL (?v=) para que el navegador
    descargue la versión nueva en vez de seguir usando la que tenía guardada en caché."""
    try:
        return str(int((CSS / nombre).stat().st_mtime))
    except OSError:
        return '1'


def ajustes(request):
    """Entrega a las plantillas los días del chat y las versiones de los CSS."""
    return {
        # Aviso en Peticiones & Chat: las conversaciones sin actividad se eliminan solas (proyectos.tasks.purgar_chats)
        'DIAS_CHAT': settings.DIAS_CHAT,
        'VERSION_CSS': _version_css('style_usuarios.css'),  # paneles y páginas internas
        'VERSION_CSS_SITIO': _version_css('style.css'),     # sitio público
    }
