# Stack Tecnológico — Proyecto Sinergi

**Versión:** 5 — 3 de diciembre de 2026
**Documento relacionado:** `Definicion_completa_proyecto.md` (v5), con el detalle funcional de cada decisión. Los cambios aprobados durante el desarrollo se registran en la Matriz de Control de Cambio.

---

## 1. Backend

**Django 5.2 (Python)**
Backend completo del sistema. Maneja lógica de negocio, autenticación (login único para personal y clientes), permisos por rol y dueño (cliente / empleado / admin, más el superusuario técnico), paneles, formularios y la gestión de usuarios, empresas, solicitudes de proyecto, proyectos, fases, documentos, peticiones, bitácora, archivado y registro de actividad.

Organizado en cuatro apps: `usuarios`, `proyectos`, `web` y `asistente`.

**Django REST Framework (DRF)**
Expone como API el asistente IA del portal de clientes (`/api/chat/cliente/`) y las noticias (`/api/noticias/`). Solo acepta autenticación por sesión con token CSRF (sin HTTP Basic). La actualización periódica de la interfaz (peticiones, avisos y estado de los proyectos) se hace con `fetch()` desde JavaScript vanilla.

---

## 2. Tareas en segundo plano

**Celery**
Procesa en segundo plano todo lo que no debe bloquear la respuesta al usuario: envío de correos (link de activación, notificaciones y verificación de correo), generación de archivos ZIP, descarga y filtrado de noticias y eliminaciones automáticas. Ninguna tarea guarda un resultado que se lea después (`CELERY_TASK_IGNORE_RESULT`).

**Celery Beat**
Programa las tareas periódicas automáticas:
- `actualizar_noticias`: a las 00:00, 06:00, 12:00 y 18:00 (hora de Chile).
- `purgar_archivados`: todos los días a las 03:30; elimina lo que lleva más de 60 días archivado (configurable con `DIAS_ARCHIVO`).
- `purgar_chats`: todos los días a las 03:45; elimina las peticiones con más de 60 días sin actividad (configurable con `DIAS_CHAT`).
- `limpiar_zips`: cada hora (minuto 20); borra los ZIP de descarga con más de una hora.

**Redis**
*Broker* de mensajes entre Django y Celery, caché de las noticias, de las sesiones (`cached_db`) y del estado de los ZIP, y almacén de los contadores de bloqueo por fuerza bruta (compartidos entre procesos). Se agrega como un servicio más en Docker Compose.

---

## 3. Actualización de estado (polling)

No se implementa WebSockets/tiempo real estricto. Se usa **polling** vía JavaScript vanilla + endpoints de Django:

| Función | Frecuencia |
|---|---|
| Conversación de una petición (chat cliente–Sinergi) | cada 4 segundos |
| Aviso de mensajes nuevos en el menú del panel | cada 30 segundos |
| Estado de los proyectos en los paneles del cliente, del empleado y del administrador (`/proyectos/en-vivo/`) | cada 3 segundos; si la huella de un proyecto cambió, se reemplazan solo las zonas afectadas |

Ninguna consulta se hace con la pestaña oculta. Estos valores se pueden ajustar según el volumen real de uso.

---

## 4. Notificaciones y correo

- **Proveedor de envío de correo (SMTP): Brevo** (300 correos/día en el plan gratuito, SMTP relay compatible con `EMAIL_BACKEND` de Django y con plantillas visuales). El servidor SMTP se configura por variables de entorno (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`); sin `EMAIL_HOST` el correo se imprime en la consola (solo desarrollo).
- **Flujo:** `django signal → tarea Celery → SMTP`. La señal encola la tarea al confirmarse la transacción; el correo nunca se envía de forma síncrona. Si el SMTP falla, la tarea reintenta a los 1, 2 y 4 minutos. Correos en texto y HTML (`templates/correos/`), uno por destinatario. `SITIO_URL` define la dirección de los enlaces.
- **Casos de uso:**
  - Link de activación de cuenta nueva (firmado, de un solo uso, vence en 48 horas; la contraseña nunca se envía por correo).
  - Aviso de petición nueva al ingeniero a cargo (o a los administradores) o al cliente, según quién la abra.
  - Respuesta de Sinergi en una petición, cuando se marca "Enviar por correo electrónico".
  - Avance de la obra (proyecto registrado, cambio de estado, fases y subfases), agrupado en un correo cada 5 minutos (`AVISOS_AGRUPAR_MINUTOS`).
  - Verificación del correo desde "Mi perfil" (enlace que vence en 48 horas, máximo 3 envíos por hora).

---

## 5. Base de datos

**PostgreSQL 16**
Base de datos única del sistema, accedida mediante el ORM de Django y versionada con migraciones. Almacena empresas, personal (admin y empleado), clientes (en tabla separada), solicitudes de proyecto, proyectos, fases y subfases, metadatos de documentos, bitácora de avance, peticiones y mensajes (con su edición, eliminación y las conversaciones eliminadas por cada persona), noticias ocultas por el administrador, registro de actividad, y los datos de perfil y 2FA de cada cuenta. Las noticias en sí no se guardan en la base de datos: viven en la caché de Redis. Usa conexiones persistentes (`CONN_MAX_AGE=60`) para que el polling no abra una conexión nueva en cada consulta.

---

## 6. Almacenamiento de archivos

**Carpeta `/media/` local en el VPS**, montada como volumen de Docker y compartida por los contenedores que la necesitan. Almacena los archivos reales: PDF, planos DWG, Word, Excel e imágenes, más las fotos de perfil. PostgreSQL guarda solo la referencia (nombre, proyecto, usuario que lo subió y fecha).
- Los documentos se guardan con **nombre aleatorio (UUID)** y permisos `0640`.
- `/media/` **no se sirve públicamente**: toda descarga pasa por la vista `descargar_documento`, que exige sesión y permiso por rol y dueño, responde 404 sin permiso y fuerza la descarga con un nombre limpio.

**Validación de archivos subidos — en capas, 100% gratuita y self-hosted, antes de guardar:**
1. **Límite de tamaño:** 10 MB por archivo.
2. **Formato permitido:** pdf, png, jpg/jpeg, doc/docx, xls/xlsx y dwg.
3. **Contenido real ("magic bytes"):** se lee la cabecera del archivo para confirmar que coincide con su extensión (un script o `.exe` renombrado a `.pdf` se rechaza).
4. **Antivirus ClamAV** (open source, imagen oficial `clamav/clamav:1.4`): el archivo se envía al demonio `clamd` por red (protocolo INSTREAM). Limpio → se guarda; con amenaza → se rechaza y se registra en el log de seguridad; si ClamAV no responde → se rechaza. Ver `Sistema_Antivirus_Documentos_Sinergi.md`.

---

## 7. Frontend

- **Django Templates + HTML**: sitio público, formularios, paneles de cliente, empleado y administrador.
- **Tailwind CSS** (versión `3.4.17`, fijada, cargada desde su CDN): estilos y diseño responsive, con los colores corporativos de sinergi.cl.
- **JavaScript (vanilla)**: polling de peticiones y del estado de los proyectos, ventanas sobrepuestas para peticiones y formularios, descargas múltiples, menú lateral deslizable, tablas como tarjetas en celular, diagrama del proyecto, "Mostrar más" del catálogo y validaciones.

---

## 8. Seguridad

Protecciones nativas de Django: protección CSRF, protección XSS en templates, protección contra SQL injection vía ORM.

**Implementadas:**
- **HTTPS obligatorio** en todos los entornos expuestos, incluido staging, mediante **Caddy** como reverse proxy (certificado Let's Encrypt automático, redirección http→https, HSTS de 1 año, cookies `Secure`).
- **Contraseñas con Argon2id** (`argon2-cffi`), mínimo 10 caracteres y validadores de Django.
- **Bloqueo por fuerza bruta (implementación propia, `sinergi/seguridad.py`)**: 15 minutos tras 5 fallos por IP + usuario o 20 por IP (HTTP 429), con contadores en Redis y la IP real tomada de forma segura detrás del proxy.
- **2FA (TOTP)** con `pyotp` + `qrcode`, **opcional para todos los roles** y **muy recomendable para el personal**; ver `Sistema_2FA_Sinergi.md`.
- **`django-environ`**: variables de entorno y secretos fuera del código fuente; Django no arranca en producción sin una `SECRET_KEY` segura.
- **Sesiones** de 8 horas o hasta cerrar el navegador; cabeceras de seguridad (CSP, Permissions-Policy, X-Frame-Options, nosniff, Referrer-Policy).
- **Validación de archivos + antivirus ClamAV**: ver sección 6.
- **Log de seguridad** y **Registro de Actividad**.
- **Auditoría OWASP Top 10 (2021)** con `pip-audit` para dependencias vulnerables.

---

## 9. Entornos

3 entornos: desarrollo, staging y producción.
- **Desarrollo:** Docker en el computador de cada integrante (`http://localhost:8000`). Como alternativa sin Docker, el proyecto corre con Python y SQLite (Celery en el mismo proceso y sin antivirus), solo para desarrollo.
- **Staging:** VPS propio del equipo (gama económica).
- **Producción:** VPS con acceso root/SSH compatible con Docker (un hosting compartido con cPanel tradicional **no es compatible**). La configuración está lista y se publica cuando Sinergi disponga del hosting y del dominio.
- Un mismo `Dockerfile` para los tres entornos; configuración diferenciada vía `.env` y `docker-compose.prod.yml` (gunicorn + Caddy).
- Todo entorno expuesto a internet (incluido staging) aplica las mismas medidas de seguridad que producción.

---

## 10. Infraestructura

- **Docker + Docker Compose**: uso obligatorio, tanto en desarrollo local como en el despliegue final. Servicios: `web` (Django), `db` (PostgreSQL 16), `redis`, `celery-worker`, `celery-beat`, `clamav` y `respaldos`; en producción, además, `caddy` (reverse proxy HTTPS) y `web` con **gunicorn** (3 procesos con 4 hilos cada uno, para que una consulta al asistente o una descarga no bloqueen el sitio).
- **Respaldos automáticos** (servicio `respaldos`, script `scripts/respaldo.sh`): base de datos (`pg_dump`) y `/media/`, diario a las 03:00, semanal cada domingo y semanal anterior.
- **Git + GitHub**: control de versiones del proyecto.
- **VS Code**: editor de desarrollo.

---

## 11. Inteligencia Artificial

- **Asistente IA del portal de clientes:** proveedor **Groq** mediante API compatible con OpenAI (modelo por defecto `openai/gpt-oss-120b`; configurable con `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` y `LLM_TIMEOUT`), sin librerías adicionales. Responde sobre los proyectos propios de cada cliente autenticado, con aislamiento estricto de información por cliente como requisito crítico de diseño. Límite de 20 mensajes cada 10 minutos.
- **Sitio público:** centro de ayuda de preguntas frecuentes, **sin IA** (por el costo de tokens).
- El mismo proveedor de IA traduce al español los títulos de las noticias internacionales (NFPA, CSE y CIBSE Journal).

Alcance funcional detallado en `Definicion_completa_proyecto.md` (Módulo 4).

---

## 12. Resumen de decisiones del stack

| Punto | Decisión |
|---|---|
| Proveedor de correo SMTP | Brevo |
| Almacenamiento de archivos | `/media/` local en el VPS, descarga protegida |
| Hosting | VPS del equipo para staging; producción en VPS con root/SSH cuando Sinergi disponga del hosting |
| HTTPS | Caddy + Let's Encrypt, gunicorn en producción |
| Polling | Chat 4 s, avisos 30 s, estado de los proyectos 3 s |
| Contraseñas | Argon2id |
| Fuerza bruta | Implementación propia con contadores en Redis |
| 2FA | TOTP (pyotp), opcional para todos, muy recomendable para el personal |
| Antivirus | ClamAV, antes de guardar el archivo |
| IA | Groq para el asistente del portal; centro de ayuda sin IA en el sitio público |
| Noticias | Ley Chile, SEC, NFPA, CSE y CIBSE Journal; filtro automático por temas y curaduría del admin |
| Correo | Activación de cuentas, notificaciones y verificación vía Celery |
| Descargas | Individual, varios seleccionados o todo en ZIP (Celery) |
| Respaldos | Servicio `respaldos`: diario, semanal y semanal anterior |

No quedan puntos abiertos en el stack técnico. Cambios futuros se registran en la Matriz de Control de Cambio.
