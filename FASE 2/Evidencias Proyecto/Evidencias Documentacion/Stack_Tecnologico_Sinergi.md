# Stack Tecnológico — Proyecto Sinergi

**Versión:** 4 — 14 de noviembre de 2026
**Documento relacionado:** `Definicion_completa_proyecto.md` (v4), con el detalle funcional de cada decisión. Los cambios aprobados durante el desarrollo se registran en la Matriz de Control de Cambio.

---

## 1. Backend

**Django 5.2 (Python)**
Backend completo del sistema. Maneja lógica de negocio, autenticación (login único para personal y clientes), permisos por rol y dueño (cliente / empleado / admin, más el superusuario técnico), paneles, formularios y la gestión de usuarios, empresas, solicitudes de proyecto, proyectos, fases, documentos, peticiones, bitácora, archivado y registro de actividad.

Organizado en cuatro apps: `usuarios`, `proyectos`, `web` y `asistente`.

**Django REST Framework (DRF)**
Expone como API el asistente IA del portal de clientes (`/api/chat/cliente/`) y las noticias (`/api/noticias/`). Solo acepta autenticación por sesión con token CSRF (sin HTTP Basic). La actualización periódica de la interfaz (peticiones y avisos) se hace con `fetch()` desde JavaScript vanilla.

---

## 2. Tareas en segundo plano

**Celery**
Procesa en segundo plano todo lo que no debe bloquear la respuesta al usuario: descarga y filtrado de noticias, eliminación automática de lo archivado y, una vez implementados, el envío de correos (link de activación y notificaciones), la conversión de documentos a PDF y la generación de archivos ZIP.

**Celery Beat**
Programa las tareas periódicas automáticas:
- `actualizar_noticias`: a las 00:00, 06:00, 12:00 y 18:00 (hora de Chile).
- `purgar_archivados`: todos los días a las 03:30; elimina lo que lleva más de 60 días archivado (configurable con `DIAS_ARCHIVO`).

**Redis**
*Broker* de mensajes entre Django y Celery, caché de las noticias y almacén de los contadores de bloqueo por fuerza bruta (compartidos entre procesos). Se agrega como un servicio más en Docker Compose.

---

## 3. Actualización de estado (polling)

No se implementa WebSockets/tiempo real estricto. Se usa **polling** vía JavaScript vanilla + endpoints de Django:

| Función | Frecuencia |
|---|---|
| Conversación de una petición (chat cliente–Sinergi) | cada 4 segundos |
| Aviso de mensajes nuevos en el menú del panel | cada 30 segundos |
| Avance de la obra en el portal del cliente | ~2-3 segundos (pendiente de implementación) |

Estos valores se ajustan según el volumen real de peticiones, sin que eso implique reabrir la decisión — es tuning operativo.

---

## 4. Notificaciones y correo

- **Proveedor de envío de correo (SMTP): Brevo** (300 correos/día en el plan gratuito, SMTP relay compatible con `EMAIL_BACKEND` de Django y con plantillas visuales). El servidor SMTP se configura por variables de entorno (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`); sin `EMAIL_HOST` el correo se imprime en la consola (solo desarrollo).
- **Implementado:** verificación del correo desde "Mi perfil", con enlace firmado que vence en 48 horas (máximo 3 envíos por hora).
- **Pendiente de implementación:** `django signals` detectan los cambios relevantes y encolan una tarea Celery que envía el correo vía Brevo, nunca de forma síncrona. Casos de uso:
  - Link de activación de cuenta nueva (único, de un solo uso, vence en 48 horas; la contraseña nunca se envía por correo).
  - Aviso de cambio de estado del proyecto.
  - Aviso de fase completada.
  - Aviso de nueva petición o respuesta en una petición.
  - Aviso al administrador de una nueva solicitud de proyecto.

---

## 5. Base de datos

**PostgreSQL 16**
Base de datos única del sistema, accedida mediante el ORM de Django y versionada con migraciones. Almacena empresas, personal (admin y empleado), clientes (en tabla separada), solicitudes de proyecto, proyectos, fases y subfases, metadatos de documentos, bitácora de avance, peticiones y mensajes, registro de actividad, y los datos de perfil y 2FA de cada cuenta. Las noticias no se guardan en la base de datos: viven en la caché de Redis.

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
- **Tailwind CSS** (versión `3.4.17`, fijada): estilos y diseño responsive, con los colores corporativos de sinergi.cl. Pendiente: compilar el CSS dentro de la imagen en lugar de cargarlo desde su CDN.
- **JavaScript (vanilla)**: polling de peticiones, menú lateral deslizable, tablas como tarjetas en celular, diagrama del proyecto, "Mostrar más" del catálogo y validaciones.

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
- **Desarrollo:** Docker en el computador de cada integrante (`http://localhost:8000`).
- **Staging:** VPS propio del equipo (gama económica).
- **Producción:** VPS con acceso root/SSH compatible con Docker, por confirmar con Sinergi junto con el dominio (un hosting compartido con cPanel tradicional **no es compatible**).
- Un mismo `Dockerfile` para los tres entornos; configuración diferenciada vía `.env` y `docker-compose.prod.yml` (gunicorn + Caddy).
- Todo entorno expuesto a internet (incluido staging) aplica las mismas medidas de seguridad que producción.

---

## 10. Infraestructura

- **Docker + Docker Compose**: uso obligatorio, tanto en desarrollo local como en el despliegue final. Servicios: `web` (Django), `db` (PostgreSQL 16), `redis`, `celery-worker`, `celery-beat`, `clamav` y `respaldos`; en producción, además, `caddy` (reverse proxy HTTPS) y `web` con **gunicorn**.
- **Respaldos automáticos** (servicio `respaldos`, script `scripts/respaldo.sh`): base de datos (`pg_dump`) y `/media/`, diario a las 03:00, semanal cada domingo y semanal anterior.
- **Git + GitHub**: control de versiones del proyecto.
- **VS Code**: editor de desarrollo.

---

## 11. Inteligencia Artificial

- **Asistente IA del portal de clientes:** proveedor **Groq** mediante API compatible con OpenAI (modelo por defecto `openai/gpt-oss-120b`; configurable con `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` y `LLM_TIMEOUT`), sin librerías adicionales. Responde sobre los proyectos propios de cada cliente autenticado, con aislamiento estricto de información por cliente como requisito crítico de diseño. Límite de 20 mensajes cada 10 minutos.
- **Sitio público:** centro de ayuda de preguntas frecuentes, **sin IA** (por el costo de tokens).
- El mismo proveedor de IA traduce al español los títulos de las noticias de NFPA.

Alcance funcional detallado en `Definicion_completa_proyecto.md` (Módulo 4).

---

## 12. Resumen de decisiones del stack

| Punto | Decisión |
|---|---|
| Proveedor de correo SMTP | Brevo |
| Almacenamiento de archivos | `/media/` local en el VPS, descarga protegida |
| Hosting | VPS del equipo para staging; producción en VPS con root/SSH, por confirmar con Sinergi |
| HTTPS | Caddy + Let's Encrypt, gunicorn en producción |
| Polling | Chat 4 s, avisos 30 s, avance de obra ~2-3 s |
| Contraseñas | Argon2id |
| Fuerza bruta | Implementación propia con contadores en Redis |
| 2FA | TOTP (pyotp), opcional para todos, muy recomendable para el personal |
| Antivirus | ClamAV, antes de guardar el archivo |
| IA | Groq para el asistente del portal; centro de ayuda sin IA en el sitio público |
| Noticias | Ley Chile, SEC y NFPA, filtro automático por temas |
| Respaldos | Servicio `respaldos`: diario, semanal y semanal anterior |

No quedan puntos abiertos en el stack técnico. Cambios futuros se registran en la Matriz de Control de Cambio.
