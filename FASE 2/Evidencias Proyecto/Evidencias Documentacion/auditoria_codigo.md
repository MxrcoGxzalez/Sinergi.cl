# Auditoría de código — Plataforma Web Integral Sinergi

**Fecha:** 30-11-2026
**Alcance:** todo el código de `FASE 2/Evidencias Proyecto/Evidencias Sistema`. Incluye las apps `usuarios`, `proyectos`, `web` y `asistente`, `sinergi/`, `templates/`, `static/`, `scripts/`, Docker y la configuración.
**Objetivo:** eliminar lo que no se usa, simplificar lo duplicado o sobredimensionado y detectar problemas de rendimiento antes de pasar a producción.

**Restricción principal (no negociable):** no se puede romper ninguna función ni cambiar ningún aspecto visual. Eso incluye flujos, permisos, seguridad, correos, Celery, polling en vivo, ventanas sobrepuestas, carruseles, engranajes animados, diseño responsivo y estilos. Ante cualquier duda, el elemento no se elimina: se marca "a confirmar".

**Registro de cambios:** la aplicación de esta auditoría está en `cambios_proyecto.md`, Parte 16.

---

## 1. Cómo se hizo

- **Línea base:** antes de tocar nada, la suite completa dentro de Docker (PostgreSQL) dio **158 tests, OK** (commit `cf6cc21`).
- **Tres revisiones en paralelo, todas de solo lectura:**
  1. Plantillas y estáticos: inventario de cada plantilla y desde dónde se usa, duplicados, CSS sin uso y recursos que bloquean la carga.
  2. Python con el criterio *ponytail*: código muerto, duplicación, configuración obsoleta y restos de funciones reemplazadas.
  3. Rendimiento: consultas SQL medidas por página y rol con los datos reales (cada medición se hizo dentro de una transacción que se deshizo), costo del polling, conexiones y recursos del navegador.
- Cada hallazgo marcado como **eliminar** se volvió a verificar con una búsqueda en todo el proyecto: plantillas, tests, settings y referencias dentro de JavaScript.

## 2. Tamaño del sistema

| Parte | Archivos | Líneas |
|---|---|---|
| Plantillas HTML (incluye 2 correos) | 47 | 6.133 |
| Python de la aplicación (sin tests ni migraciones) | — | 5.120 |
| Tests | — | 2.585 |
| Migraciones | — | 1.045 |
| CSS | 2 | 699 |
| **Total** | | **≈ 15.600** |

Python tiene **387 funciones y clases, y 253 de ellas no tenían comentario** (65 %). Las plantillas tenían **291 comentarios `<!-- -->`**, que llegan al navegador y se ven con "Ver código fuente".

## 3. Hallazgos

Columnas: archivo o elemento · hallazgo · evidencia · acción propuesta · riesgo · impacto.

### 3.1 Plantillas HTML

**Inventario:**
- 2 bases: `base_paginas` (sitio público) y `base_usuarios` (páginas internas).
- 5 páginas públicas, 3 paneles (cliente, empleado y admin) y 12 páginas internas.
- 23 parciales (piezas reutilizables, con nombre que empieza en `_`) y 2 correos.
- Ninguna plantilla se carga con un nombre armado desde una variable. Todos los `include` y `extends` son literales, así que la búsqueda de huérfanas es completa.

| Elemento | Hallazgo | Evidencia | Acción | Riesgo | Impacto |
|---|---|---|---|---|---|
| `login.html` | Huérfana | Ningún `render` la usa; `vista_login` en GET redirige a `inicio?login=1`. Solo aparecía en un comentario | eliminar | bajo | −1 archivo, −36 líneas |
| Subida de documentos del cliente (4 bloques `{% comment %} DESACTIVADO` y el JS `openReplaceModal`/`closeReplaceModal`) | Función desactivada "hasta nuevo aviso"; el JS solo lo llamaban botones comentados | Búsqueda: sus únicas llamadas estaban dentro de los comentarios | eliminar (queda en git) | bajo | −71 líneas |
| Script de las 5 páginas públicas (header que se achica, aparición al hacer scroll, menú móvil y modal de login) | Copiado 5 veces | nosotros, servicios, contacto, proyectos e inicio | unificar en `base_paginas.html` | bajo | ≈ −170 líneas |
| Franja "¡Contáctanos!" previa al pie | Idéntica byte a byte en 3 páginas | nosotros, servicios y proyectos | unificar en `_banner_contacto.html` | bajo | −44 líneas |
| `switchTab`/`switchAdminTab` y `selectProjectCard`/`selectEmployeeProject` | 3 y 2 copias con el mismo cuerpo | los 3 paneles y `_inicio.html` | unificar | bajo-medio | ≈ −25 líneas |
| `<head>` y estructura de los 3 paneles | 45 líneas iguales salvo el título | `usuario_*.html` | base común `base_panel.html` | medio | ≈ −100 líneas |
| Fila de documento en los 3 paneles | Estructura casi igual; cambian las acciones por rol | `usuario_*.html` | parcial `_fila_documento.html` | medio | ≈ −38 líneas |
| Portada (hero) de las 4 subpáginas | Misma estructura con 8 diferencias | contacto, nosotros, proyectos y servicios | a confirmar: un include con 8 parámetros se lee peor | medio | ≈ −60 líneas |
| Catálogo escrito a mano | `PROYECTOS_HISTORICOS = 29` y las cifras "21" y "8" se mantienen a mano | `web/views.py`, `pagina_inicio`, `pagina_proyectos` | a confirmar (decisión de contenido) | medio | — |

### 3.2 Python

| Elemento | Hallazgo | Evidencia | Acción | Riesgo | Impacto |
|---|---|---|---|---|---|
| Bloque comentado de la subida del cliente en `dashboard`, `DocumentoClienteForm` y su import | Restos de la función desactivada | El formulario solo se usaba dentro de código comentado | eliminar | bajo | −35 líneas |
| `superadmin.cuenta_principal()` | Sin uso | 1 sola aparición (la definición) | eliminar | bajo | −3 líneas |
| Alias `ClienteNuevoForm` | Alias sin valor | 2 usos, en `proyectos/views.py` | usar `ClienteCrearForm` | bajo | −1 línea |
| `DocumentoForm`: widgets y rama CLIENTE | Los widgets no se usan porque el formulario no se dibuja; la rama CLIENTE es inalcanzable | La plantilla tiene inputs propios y `subir_documento` exige personal | eliminar | bajo | −7 líneas |
| `Proyecto.ESPECIALIDADES` | Atributo sin uso | 0 usos | eliminar | bajo | −1 línea |
| `web/admin.py` | Archivo vacío | "Register your models here" | eliminar | bajo | −1 archivo |
| Parámetro `countdown` de `_encolar` | Nunca se pasa | 3 llamadas, ninguna con ese parámetro | eliminar | bajo | −1 línea |
| `default_auto_field` | Repetido en 4 AppConfig con el mismo valor de settings | — | dejarlo solo en settings (no genera migraciones) | bajo | −4 líneas |
| Filtro de proyectos por rol | Repetido en 6 lugares | `diagrama_proyecto`, formularios y `dashboard` | usar `proyectos_visibles`/`_proyectos_editables` | medio (permisos cubiertos por tests) | una sola regla |
| `redirect(f"{reverse('dashboard')}?tab=…")` | 14 copias | búsqueda | helper común | bajo | ≈ −6 líneas |
| Bucle de estilos de formularios | 4 copias | `proyectos/forms.py` | reutilizar `_estilizar` | bajo | −6 líneas |
| `dashboard` | `_bandeja` y no leídas calculados en las 3 ramas | — | calcular una sola vez | bajo | −4 líneas |
| `editar_mensaje`/`eliminar_mensaje` | Misma validación (autor, cerrada, plazo) | — | helper común | bajo | −4 líneas |
| `RegistroActividad.anotar` | Guarda `REMOTE_ADDR`: detrás de Caddy sería la IP del proxy | `activacion.py` ya usa `ip_cliente` | usar `ip_cliente` | bajo | auditoría correcta |
| Django REST Framework (2 vistas) | Se podría reemplazar por `JsonResponse` | — | a confirmar: el DAS lo nombra y `/api/noticias/` muestra la API navegable de DRF (función visible) | medio | −1 dependencia |
| `CELERY_RESULT_BACKEND` | Ningún resultado de tarea se lee | 0 `AsyncResult` | ignorar los resultados | bajo | menos escrituras en Redis |
| Dependencias de `requirements.txt` | Las 10 directas se usan; las 17 restantes son requisitos de Celery y Django | `pip show` | mantener | — | — |

### 3.3 Estáticos (CSS, JS e imágenes)

| Elemento | Hallazgo | Evidencia | Acción | Riesgo | Impacto |
|---|---|---|---|---|---|
| `.btn-rojo` | Solo la usaba `login.html` | búsqueda | eliminar | bajo | −16 líneas |
| `.no-scrollbar`, `.stages .track`, `.chat-ch-selected`, `--color-negro` | Sin uso | Solo aparecen en el CSS | eliminar | bajo | −10 líneas |
| Las otras 125 reglas CSS y las 2 imágenes locales | En uso (incluye las clases que agrega el JS) | — | — | — | — |
| `style.css?v=5` | Versión de caché escrita a mano | `style_usuarios.css` ya usa versión automática | usar el mismo mecanismo | bajo | evita cachés viejas |

### 3.4 Rendimiento

Consultas medidas por página:

| Página | Admin | Empleado | Cliente |
|---|---|---|---|
| Panel | 18 | 9 | 12 (3 son N+1) |
| Firmas en vivo (cada 3 s) | 3 | 3 | 3 |
| Contador de no leídas (cada 30 s) | 3 | 3 | 3 |
| Chat (cada 4 s) | 6 + 1 UPDATE | 6 + 1 UPDATE | 5 + 1 UPDATE |

| Elemento | Hallazgo | Evidencia | Acción | Riesgo | Impacto |
|---|---|---|---|---|---|
| `firmas_proyectos` (`/proyectos/en-vivo/`) | Une bitácora × documentos antes de agrupar | EXPLAIN: 32 filas para 5 obras; con 100 obras, ~200.000 filas cada 3 s por admin | subconsultas por relación, misma huella | bajo | O(A×D) → O(A+D) |
| Conexión a la base (`CONN_MAX_AGE=0`) | Cada poll abre una conexión nueva | 12,8 ms por conexión contra 0,3 ms por consulta | conexiones persistentes con chequeo de salud | bajo | −40 a −50 % por poll |
| Sesiones en la base | 1 de las 3 consultas de cada poll | — | `cached_db` cuando hay Redis | bajo | −1 consulta por request |
| Panel del cliente | N+1 en `cliente` y `empresa` | 3 consultas iguales para 3 obras | `select_related` | bajo | de 12 a 9, constante con N |
| Panel admin (totales) | 2 COUNT sobre una lista ya recorrida | — | contar en memoria | bajo | −2 consultas |
| Chat | Sigue consultando con la pestaña oculta | `setInterval` sin revisar `document.hidden` | pausarlo con la pestaña oculta | bajo | 0 requests ocultos |
| Marca de leído del chat | UPDATE cada 4 s aunque no haya nada nuevo | — | escribir solo si hay mensajes nuevos del otro lado | medio | elimina casi todos esos UPDATE |
| Gunicorn (3 workers síncronos) | Una pregunta al chatbot (hasta 25 s), una subida o una descarga bloquean un worker | Con 200 usuarios el polling ocupa ~83 % de los workers | `gthread` con 4 hilos | bajo-medio | 12 requests a la vez en vez de 3 |
| Refresco en vivo y cierre de ventana | Vuelven a pedir el panel completo (admin: 18 consultas) | `_en_vivo.html`, `_ventana.html` | a confirmar: render parcial | medio | −50 a −80 % en admin |
| Login vencido | 2 redirecciones seguidas | `?next=` no se usa | a confirmar | bajo | −1 viaje |
| Carrusel de inicio | La 1ª diapositiva, fuera de pantalla, tiene `fetchpriority="high"` | Compite con la imagen principal | quitar el atributo | bajo | carga más rápida |
| Paneles | Falta el preconnect a `fonts.gstatic.com` | Las bases sí lo tienen | agregarlo | bajo | −1 viaje |
| Imagen principal de inicio | 527 KB también en celulares | medido con curl | `srcset` | bajo | −300 KB en celular |
| Estáticos en Caddy | Sin `Cache-Control` | — | a confirmar: Manifest + caché larga | medio | visitas repetidas más rápidas |

### 3.5 Fuera de alcance o por decisión del usuario (se informa, no se cambia)

| Tema | Por qué no se toca |
|---|---|
| **Tailwind por CDN** | Es el mayor bloqueo de carga: 126 KB comprimidos (407 KB sin comprimir) de JS que compila en el navegador en cada página y ventana. El usuario decidió mantenerlo (Parte 15). |
| **Foto de Unsplash `photo-1541888946425` caída (404)** | Hoy las portadas de Contacto y Servicios y una diapositiva del carrusel no muestran esa imagen. Cambiarla altera lo visual: decide el usuario. |
| **Notas internas (`MensajePeticion.interno`)** | No se crean nuevas, pero el campo puede tener datos en otras bases. Quitarlo exige una migración y por regla no se toca la estructura de la base. |
| **Subir documentos desde Django Admin** | Solo pasa por el antivirus: no valida la firma real ni el tamaño (eso está en el formulario del panel). Afecta solo al superusuario. |

## 4. Preguntas del usuario y respuestas

### ¿Cuántas páginas se borran?
**Una sola: `login.html`.** Es la página de login antigua; hoy el login es el modal del sitio público. También se borra `web/admin.py`, que no es una página sino un archivo de Python vacío. Las otras 46 plantillas están todas en uso.

### ¿Qué páginas se juntan?
"Juntar" **no reduce las páginas que ve el usuario**. Un trozo de HTML copiado igual en varias páginas pasa a un solo archivo que cada página incluye: en pantalla queda idéntico y, si se cambia, se cambia en un solo lugar.

| Qué | Dónde estaba repetido | Cómo queda |
|---|---|---|
| Script del sitio público | 5 páginas públicas | Una copia en `base_paginas.html` |
| Franja "¡Contáctanos!" | Nosotros, Servicios y Proyectos | `_banner_contacto.html` |
| Cambio de pestañas en los paneles | 3 paneles | Una función compartida |
| Encabezado y estructura de los paneles | 3 paneles | `base_panel.html` |
| Fila de cada documento | 3 paneles | `_fila_documento.html` |

La cantidad de archivos puede subir un poco (se borra uno y se crean piezas nuevas) mientras las líneas bajan. No conviene fusionar los 3 paneles en uno: quedaría un archivo gigante lleno de condiciones por rol, más riesgoso para los permisos y lo visual. Tampoco las 5 páginas públicas, porque cada una es una dirección distinta del menú.

### ¿Por qué la estructura ocupa tantas páginas HTML?
Django trabaja con **moldes y piezas**, y la cantidad de archivos es justamente lo que evita copiar código.

| Tipo | Cantidad | Por qué |
|---|---|---|
| Bases | 2 | Cada página rellena el molde en vez de repetir `<head>`, header y pie |
| Páginas públicas | 5 | Una por opción del menú (cada una es una URL) |
| Paneles | 3 | Un rol, unas pestañas |
| Páginas internas | 12 | Necesitan dirección propia: se abren desde un correo, en la ventana sobrepuesta o para imprimir |
| Parciales | 23 | Piezas que se reutilizan en varias páginas |
| Correos | 2 | Aviso en HTML y en texto |

Ejemplos: `panel_form.html` es **un solo archivo para 9 formularios** (proyecto, usuario, empresa, fase, subfase, solicitud…), y `_header_portal.html` se usa en 4 lugares. Las 10 plantillas más grandes suman ~4.100 de las ~6.100 líneas. La mayor es `pagina_inicio.html` (848 líneas), por contenido: engranajes, plano SVG, carrusel, clientes y noticias.

### ¿Cuántas líneas de código cambian?
De ≈ 15.600 líneas se quitan o simplifican **≈ 600–650**: unas 500 en plantillas, 120 en Python y 26 en CSS. Los tests y las migraciones no se tocan.

### Comentarios en el código
El usuario pidió **comentar todos los bloques** con una explicación muy breve, del tipo "(función) (comentario)": qué es y qué hace, en una línea, sin rótulos como "Qué hace:".

Criterio aplicado:
- **Python:** una línea al inicio de cada archivo, clase y función que no tenía comentario.
- **Plantillas:** comentarios de Django `{# … #}` (o `{% comment %}` si son varias líneas). No se envían al navegador, así que no cambian nada visual, no pesan y no exponen cómo funciona el sistema. Los 291 `<!-- -->` existentes se convierten a ese formato. Se dejan los comentarios condicionales de Outlook en los correos (`<!--[if mso]>`), que sí cumplen una función.
- **JavaScript y CSS:** `//` y `/* */` breves por función o por grupo de reglas.
- No se tocan las migraciones. En los tests basta una línea por grupo.

## 5. Plan de aplicación

Una etapa por commit, en la rama `auditoria-codigo`. Después de cada etapa:
1. Corren los 158 tests en Docker (deben seguir todos OK).
2. Se compara el HTML de cada pantalla y rol (visitante, cliente, empleado, administrador y SuperAdmin) contra la línea base.
3. Se toman capturas en escritorio y móvil.

| Etapa | Contenido |
|---|---|
| 1. Limpieza | `login.html`, CSS muerto, código Python muerto, subida desactivada del cliente, `web/admin.py`, configuraciones repetidas |
| 2. Rendimiento sin cambios visibles | Firmas con subconsultas, conexiones persistentes, sesiones en caché, N+1 del cliente, conteos del admin, chat en pausa con pestaña oculta, prioridad de imágenes, preconnect, IP en el registro |
| 3. Unificación sin cambiar el HTML | Script público único, banner como pieza, funciones de pestañas, helpers de Python |
| 4. Puntos de mayor riesgo | Base común de paneles, fila de documento, marca de leído condicional, refresco en vivo más liviano, gunicorn con hilos, resultados de Celery, imagen principal adaptable |
| 5. Comentarios | Comentarios breves en todo el código y conversión de `<!-- -->` a comentarios de Django |

---

## 6. Resultado de la aplicación (01-12-2026)

El usuario aprobó aplicar la auditoría completa, con comentarios muy breves ("qué es y qué hace", sin rótulos). Se trabajó en la rama `auditoria-codigo`, con un commit por etapa:

| Etapa | Commit | Resultado |
|---|---|---|
| 1. Limpieza | `8255359` | −1 plantilla huérfana, −1 archivo vacío, código y CSS sin uso eliminados (−194 líneas) |
| 2. Rendimiento | `2004512` | Firmas en vivo sin multiplicar filas, conexiones persistentes, sesiones en caché, sin N+1 en el panel del cliente, chat en pausa con la pestaña oculta |
| 3. Unificación | `a968a1e` | Script público único, franja de contacto compartida, JS de paneles único, helpers de Python (−233 líneas) |
| 4. Mayor riesgo | `f6a2e95` | `base_panel.html`, `_fila_documento.html`, refresco en vivo de 15 a 5 consultas, marca de leído condicional, gunicorn con hilos, test de rendimiento |
| 5. Comentarios | `0dd9a67`, `c75276b` | 267 comentarios `<!-- -->` pasados a comentarios de Django; 750 líneas de comentarios breves en Python, plantillas y CSS |

**Total de código (etapas 1 a 4, sin comentarios):** 36 archivos, +453 / −891 líneas (neto −438). Las plantillas pasan de 47 a 49: se borra una huérfana y se crean tres piezas compartidas.

**Verificación en cada etapa:**
- Tests en Docker: de 158 a 162 OK (se agregan 4 de rendimiento).
- HTML de 132 pantallas por rol: solo cambia lo previsto.
- 98 capturas en Edge (escritorio y celular): iguales.
- 162 comprobaciones de comportamiento: sin fallas.
- Etapa 5: además, el árbol sintáctico de Python es idéntico sin docstrings y el CSS idéntico sin comentarios.

**No se aplicó** (ver sección 3.5 y la Parte 16 de `cambios_proyecto.md`):
- Tailwind compilado (decisión del usuario).
- Foto de Unsplash caída (cambio visual).
- Quitar DRF (la API navegable es una función visible).
- Notas internas (exigiría una migración).
- Hero con parámetros (se leería peor).
- Catálogo en Python (decisión de contenido).
- Ajustes propios del despliegue.
