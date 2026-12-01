# Registro de Cambios — Sinergi.cl

**Período:** desde el commit `d4b9eb1` ("paginas base completas", 06-10-2026) hasta el 11-10-2026
**Alcance:** 26 archivos modificados, 10 archivos nuevos (~ +1.224 / −194 líneas)
**Verificación:** 20/20 tests automáticos aprobados · `manage.py check --deploy` con 1 advertencia opcional · tablas contadas migrando una BD limpia

---

## Índice

1. [Separación Admin de la página / Superusuario Django](#1-separación-admin-de-la-página--superusuario-django)
2. [Documentos de los clientes](#2-documentos-de-los-clientes)
3. [Gestión de proyectos](#3-gestión-de-proyectos)
4. [Solicitudes de proyecto (formulario público)](#4-solicitudes-de-proyecto-formulario-público)
5. [Funciones por rol (estado actual)](#5-funciones-por-rol-estado-actual)
6. [Base de datos](#6-base-de-datos)
7. [Ciberseguridad aplicada](#7-ciberseguridad-aplicada)
8. [Pruebas automáticas](#8-pruebas-automáticas)
9. [Funciones simuladas y temas pendientes](#9-funciones-simuladas-y-temas-pendientes)
10. [Archivos modificados y nuevos](#10-archivos-modificados-y-nuevos)

**[Parte 2 — Empresas, archivado, peticiones y solicitudes desde el portal (11-10-2026)](#parte-2--empresas-archivado-peticiones-y-solicitudes-desde-el-portal)**

**[Parte 3 — Control de obra: fases y subfases (11-10-2026)](#parte-3--control-de-obra-fases-y-subfases)**

**[Parte 4 — Avance 100 % automático, diagrama del proyecto y limpieza de perfiles (11-10-2026)](#parte-4--avance-100--automático-diagrama-del-proyecto-y-limpieza-de-perfiles)**

**[Parte 5 — Asistente IA para clientes y centro de ayuda público (19-10-2026)](#parte-5--asistente-ia-para-clientes-y-centro-de-ayuda-público)**

**[Parte 6 — Paneles responsivos, portafolio web y contraseñas con Argon2id (25-10-2026)](#parte-6--paneles-responsivos-portafolio-web-y-contraseñas-con-argon2id)**

**[Parte 7 — Base de datos: clientes y personal separados, tipo de documento y respaldos automáticos (25-10-2026)](#parte-7--base-de-datos-clientes-y-personal-separados-tipo-de-documento-y-respaldos-automáticos)**

**[Parte 8 — Sin tipo de documento, usuarios por tipo y antivirus ClamAV (25-10-2026)](#parte-8--sin-tipo-de-documento-usuarios-por-tipo-y-antivirus-clamav)**

**[Parte 9 — Catálogo con "Mostrar más", noticias reales, HTTPS y auditoría OWASP Top 10 (25-10-2026)](#parte-9--catálogo-con-mostrar-más-noticias-reales-https-y-auditoría-owasp-top-10)**

**[Parte 10 — Rediseño estético de prueba: colores, textos y portada de sinergi.cl (25-10-2026)](#parte-10--rediseño-estético-de-prueba-colores-textos-y-portada-de-sinergicl)**

**[Parte 11 — Entorno local sin Docker y verificación en dos pasos (2FA) (30-10-2026)](#parte-11--entorno-local-sin-docker-y-verificación-en-dos-pasos-2fa)**

**[Parte 12 — Mi perfil por rol, verificación de correo, foto de perfil y engranaje del hero (30-10-2026)](#parte-12--mi-perfil-por-rol-verificación-de-correo-foto-de-perfil-y-engranaje-del-hero)**

**[Parte 13 — Noticias internacionales (NFPA), filtro por temas de Sinergi y API pública de noticias (30-10-2026)](#parte-13--noticias-internacionales-nfpa-filtro-por-temas-de-sinergi-y-api-pública-de-noticias)**

**[Parte 14 — Avisos por correo, paneles en vivo, curaduría de noticias, fuentes HVAC/sanitaria y engranajes (16-11-2026)](#parte-14--avisos-por-correo-paneles-en-vivo-curaduría-de-noticias-fuentes-hvacsanitaria-y-engranajes)**

**[Parte 15 — Activación de cuentas por enlace, descargas múltiples y en ZIP, y resumen 2x2 (30-11-2026)](#parte-15--activación-de-cuentas-por-enlace-descargas-múltiples-y-en-zip-y-resumen-2x2)**

**[Parte 16 — Auditoría de código: limpieza, unificación, rendimiento y comentarios (30-11 y 01-12-2026)](#parte-16--auditoría-de-código-limpieza-unificación-rendimiento-y-comentarios)**

---

## 1. Separación Admin de la página / Superusuario Django

**Antes:** cualquier usuario con `is_staff` podía entrar a `/admin/`; el rol ADMIN no tenía relación con ese acceso.

**Ahora** existen dos niveles de administración:

| Tipo | `role` | `is_staff` | Django Admin | Panel web de administración |
|---|---|---|---|---|
| Superusuario Django | ADMIN (forzado) | Sí (forzado) | **Sí, es el único** | Sí |
| Admin de la empresa | ADMIN | No (forzado) | **No** | Sí |

- `usuarios/models.py` — `CustomUser.save()` aplica la regla anterior en cada guardado. Nueva propiedad `es_admin`.
- `usuarios/admin.py` — `admin.site.has_permission` solo acepta `is_superuser`.
- Migración de datos `usuarios/0002_separar_admin_superusuario` — normaliza los usuarios existentes (superusuarios → ADMIN + staff; el resto pierde `is_staff`).
- Ruta de Django Admin configurable con `ADMIN_URL` (`.env`) para ocultarla en producción.
- El botón "Base de Datos (Django Admin)" del panel solo se muestra al superusuario.

**Gestión de usuarios desde el panel web** (nuevo `usuarios/forms.py`, vistas en `usuarios/views.py`):

- Crear, editar (con cambio opcional de contraseña validada) y eliminar usuarios.
- Los formularios nunca exponen `is_staff` ni `is_superuser`.
- No se listan ni editan superusuarios, y un admin no puede editarse a sí mismo.
- Los usuarios CLIENTE exigen empresa asociada.
- Eliminar un cliente con proyectos está bloqueado (`PROTECT`); se indica desactivar la cuenta.

## 2. Documentos de los clientes

- **Subida por parte del cliente: DESACTIVADA hasta nuevo aviso.** El código quedó comentado en `dashboard()` y en `usuario_cliente.html` con instrucciones para reactivarlo. El cliente ahora solo **descarga**; la gestión documental la hace el equipo Sinergi.
- **Descarga protegida.** Antes `/media/` se servía públicamente con `static()`. Ahora toda descarga pasa por la vista `descargar_documento`:
  - exige sesión iniciada;
  - ADMIN: todos los documentos · EMPLEADO: los de sus proyectos · CLIENTE: los de sus proyectos;
  - sin permiso responde **404** (no revela que el archivo existe) y registra el intento en el log;
  - busca por el nombre exacto guardado en BD, por lo que rutas manipuladas (`../`) no encuentran nada;
  - fuerza la descarga (`as_attachment`) con un nombre de archivo limpio.
- **Nombres aleatorios:** los archivos se guardan como `documentos_obras/<uuid>.ext` (migración `0004`). Impide adivinar URLs o sobrescribir archivos.
- **Validación del contenido real ("magic bytes"):** `validar_archivo()` rechaza, por ejemplo, un `.exe` o `.html` renombrado a `.pdf`. Límite 10 MB. Formatos: pdf, png, jpg/jpeg, doc/docx, xls/xlsx, dwg.
- **Borrado:** el ADMIN ahora también puede eliminar documentos (antes solo el empleado). Al eliminar un proyecto se borran también sus archivos físicos.

## 3. Gestión de proyectos

- Los proyectos ahora los registra **el personal de Sinergi (Admin o Empleado)**, no el cliente.
  - El empleado queda asignado automáticamente y no puede reasignar el proyecto.
  - Solo el ADMIN puede eliminar proyectos.
- **Campos nuevos:** descripción, especialidad (7 opciones), ubicación, término estimado, creado por, solicitud de origen, creado en, actualizado en.
- **Reglas de negocio** (`Proyecto.save()` y `ProyectoForm`):
  - avance limitado a 0–100 %;
  - estado "Finalizado" fija el avance en 100 %;
  - el término estimado no puede ser anterior al inicio.
- Insignia **"NUEVO"** en proyectos creados en los últimos 7 días (`es_nuevo`, clase CSS `.badge-nuevo`).
- `actualizar_proyecto` ahora valida que el avance sea numérico y que el estado sea uno de los permitidos (antes guardaba cualquier valor recibido).

## 4. Solicitudes de proyecto (formulario público)

**Flujo:**

```
Visitante (sin cuenta) envía el formulario de contacto
        │
        ▼
  SolicitudProyecto: PENDIENTE
        │  el ADMIN asigna un cliente (nuevo o existente)
        ▼
  APROBADA ──► "+ Registrar Proyecto" (formulario precargado con los datos)
        │
  (alternativas: RECHAZADA con nota interna, o eliminada si es spam/duplicada)
```

Componentes: modelo `SolicitudProyecto`, vista `web.views.contacto`, vistas `asignar_cliente_solicitud`, `rechazar_solicitud`, `eliminar_solicitud` y plantilla `solicitud_asignar.html`.

**Antispam por capas (sin CAPTCHA externo):**

1. **Honeypot** `sitio_web`: campo invisible; si llega lleno es un bot (se finge éxito y no se guarda).
2. **Trampa de tiempo firmada:** se rechaza el envío en menos de 3 s o con el formulario abierto más de 24 h.
3. **Contenido:** sin enlaces en nombre/empresa, máximo 2 en la descripción, teléfono válido, descripción de 20 caracteres como mínimo.
4. **Duplicados:** un correo no puede tener dos solicitudes pendientes en 24 h.
5. **Límite por IP:** 3 envíos/hora y 10/día (HTTP 429).

## 5. Funciones por rol (estado actual)

| Función | Visitante | Cliente | Empleado | Admin página | Superusuario |
|---|:-:|:-:|:-:|:-:|:-:|
| Enviar solicitud de proyecto | ✅ | — | — | — | — |
| Ver proyectos (avance, datos, encargado) | — | ✅ propios | ✅ asignados | ✅ todos | ✅ todos |
| Descargar documentos | — | ✅ propios | ✅ asignados | ✅ todos | ✅ todos |
| Subir documentos | — | ❌ desactivado | ✅ a sus proyectos | — (sin formulario) | Django Admin |
| Eliminar documentos | — | ❌ | ✅ de sus proyectos | ✅ todos | ✅ |
| Registrar proyecto | — | ❌ | ✅ (queda asignado a él) | ✅ (también desde solicitud) | ✅ |
| Editar proyecto | — | ❌ | ✅ propios, sin reasignar | ✅ todos | ✅ |
| Actualizar avance/estado rápido | — | ❌ | ✅ | vía Editar | vía Editar |
| Eliminar proyecto | — | ❌ | ❌ | ✅ | ✅ |
| Revisar solicitudes (aprobar/rechazar/eliminar) | — | — | — | ✅ | ✅ |
| Crear/editar/eliminar usuarios | — | — | — | ✅ (no superusuarios ni a sí mismo) | ✅ |
| Acceso a Django Admin | — | ❌ | ❌ | ❌ | ✅ (único) |
| Chat con clientes | — | ⚠️ simulado | ⚠️ simulado | ⚠️ simulado | — |

## 6. Base de datos

### 6.1 Modelos propios: 4 (antes 3)

| Modelo | Tabla | Estado | Campos principales |
|---|---|---|---|
| `CustomUser` | `usuarios_customuser` | Lógica modificada (esquema igual) | `role` (ADMIN/EMPLEADO/CLIENTE), `empresa_cliente` (texto) + campos estándar de AbstractUser |
| `Proyecto` | `proyectos_proyecto` | **Modificado** | `nombre`, `descripcion`, `especialidad`, `ubicacion`, `cliente` (FK, PROTECT), `empleado_encargado` (FK), `solicitud` (1:1), `creado_por` (FK), `fecha_inicio`, `fecha_termino_estimada`, `porcentaje_avance` (0–100), `estado`, `creado_en`, `actualizado_en` |
| `Documento` | `proyectos_documento` | **Modificado** | `proyecto` (FK, CASCADE), `nombre_archivo`, `archivo` (nombre UUID), `fecha_subida`, `subido_por` (FK, SET_NULL) |
| `SolicitudProyecto` | `proyectos_solicitudproyecto` | **Nuevo** | `nombre_contacto`, `empresa`, `email`, `telefono`, `especialidad`, `descripcion`, `estado` (PENDIENTE/APROBADA/RECHAZADA), `cliente` (FK), `revisada_por` (FK), `nota_admin`, `fecha_creacion`, `fecha_revision` |

### 6.2 Cambios en las relaciones (protección de datos)

| Relación | Antes | Ahora | Efecto |
|---|---|---|---|
| `Proyecto.cliente` | CASCADE | **PROTECT** | Borrar un cliente ya no borra sus obras |
| `Documento.subido_por` | CASCADE | **SET_NULL** | Borrar un usuario ya no borra los documentos que subió |

### 6.3 Total de tablas: 13 (antes 12)

| Grupo | Tablas |
|---|---|
| Propias (6) | `usuarios_customuser`, `usuarios_customuser_groups`, `usuarios_customuser_user_permissions`, `proyectos_proyecto`, `proyectos_documento`, `proyectos_solicitudproyecto` |
| Django (7) | `auth_group`, `auth_group_permissions`, `auth_permission`, `django_admin_log`, `django_content_type`, `django_migrations`, `django_session` |

### 6.4 Migraciones nuevas: 4

| Migración | Contenido |
|---|---|
| `usuarios/0002_separar_admin_superusuario` | Migración de datos: separa los privilegios de admin y superusuario |
| `proyectos/0002_gestion_proyectos` | Campos nuevos de `Proyecto`; cambio a PROTECT / SET_NULL |
| `proyectos/0003_solicitudes_proyectos` | Tabla `SolicitudProyecto` y relación 1:1 con `Proyecto` |
| `proyectos/0004_documentos_nombre_aleatorio` | Nombres de archivo aleatorios (UUID) |

`docker-compose.yml` ahora ejecuta `migrate` automáticamente antes de levantar el servidor.

## 7. Ciberseguridad aplicada

Referencia: OWASP Top 10 y checklist de despliegue de Django.

| Área | Medida | Ubicación |
|---|---|---|
| Fuerza bruta en login | Bloqueo de 15 min tras 5 fallos por IP+usuario o 20 por IP (HTTP 429, página `bloqueo.html`) | `usuarios/views.py`, `sinergi/seguridad.py` |
| Control de acceso | Permisos por rol en cada vista; consultas filtradas por dueño (`_proyectos_editables`, `_usuarios_gestionables`, `_solo_admin`) | vistas |
| Exposición de archivos | Fin del `/media/` público; descarga con permiso, nombres UUID, 404 si no hay acceso, descarga forzada | `descargar_documento` |
| Subida de archivos maliciosos | Validación de extensión + contenido real, límite 10 MB, permisos de archivo `0o640` | `proyectos/forms.py`, settings |
| Redirección abierta | Tras el login solo se redirige a rutas del mismo sitio | `vista_login` |
| CSRF | Logout solo por POST (antes enlace GET); acciones destructivas solo por POST | vistas y plantillas |
| Sesión | Expira en 8 h o al cerrar el navegador; cookies HttpOnly; el ID de sesión se renueva al iniciar sesión | settings |
| Cabeceras HTTP | Content-Security-Policy, Permissions-Policy, X-Frame-Options DENY, nosniff, Referrer-Policy | middleware `cabeceras_seguridad` |
| HTTPS (producción) | Con `DEBUG=False`: redirección a HTTPS, cookies Secure, HSTS de 1 año con subdominios | settings |
| Configuración por entorno | `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `ADMIN_URL`, `REDIS_URL`, `BEHIND_PROXY` | settings, `.env.example` |
| Contraseñas | Mínimo 10 caracteres + validadores de Django | settings |
| Spam y abuso | 5 capas antispam en el formulario de contacto | `SolicitudPublicaForm`, `contacto` |
| Privilegios | Separación superusuario / admin de la página | sección 1 |
| Dependencias frontend | Tailwind del CDN fijado a la versión `3.4.17` | plantillas base |
| Auditoría | Logger `sinergi.seguridad`: logins fallidos y bloqueados, descargas denegadas, spam | settings |
| Inyección SQL / XSS | ORM y autoescape de Django, verificados con tests | `sinergi/tests.py` |

Además: idioma `es` y zona horaria `America/Santiago`.

### Limitaciones conocidas

- Sin `REDIS_URL`, los límites de intentos se cuentan por proceso (no se comparten entre workers).
- Detrás de nginx, `ip_cliente` usa `REMOTE_ADDR`: todas las IPs serían la del proxy y habría que ajustarla.
- La CSP necesita `'unsafe-inline'` por los scripts y `onclick` inline de las plantillas.
- `check --deploy` solo advierte que falta `SECURE_HSTS_PRELOAD` (opcional).
- Los logs de seguridad salen por consola: se pierden al recrear el contenedor.

## 8. Pruebas automáticas

**20 tests, todos aprobados.**

| Archivo | Cubre |
|---|---|
| `usuarios/tests.py` | Separación admin/superusuario, acceso a Django Admin, gestión de usuarios y proyectos |
| `proyectos/tests.py` | Formulario público, permisos de solicitudes, aprobación con cliente nuevo o existente, rechazo, cliente sin subida de documentos |
| `sinergi/tests.py` | Inyección SQL, XSS, fuerza bruta, redirección abierta, logout por POST, cabeceras, documentos (nombre aleatorio, permisos, archivo disfrazado), antispam |

## 9. Funciones simuladas y temas pendientes

### 9.1 Funciones solo de interfaz (sin respaldo en BD)

> Estado al cierre de la Parte 1. La [Parte 2](#parte-2--empresas-archivado-peticiones-y-solicitudes-desde-el-portal) resolvió los puntos marcados con ✅.

| Pantalla | Función | Estado |
|---|---|---|
| Admin, Empleado, Cliente | Chat por proyecto | ✅ Funcional (Parte 2: Peticiones) |
| Admin, Empleado | Notificación por correo vía Brevo | Pendiente: se verá más adelante junto con las APIs |
| Empleado | Observación de documentos | ✅ Funcional: se envía al cliente como petición tipo "documento" |
| Cliente | Sección de solicitudes de proyecto | ✅ Funcional (Parte 2: solicitudes desde el portal) |

### 9.2 Temas pendientes de base de datos

- ✅ **Empresa de los usuarios:** modelo `Empresa` (Parte 2).
- ✅ **Registro del chat:** modelos `Peticion` y `MensajePeticion` (Parte 2).
- **Respaldos:** no hay copias de seguridad automáticas de PostgreSQL ni de `media/`. *(Sigue pendiente.)*
- ✅ **Borrados definitivos:** reemplazados por archivado con eliminación a los 60 días (Parte 2).
- ✅ **Auditoría de acciones del panel web:** modelo `RegistroActividad` (Parte 2).
- Actualizar el documento `Listo - Diccionario_Datos_Sinergi.docx` con las secciones 6 y P2.6. *(Sigue pendiente.)*

### 9.3 Antes de hacer commit

1. `.gitignore`: la línea `graphify-out/` quedó como `--graphify-out/` (rompe la regla).
2. `media/` contiene documentos reales de obras: agregarlo al `.gitignore`.
3. `celerybeat-schedule` es un archivo generado al ejecutar Celery: agregarlo al `.gitignore`.

## 10. Archivos modificados y nuevos

**Nuevos (10):**
`sinergi/seguridad.py`, `sinergi/tests.py`, `usuarios/forms.py`, `templates/_campos_form.html`, `templates/panel_form.html`, `templates/solicitud_asignar.html`, `usuarios/migrations/0002_separar_admin_superusuario.py`, `proyectos/migrations/0002_gestion_proyectos.py`, `proyectos/migrations/0003_solicitudes_proyectos.py`, `proyectos/migrations/0004_documentos_nombre_aleatorio.py`

**Modificados (26):**

| Grupo | Archivos |
|---|---|
| Configuración | `.env.example`, `.gitignore`, `docker-compose.yml`, `celerybeat-schedule`, `sinergi/settings.py`, `sinergi/urls.py` |
| App `usuarios` | `models.py`, `views.py`, `urls.py`, `admin.py`, `tests.py` |
| App `proyectos` | `models.py`, `views.py`, `urls.py`, `forms.py`, `admin.py`, `tests.py` |
| App `web` | `views.py` |
| Plantillas | `base_paginas.html`, `base_usuarios.html`, `bloqueo.html`, `pagina_contacto.html`, `usuario_admin.html`, `usuario_cliente.html`, `usuario_empresa.html` |
| Estilos | `static/css/style_usuarios.css` |


---
---

# Parte 2 — Empresas, archivado, peticiones y solicitudes desde el portal

**Fecha:** 11-10-2026
**Verificación:**
- 35/35 tests aprobados (20 anteriores + 15 nuevos).
- Migraciones probadas con datos del esquema anterior, hacia adelante y en reversa, sin pérdida de información.
- `check --deploy` sin advertencias nuevas.
- 18 tablas contadas en una BD limpia.

## P2.1 Empresas

**Antes:** la empresa del cliente era un texto libre (`empresa_cliente`). "ACME SpA" y "acme spa" contaban como dos empresas distintas.

**Ahora** existe el modelo **`Empresa`** con estos campos: razón social (única, sin distinguir mayúsculas), RUT (opcional y único, con dígito verificador validado), giro, dirección, teléfono, correo, activa y fecha de creación.

- **Usuarios:** `CustomUser.empresa` es una FK con PROTECT. Una empresa con usuarios no se puede borrar; se desactiva.
- **Proyectos:** `Proyecto.empresa` guarda la empresa mandante. Se toma del cliente al crear el proyecto y no cambia aunque el contacto cambie de empresa después.
- **Sucursal:** `Proyecto.sucursal` es un texto **opcional**. La relación formal empresa ↔ sucursal se definirá más adelante con Sinergi.
- **Alta de clientes:** se elige una empresa existente o se escribe una nueva. Si ya existe con ese nombre, se reutiliza en vez de duplicarse.
- **Panel admin:** nueva pestaña **"7. Empresas"** con la lista (RUT, contacto, n.º de clientes y de proyectos), opción de crear y de editar.
- **Migración sin pérdida:** cada texto distinto de `empresa_cliente` se convirtió en una `Empresa` (normalizando espacios y mayúsculas) y se vinculó a sus usuarios y proyectos. Luego se eliminó la columna antigua. La migración es reversible.

## P2.2 Archivado con eliminación a los 60 días

Los botones "Eliminar" y "Borrar" de proyectos y solicitudes se reemplazaron por **"Archivar"**.

```
 Activo ──[Archivar]──► Archivado ──(60 días)──► Eliminado automáticamente
   ▲                       │
   └──────[Restaurar]──────┤
                           └──[Eliminar definitivo + escribir código]──► Eliminado
```

- **Quién:** solo el ADMIN archiva, restaura y elimina.
- **Mientras está archivado:**
  - el cliente y el empleado no lo ven;
  - no se puede editar ni descargar sus documentos (salvo el admin);
  - sus peticiones quedan ocultas.
- **Pestaña "8. Archivados":** lista proyectos y solicitudes archivados con la cuenta regresiva ("se elimina en N días"), el botón **Restaurar** y la **Eliminación definitiva**.
  - Para eliminar definitivamente hay que escribir el código exacto (por ejemplo `SNG-12`).
  - Solo funciona sobre algo ya archivado; un clic accidental no borra nada.
- **Eliminación automática:** la tarea diaria de Celery Beat `proyectos.tasks.purgar_archivados` elimina lo que lleva más de `DIAS_ARCHIVO` días archivado (60 por defecto, configurable en `.env`).
- **Al eliminar un proyecto** se borran sus documentos (incluidos los archivos físicos), peticiones, mensajes y bitácora. Antes de borrar queda constancia en el Registro de Actividad.
- **Campos agregados** a `Proyecto` y `SolicitudProyecto` mediante el modelo abstracto `Archivable`: `archivado_en` y `archivado_por`.

## P2.3 Solicitudes de proyecto: dos orígenes, un mismo modelo

| | Contacto web (`WEB`) | Portal cliente (`PORTAL`) |
|---|---|---|
| Quién | Visitante sin cuenta | Cliente con cuenta |
| Datos | Contacto, empresa, especialidad, descripción | Nombre de la obra, especialidad, ubicación, sucursal, fecha tentativa, descripción. **Los datos de contacto y empresa se completan solos desde la cuenta** |
| Flujo del admin | Asignar cliente (nuevo o existente) → APROBADA → Registrar proyecto | **Crear Proyecto directo** (no pasa por asignar cuenta). Al guardar, la solicitud queda APROBADA automáticamente |
| Antispam | 5 capas (honeypot, tiempo, contenido, duplicados, límite por IP) | Requiere sesión iniciada. Máximo 5 solicitudes pendientes por cliente |

- **Estandarización:** ambas usan `SolicitudProyecto`, que ahora tiene los campos `origen`, `nombre_proyecto`, `ubicacion`, `sucursal` y `fecha_tentativa`. El método `datos_proyecto()` arma el formulario de proyecto prellenado en los dos casos, así que se reutiliza el mismo código.
- **Portal cliente:**
  - botón **"+ Solicitar Nuevo Proyecto"**;
  - pestaña **"5. Mis Solicitudes"** con el estado de cada solicitud y el proyecto creado a partir de ella.
- **Panel admin:** cada solicitud muestra su origen (CONTACTO WEB / PORTAL CLIENTE) y el botón que le corresponde.

## P2.4 Peticiones (chat cliente ↔ Sinergi)

El chat dejó de ser simulado. Cada conversación es una **petición** con estado, y queda guardada en la base de datos.

- **Abrirla:** el **cliente** (consulta, cambio, documento, visita, reclamo u otro) **o el personal de Sinergi** (por ejemplo, el empleado pide un plano al cliente).
- **Estados:**
  - **Abierta:** recién creada.
  - **En proceso:** pasa a este estado al responder Sinergi.
  - **Cerrada:** cualquiera de los dos lados puede cerrarla. Solo el personal puede reabrirla. Cerrada no admite mensajes nuevos.
- **Mensajes en tiempo real:**
  - con la conversación abierta, los mensajes nuevos aparecen solos cada 4 segundos, sin recargar;
  - el aviso de mensajes nuevos del menú del panel se actualiza cada 30 segundos.
  - (Funciona con consultas periódicas; no requiere WebSockets.)
- **Marca de leído:** al abrir la conversación queda marcada como leída. Bajo cada mensaje propio aparece en pequeño **"Enviado"** o **"Leído ✓"** cuando el otro lado la abrió.
- **Notas internas:** el personal puede marcar un mensaje como nota interna; el cliente nunca la ve.
- **Registro permanente:** los mensajes no se editan ni se borran. Solo desaparecen si el proyecto se elimina definitivamente.
- **"Observar" documento** (panel del empleado): antes era simulado. Ahora crea una petición tipo "documento" dirigida al cliente con el motivo de la observación.
- **Permisos:**
  - cliente: sus peticiones;
  - empleado: las de sus proyectos;
  - admin: todas.
  - Cualquier otro acceso recibe un 404.

## P2.5 Bitácora de avance y Registro de Actividad

- **Bitácora (`ActualizacionProyecto`):** cada cambio de avance o estado guarda porcentaje, estado, comentario, autor y fecha.
  - El empleado puede agregar un comentario para el cliente al actualizar el avance.
  - El cliente ve las últimas 5 entradas en la ficha de su obra.
- **Registro de Actividad (`RegistroActividad`):** registra quién hizo qué y cuándo.
  - **Acciones registradas:** crear, editar, archivar, restaurar, eliminar, aprobar, rechazar, solicitar, subir documento, cerrar y reabrir.
  - Guarda usuario, objeto (como texto), detalle e IP. Como el objeto queda en texto, **sobrevive aunque el proyecto, la solicitud o el usuario se eliminen**.
  - Pestaña **"9. Registro de Actividad"** en el panel admin (últimos 150 eventos). En Django Admin es de solo lectura.

## P2.6 Base de datos actual

**Modelos propios: 9** (antes 4) · **Tablas totales: 18** (antes 13)

| Modelo | Tabla | Estado | Para qué |
|---|---|---|---|
| `Empresa` | `usuarios_empresa` | **Nuevo** | Empresa mandante (razón social, RUT, contacto) |
| `CustomUser` | `usuarios_customuser` | Modificado | `empresa_cliente` (texto) → `empresa` (FK) |
| `SolicitudProyecto` | `proyectos_solicitudproyecto` | Modificado | + `origen`, `nombre_proyecto`, `ubicacion`, `sucursal`, `fecha_tentativa`, archivado |
| `Proyecto` | `proyectos_proyecto` | Modificado | + `empresa` (FK), `sucursal`, archivado |
| `Documento` | `proyectos_documento` | Sin cambios | — |
| `ActualizacionProyecto` | `proyectos_actualizacionproyecto` | **Nuevo** | Bitácora de avance |
| `Peticion` | `proyectos_peticion` | **Nuevo** | Conversación con estado y marcas de leído |
| `MensajePeticion` | `proyectos_mensajepeticion` | **Nuevo** | Mensajes (incluye notas internas) |
| `RegistroActividad` | `proyectos_registroactividad` | **Nuevo** | Auditoría |

**Las 18 tablas:**

| Grupo | Tablas |
|---|---|
| Propias (11) | `usuarios_empresa`, `usuarios_customuser`, `usuarios_customuser_groups`, `usuarios_customuser_user_permissions`, `proyectos_proyecto`, `proyectos_documento`, `proyectos_solicitudproyecto`, `proyectos_actualizacionproyecto`, `proyectos_peticion`, `proyectos_mensajepeticion`, `proyectos_registroactividad` |
| Django (7) | `auth_group`, `auth_group_permissions`, `auth_permission`, `django_admin_log`, `django_content_type`, `django_migrations`, `django_session` |

**Relaciones nuevas y su comportamiento al borrar:**

| Relación | Al borrar | Motivo |
|---|---|---|
| `CustomUser.empresa`, `Proyecto.empresa` | PROTECT | Una empresa con historial no se borra; se desactiva |
| `Peticion.cliente` | PROTECT | Un cliente con conversaciones no se borra; se desactiva |
| `Peticion.proyecto`, `ActualizacionProyecto.proyecto` | CASCADE | Solo se borran al eliminar definitivamente el proyecto |
| `MensajePeticion.peticion` | CASCADE | Igual que la anterior |
| `MensajePeticion.autor`, `RegistroActividad.usuario` | SET_NULL | Borrar un usuario no borra lo que escribió ni el registro de lo que hizo |

**Migraciones nuevas (5):**

| Migración | Contenido |
|---|---|
| `usuarios/0003_empresas` | Tabla `Empresa` + FK `CustomUser.empresa` |
| `usuarios/0004_migrar_empresa_cliente` | Datos: texto → `Empresa` (reversible) |
| `usuarios/0005_quitar_empresa_cliente` | Elimina la columna de texto |
| `proyectos/0005_empresas_archivado_peticiones` | Archivado, empresa/sucursal en proyecto, campos del portal en solicitud, bitácora, peticiones, mensajes, registro de actividad |
| `proyectos/0006_proyectos_empresa_existente` | Datos: asigna la empresa a los proyectos existentes |

## P2.7 Funciones por rol (estado actual)

| Función | Visitante | Cliente | Empleado | Admin página | Superusuario |
|---|:-:|:-:|:-:|:-:|:-:|
| Solicitud de proyecto desde contacto web | ✅ | — | — | — | — |
| **Solicitud de proyecto desde el portal** | — | ✅ | — | — | — |
| Ver sus solicitudes y su estado | — | ✅ | — | ✅ todas | ✅ |
| Ver proyectos + bitácora de avance | — | ✅ propios | ✅ asignados | ✅ todos | ✅ |
| Actualizar avance con comentario | — | ❌ | ✅ | vía Editar | vía Editar |
| Descargar documentos | — | ✅ propios | ✅ asignados | ✅ todos | ✅ |
| Subir / eliminar documentos | — | ❌ | ✅ sus proyectos | eliminar | Django Admin |
| Registrar / editar proyectos | — | ❌ | ✅ propios | ✅ | ✅ |
| **Archivar / restaurar / eliminar definitivo** | — | ❌ | ❌ | ✅ | ✅ |
| **Peticiones (chat)** | — | ✅ las suyas | ✅ sus proyectos | ✅ todas | ✅ |
| Notas internas en peticiones | — | ❌ (no las ve) | ✅ | ✅ | ✅ |
| Cerrar petición / reabrir | — | cerrar | ambas | ambas | ambas |
| **Gestionar empresas** | — | — | — | ✅ | ✅ |
| Gestionar usuarios | — | — | — | ✅ | ✅ |
| **Ver Registro de Actividad** | — | — | — | ✅ | ✅ (solo lectura) |
| Django Admin | — | ❌ | ❌ | ❌ | ✅ |

## P2.8 Seguridad aplicada en lo nuevo

- **Control de acceso:** todo pasa por consultas filtradas por rol y dueño (`peticiones_visibles`, `_proyectos_editables`, `_solo_admin`). Cualquier acceso indebido recibe 404, sin revelar que existe.
- **XSS en el chat:** los mensajes se insertan con `textContent`, que nunca interpreta HTML. La bandeja usa el escape automático de Django. Hay test con `<script>`.
- **CSRF:** el envío de mensajes por `fetch` usa el token del formulario. Archivar, restaurar, eliminar, cerrar y reabrir solo funcionan por POST.
- **Abuso:** máximo 5 solicitudes pendientes por cliente desde el portal; mensajes de hasta 3.000 caracteres.
- **Borrado seguro:** la eliminación definitiva exige que el objeto esté archivado y que se escriba su código. Además, queda auditada.
- **RUT:** se valida el dígito verificador (módulo 11).

## P2.9 Pruebas automáticas (35 en total)

| Test nuevo | Verifica |
|---|---|
| `ArchivadoTests` | Archivar oculta, restaurar devuelve, el código es obligatorio, solo el admin archiva, eliminación automática a los 60 días, registro que sobrevive |
| `SolicitudPortalTests` | El cliente solicita con datos autocompletados, el admin crea el proyecto directo, la solicitud queda aprobada, límite de pendientes |
| `PeticionesTests` | Conversación completa, no leídos, marca de leído, nota interna invisible para el cliente, cierre y reapertura, aislamiento entre clientes y empleados, XSS |
| `BitacoraTests` | La actualización queda registrada con comentario y la ve el cliente |
| `EmpresaTests` | Validación de RUT, empresas sin duplicados, cliente con empresa nueva o existente |
| `PaginasPorRolTests` | Todas las pantallas cargan para cada rol |

## P2.10 Pendientes y decisiones abiertas

| Tema | Estado |
|---|---|
| Sucursal formal (empresa ↔ sucursales) | Pendiente de definir con Sinergi. Hoy es un texto opcional en proyecto y solicitud |
| Notificaciones por correo (Brevo) y APIs | Se verán al final, como acordamos |
| Respaldos automáticos de PostgreSQL y `media/` | Pendiente |
| Adjuntos en peticiones | No implementado (reabriría la subida de archivos por clientes) |
| Más de un empleado por proyecto | No implementado (hoy, un encargado) |
| `Diccionario_Datos_Sinergi.docx` | Actualizar con la sección P2.6 |
| Prueba en navegador real del chat | Verificado con tests y revisión de sintaxis JS; falta probarlo manualmente en el navegador |

## P2.11 Archivos de la Parte 2

**Nuevos:** `proyectos/tasks.py`, `templates/_peticiones.html`, `templates/peticion_detalle.html`, `templates/_bitacora.html`, `templates/_archivados.html` y las 5 migraciones de P2.6.

**Modificados:**

| Grupo | Archivos |
|---|---|
| App `usuarios` | `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `tests.py` |
| App `proyectos` | `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `tests.py` |
| Configuración y pruebas | `sinergi/settings.py` (`DIAS_ARCHIVO`, `CELERY_BEAT_SCHEDULE`), `sinergi/tests.py` |
| Plantillas | `usuario_admin.html`, `usuario_cliente.html`, `usuario_empresa.html` |
| Estilos | `static/css/style_usuarios.css` |

**URLs reemplazadas:** `proyectos:eliminar` y `proyectos:eliminar_solicitud` → `proyectos:archivo` (archivar, restaurar y eliminar).


---
---

# Parte 3 — Control de obra: fases y subfases

**Fecha:** 11-10-2026
**Verificación:** 40/40 tests aprobados (35 anteriores + 5 nuevos). Sin migraciones pendientes.

## P3.1 Qué cambió

**Antes:** el cronograma que veía el cliente eran 4 etapas fijas, calculadas solo desde el porcentaje de avance.

**Ahora** cada proyecto tiene **fases** y cada fase puede tener **subfases**. El empleado a cargo y el admin pueden:

- **Agregar** fases (alta rápida o formulario completo) y subfases.
- **Editar** nombre, descripción (visible para el cliente), fechas planificadas o fecha límite, y estado.
- **Cambiar el estado** con un clic: Iniciar → ✓ Completar → Reabrir.
- **Reordenar** con ↑ y ↓.
- **Quitar** una fase (con sus subfases) o una subfase, con confirmación. Queda en el Registro de Actividad.
- **Cargar 4 fases estándar** (Levantamiento, Ingeniería, Inspección y faena, Recepción final). Se marcan según el avance que ya tenía el proyecto, así el porcentaje no se pierde.

## P3.2 Avance automático

- **Avance de una fase:**
  - con subfases: % de subfases completadas;
  - sin subfases: 100 % si está completada y 0 % si no.
- **Estado de una fase con subfases:** se deduce de ellas. Todas completadas → Completada; alguna iniciada → En curso.
- **Avance del proyecto:** con fases definidas es el **promedio del avance de sus fases** y se actualiza solo.
  - El campo de porcentaje manual se bloquea.
  - Cada cambio queda en la **bitácora** que ve el cliente, por ejemplo "Ingeniería › Planos: Completada".
- **Proyectos sin fases:** siguen igual que antes (porcentaje manual y cronograma referencial). No hay regresión para los proyectos existentes.

## P3.3 Página "Control de Obra" (empleado a cargo y admin)

Ruta `proyectos/<id>/control/`. Reúne en una sola pantalla:

- avance general, estado y comentario para el cliente;
- gestión de fases y subfases;
- documentos (subir, descargar y eliminar);
- ficha de la obra;
- peticiones de la obra;
- bitácora completa con autor.

**Acceso:**
- **Admin:** desde "4. Supervisión de Proyectos", al hacer clic en el nombre del proyecto o en el botón **"Control de Obra"**. También desde la Auditoría Documental. Tiene **las mismas funciones que el empleado** sobre cualquier proyecto.
- **Empleado:** botón **"Control de Obra (fases y documentos)"** en cada proyecto asignado.
- **Otros:** un empleado no asignado recibe 404 y un cliente recibe 403.

**Cambios relacionados:**
- La subida de documentos ahora pasa por una sola vista (`proyectos:subir_documento`), que usan tanto el empleado como el admin. Antes estaba dentro del panel del empleado.
- `actualizar_proyecto` ahora acepta también al admin.

## P3.4 Lo que ve el cliente

En "Mis Proyectos", el cronograma muestra las fases reales con:
- su estado y % de avance;
- las fechas planificadas;
- la descripción;
- las subfases con ✓ (completada, con fecha), ● (en curso) u ○ (pendiente, con fecha límite).

## P3.5 Base de datos

**Modelos propios: 11** (antes 9) · **Tablas totales: 20** (antes 18)

| Modelo | Tabla | Campos |
|---|---|---|
| `Fase` | `proyectos_fase` | proyecto (FK, CASCADE), nombre, descripción, orden, estado, completada_en, fecha_inicio, fecha_termino |
| `Subfase` | `proyectos_subfase` | fase (FK, CASCADE), nombre, descripción, orden, estado, completada_en, fecha_limite |

- Ambos heredan del modelo abstracto `Etapa`. Estados: Pendiente, En curso, Completada.
- Migración: `proyectos/0007_fases_subfases`.

## P3.6 Pruebas nuevas

| Test | Verifica |
|---|---|
| `ControlDeObraTests` (4) | Alta de fases y subfases, estado deducido, avance automático con su entrada en la bitácora, reordenar, bloqueo del avance manual, cronograma visible para el cliente, eliminación con recálculo, fases estándar sin perder avance, admin con las mismas funciones que el empleado, permisos |
| `DocumentosTests.test_admin_sube_desde_control_de_obra` | Subida de documentos por el admin |
| `PaginasPorRolTests` | Ampliado: control de obra y formularios de fase y subfase |

## P3.7 Archivos

**Nuevos:**
- `templates/proyecto_control.html`
- `templates/_boton_etapa.html`
- `proyectos/migrations/0007_fases_subfases.py`

**Modificados:**

| Grupo | Archivos |
|---|---|
| App `proyectos` | `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `tests.py` |
| Otras apps | `usuarios/views.py`, `sinergi/tests.py` |
| Plantillas | `_hitos_proyecto.html`, `panel_form.html`, `usuario_empresa.html`, `usuario_admin.html` |
| Estilos | `static/css/style_usuarios.css` |

## P3.8 Incidente: "relation proyectos_fase does not exist" y prevención

**Causa:** el contenedor `web` ejecuta `migrate` solo al arrancar. `runserver` recargó el código nuevo sin reiniciar el contenedor, así que la migración `0007_fases_subfases` quedó sin aplicar y el panel falló.

**Solución:**
- Se aplicó la migración en la BD de Docker.
- Se reiniciaron `celery-worker` y `celery-beat` para que carguen la tarea de borrado de archivados (Celery no recarga el código solo).

**Prevención:** nuevo middleware de desarrollo `sinergi/desarrollo.py` (`migraciones_automaticas`).
- Solo se activa con `DEBUG=True`.
- En la primera petición de cada proceso revisa si hay migraciones pendientes y las aplica, dejando un aviso en el log.
- Como el recargador de Django crea un proceso nuevo con cada cambio de código, ninguna migración nueva vuelve a quedar sin aplicar.
- Se probó en el escenario real: se revirtió la `0007`, se visitó el sitio y la migración se aplicó sola.
- En producción (`DEBUG=False`) no se usa: ahí `migrate` debe ser parte del despliegue.

**Verificación completa posterior:**
- 40/40 tests aprobados también sobre **PostgreSQL** dentro del contenedor.
- Recorrido de solo lectura sobre los datos reales: 51 pantallas, cada usuario activo con su rol, **0 fallas**.

**Dato a completar:** el cliente `Clientemega` no tenía empresa en el formato antiguo, así que quedó sin `Empresa`, y su proyecto `waos enterteiment` también. Se corrige asignándole una empresa en Gestión de Usuarios → Editar; el proyecto la toma la próxima vez que se guarde.


---
---

# Parte 4 — Avance 100 % automático, diagrama del proyecto y limpieza de perfiles

**Fecha:** 11-10-2026
**Verificación:**
- 43/43 tests aprobados en SQLite y en **PostgreSQL** (contenedor).
- Recorrido de solo lectura sobre los datos reales: 104 pantallas, 0 fallas.
- La migración `0008` la aplicó sola el middleware de desarrollo (P3.8).

## P4.1 El avance ya no se ingresa a mano

- `porcentaje_avance` quedó como **no editable** en el modelo. No aparece en ningún formulario, ni en Django Admin.
- **Regla única** (`Proyecto.avance_calculado`):
  - estado **Finalizado** → 100 %;
  - en otro caso → promedio del avance de sus fases;
  - **sin fases → 0 %**.
- **Se quitó** el formulario "Porcentaje avance / Estado operativo / Comentario" del panel del empleado y de la página Control de Obra. En su lugar se muestra la barra de avance calculado.
- **El estado del proyecto** (En Curso / Pausado / Finalizado) se cambia desde "Editar Datos" o con el botón "Marcar Proyecto como Finalizado". Cada cambio queda en la bitácora ("Estado del proyecto: Pausado") y recalcula el avance.
- **Migración `proyectos/0008_avance_automatico`:** recalculó el avance de los proyectos existentes con la nueva regla.

## P4.2 Fases

- **Sin datos por defecto:** un proyecto nuevo no muestra ningún cronograma. Si no tiene fases, el cliente ve "Las fases de esta obra aún no han sido definidas".
- **"Cargar 4 fases estándar"** ahora crea fases genéricas, todas pendientes:
  1. Levantamiento de requerimientos
  2. Diseño e ingeniería
  3. Ejecución y supervisión
  4. Cierre y entrega
- **Se quitó el reordenamiento** (↑ ↓). Las fases quedan en el orden en que se crean.

## P4.3 Control de Obra: solo gestión de fases

La página `proyectos/<id>/control/` quedó con:
- encabezado del proyecto;
- avance calculado (solo lectura);
- gestión de fases y subfases (agregar, editar, cambiar estado, eliminar);
- selector **Lista / Diagrama**.

**Se quitaron** la subida y el listado de documentos, la ficha, las peticiones y la bitácora. Los documentos se siguen gestionando desde el panel del empleado (subir) y la Auditoría Documental del admin (eliminar).

## P4.4 Diagrama del proyecto

Vista gráfica de las fases y subfases con el estado del momento:
- recuadro del proyecto con su avance;
- fases conectadas por flechas, con color según estado (gris pendiente, azul en curso, verde completada);
- barra de % de cada fase, fechas y subfases con ✓ / ● / ○;
- leyenda.

En pantallas angostas las fases se apilan en vertical.

**Dónde se ve:**
- **Cliente:** botón **"Ver Diagrama del Proyecto"** en la ficha de cada obra. Abre la página `proyectos/<id>/diagrama/` con la fecha y hora de la foto y el botón **"Imprimir / Guardar PDF"**.
- **Empleado y admin:** pestaña **"Diagrama"** dentro del Control de Obra, más el botón "Abrir Diagrama (imprimible)".
- **Permisos:** cliente dueño, empleado a cargo y admin. Otro cliente recibe 404; un proyecto archivado también.

## P4.5 Perfiles

- **Se quitaron** la "Matriz de Responsabilidades" del perfil del empleado y los "Privilegios Exclusivos del Administrador" del perfil del admin.
- El perfil del empleado ahora se llama "Mi Perfil".

## P4.6 Base de datos

Sin tablas nuevas: siguen siendo **20**. Migración nueva: `proyectos/0008_avance_automatico` (campo no editable + recálculo de datos).

## P4.7 Archivos

**Nuevos:** `templates/_diagrama_fases.html`, `templates/proyecto_diagrama.html`, `proyectos/migrations/0008_avance_automatico.py`

**Modificados:**

| Grupo | Archivos |
|---|---|
| App `proyectos` | `models.py`, `forms.py`, `views.py`, `urls.py`, `tests.py` |
| Otras apps | `usuarios/views.py`, `sinergi/tests.py` |
| Plantillas | `_hitos_proyecto.html`, `proyecto_control.html`, `usuario_empresa.html`, `usuario_admin.html`, `usuario_cliente.html` |
| Estilos | `static/css/style_usuarios.css` |

---

## P4.8 Ficha de la obra y bitácora coherentes

- **Ficha única** (`templates/_ficha_proyecto.html`), la misma para el portal cliente y el panel del empleado.
  - Campos: empresa, contacto, encargado, estado, avance, inicio, término estimado, especialidad, ubicación, sucursal, documentos y descripción.
  - **Antes** el encabezado del empleado mostraba el usuario como si fuera la empresa ("Empresa: Clientemega"), mientras la ficha decía "Cliente: —". Además, la ficha del empleado no mostraba avance ni estado. Ahora ambos dicen "Sin empresa asignada" cuando falta la empresa.
- **Bitácora siempre al día:** los cambios hechos por el superusuario en Django Admin (estado del proyecto o fases) ahora también recalculan el avance y quedan registrados, igual que desde el portal.
- **Verificación:**
  - 45/45 tests (SQLite y PostgreSQL), incluido `FichaYBitacoraCoincidenTests`: tras cada camino de cambio, la última entrada de la bitácora es igual al avance y estado de la ficha, y cliente y empleado ven la misma ficha.
  - En los datos reales, ambos proyectos coinciden.
  - Recorrido de 128 pantallas sin fallas.

---

## P4.9 Bitácora de avance = cambios reales de fases y subfases

- **Problema:** la bitácora del "Desglose de Obra" solo anotaba algo cuando el % cambiaba. Por eso no aparecían las fases/subfases agregadas, editadas o renombradas, ni los cambios a "En curso" (no mueven el %), y la bitácora no calzaba con las fases mostradas al lado.
- **Ahora** (`Proyecto.recalcular_avance`): cada cambio en fases/subfases o en el estado del proyecto deja una entrada, aunque el % no varíe. Ejemplos de texto:
  - `Fase "X" agregada (Pendiente)` / `Fase "X" editada (En curso)`
  - `Subfase "Fase › Sub" agregada/editada (estado)`
  - `Fase › Sub: Completada`, `Se quitó la fase "X"`, `Fases estándar cargadas`, `Estado del proyecto: Pausado`
- Un clic repetido sobre el mismo estado no agrega entradas duplicadas.
- En Django Admin, guardar un proyecto solo anota "Fases editadas" si realmente cambiaron sus fases.
- **Portal cliente:** se quitó el bloque "Archivos de la Obra / Sin documentos emitidos" de la Ficha de la Obra. Los documentos siguen en la pestaña Documentos.
- **Datos reales:** las entradas antiguas (de la época del % manual y de fases ya renombradas o quitadas) no se borraron. Quedan como historial hasta que el usuario decida limpiarlas.
- **Verificación:** 46/46 tests en SQLite y PostgreSQL (nuevo: `test_cambios_de_fases_sin_cambio_de_avance_tambien_quedan`).
- **Archivos:** `proyectos/models.py`, `proyectos/views.py`, `proyectos/admin.py`, `proyectos/tests.py`, `templates/usuario_cliente.html`.

---

## P4.10 Peticiones: estado editable y tarjetas por proyecto

- **Estado editable:**
  - El empleado a cargo y el admin cambian el estado con un selector (Abierta / En proceso / Cerrada), desde la bandeja o desde la conversación.
  - Cerrar guarda fecha y autor del cierre; volver a otro estado lo reabre (se reemplazó el botón "Reabrir").
  - El cliente sigue pudiendo solo "Marcar como resuelta y cerrar".
  - Cada cambio queda en el Registro de Actividad (Cierre / Reapertura / Edición, con el estado nuevo).
  - Un estado inválido o sin cambio responde 404.
- **Bandeja en tarjetas por proyecto:**
  - Una tarjeta por obra con código, nombre, estado de la obra y número de peticiones.
  - Las peticiones sin proyecto van en "Consultas generales".
  - Primero aparece la obra con actividad más reciente.
  - Cada petición muestra asunto, código, tipo, cliente (solo para el personal), última actividad, "NUEVO MENSAJE", estado y "Abrir chat".
- **Chat en tiempo real:**
  - La etiqueta de estado se actualiza con color incluido.
  - Si el otro lado cierra o reabre la petición, la página se recarga sola.
- **Verificación:** 47/47 tests en SQLite y PostgreSQL (nuevo: `test_personal_edita_el_estado_y_bandeja_por_proyecto`). Recorrido de 128 pantallas con datos reales sin fallas.
- **Archivos:**
  - Nuevo: `templates/_estado_peticion.html`.
  - Modificados: `proyectos/views.py` (`estado_peticion`, `_bandeja`), `templates/_peticiones.html`, `templates/peticion_detalle.html`, `proyectos/tests.py`.

---

## P4.11 Observar documento: el nombre del documento va en el mensaje

- **Antes:** al enviar una observación ("Solicitar Corrección al Cliente"), el primer mensaje del chat llevaba solo el motivo escrito; el documento aparecía únicamente en el asunto.
- **Ahora:** el modal envía el id del documento. El primer mensaje queda así: `Documento observado: <nombre>` + línea en blanco + motivo.
- **Seguridad:**
  - El nombre se toma de la base de datos, no del navegador.
  - Solo se usa si el documento pertenece a la misma obra de la petición. Un id ajeno o inválido se ignora y se envía únicamente el motivo.
- **Verificación:** 48/48 tests en SQLite y PostgreSQL (nuevo: `test_observacion_de_documento_incluye_su_nombre`).
- **Archivos:** `proyectos/views.py` (`nueva_peticion`), `templates/usuario_empresa.html`, `proyectos/tests.py`.

---

## P4.12 El admin también puede observar documentos

- La **Auditoría Documental** del admin tiene el botón **Observar** en cada documento, igual que el panel del empleado.
- Abre el mismo modal ("Solicitar Revisión / Corrección al Cliente"). Envía al cliente de la obra una petición de tipo documento con `Documento observado: <nombre>` y el motivo.
- El modal y sus funciones se movieron a un parcial compartido, `templates/_modal_observar.html`, para no duplicar código entre ambos paneles.
- **Verificación:** 48/48 tests en SQLite y PostgreSQL (`test_observacion_de_documento_incluye_su_nombre` ahora cubre también al admin).
- **Archivos:**
  - Nuevo: `templates/_modal_observar.html`.
  - Modificados: `templates/usuario_admin.html`, `templates/usuario_empresa.html`, `proyectos/tests.py`.

---

## P4.13 Portal: menú lateral anclado, header nuevo, logo y favicon

- **Menú lateral (escritorio):**
  - Pasa de 256 a 272 px de ancho y queda anclado a la altura de la pantalla, bajo la barra superior.
  - Ya no se estira con el contenido. Si no cabe, hace scroll propio, y su pie ("Administración General", horario, etc.) queda abajo.
  - En móvil sigue apilado arriba, como antes.
  - Textos del menú alineados a la izquierda.
- **Header del portal:**
  - Ahora es blanco, con una franja roja corporativa arriba, el **logo real** de Sinergi y el nombre del panel (Panel de Administración / Portal de Clientes / Panel de Ingeniería).
  - A la derecha, el usuario (iniciales, nombre y empresa o rol) y un botón "Cerrar Sesión".
  - Es un único parcial, `templates/_header_portal.html`, usado por los 3 paneles y por `base_usuarios.html` (formularios, chat, control de obra). Antes eran 4 copias distintas.
- **Detalles estéticos leves:** sombra suave bajo el header, acento rojo en la pestaña activa e íconos del menú en azul al pasar o al estar activos.
- **Sitio público:** el logo `static/sinergi-logo.png` reemplaza al logo dibujado en el header y en el footer de todas las páginas (Inicio incluido).
  - Va sobre una placa blanca, porque el texto del logo es gris oscuro y el fondo del header es oscuro.
  - Al hacer scroll se achica igual que antes.
- **Favicon:** `static/loader.png` es el ícono de pestaña en todas las páginas (sitio público y portal).
- **Verificación:**
  - 48/48 tests en SQLite y PostgreSQL; recorrido de 163 pantallas por rol sin fallas; páginas públicas y favicon responden 200.
  - Capturas revisadas en escritorio y ancho móvil.
- **Archivos:**
  - Nuevo: `templates/_header_portal.html`.
  - Modificados: `templates/base_paginas.html`, `templates/base_usuarios.html`, `templates/usuario_admin.html`, `templates/usuario_cliente.html`, `templates/usuario_empresa.html`, `static/css/style_usuarios.css`.

---
---

# Parte 5 — Asistente IA para clientes y centro de ayuda público

**Fecha:** 19-10-2026 · **Commit:** `cc455dd` ("Avance más del 50%", SiBenavente) · registrado el 25-10-2026 a partir del código.
**Verificación:** 56/56 tests aprobados en **PostgreSQL** (contenedor), 8 de ellos nuevos para el asistente.

## P5.1 Carpeta del sistema renombrada

- `FASE 2/Evidencias Proyecto/Sinergi.cl/` pasó a llamarse **`FASE 2/Evidencias Proyecto/Evidencias Sistema/`**.
- `docker compose` y todos los comandos se ejecutan ahora desde esa carpeta.
- **Nuevo `.dockerignore`:** la imagen de Docker no copia `.env`, `venv/`, `.git/`, `__pycache__/` ni `celerybeat-schedule`.
- **`.env.example`:**
  - Se corrigió el puerto de `DATABASE_URL` (`6767` → `5432`).
  - Se agregaron `LLM_API_KEY`, `LLM_BASE_URL` y `LLM_MODEL`.

## P5.2 Asistente IA del portal cliente (nueva app `asistente`)

- **Qué es:** una burbuja de chat flotante en el portal del cliente (`templates/_asistente_cliente.html`, incluida en `usuario_cliente.html`). Responde preguntas sobre Sinergi y sobre los proyectos, solicitudes y peticiones del propio cliente.
- **Proveedor:** **Groq**, mediante una API compatible con OpenAI (`asistente/llm.py`, sin librerías nuevas: usa `urllib`).
  - Modelo por defecto: `openai/gpt-oss-120b`.
  - Se cambia solo con variables de entorno: `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` y `LLM_TIMEOUT` (25 s).
- **Endpoint:** `POST /api/chat/cliente/` con `{"mensaje": "..."}` devuelve `{"respuesta": "..."}`. `DELETE` reinicia la conversación. Se implementó con Django REST Framework (`asistente/views.py`).
- **Seguridad:**
  - Solo pueden usarlo usuarios con rol **CLIENTE**; los demás reciben 403.
  - **Aislamiento por cliente** (`asistente/contexto.py`): el *system prompt* se arma en el servidor en cada pregunta, solo con los proyectos activos donde `cliente = usuario autenticado`. Los datos de otros clientes y las notas internas de Sinergi nunca se envían al modelo.
  - La clave del proveedor vive solo en `.env` y el navegador nunca la ve. El historial (los últimos 6 mensajes) se guarda en la sesión del servidor.
  - Las preguntas tienen un máximo de 800 caracteres.
  - Hay un límite de **20 mensajes por cliente cada 10 minutos** (respuesta 429), con el mismo contador de `sinergi/seguridad.py` que usa el login.
  - Sin `LLM_API_KEY` la API responde **503** ("aún no está configurado"). Si el proveedor falla, responde **502** con un mensaje amable.
  - Las respuestas se muestran como texto plano: `limpiar_markdown` quita negritas, títulos y código.
- **Pruebas** (`asistente/tests.py`, 8 tests): el contexto solo incluye datos del cliente; los mensajes al modelo no contienen datos ajenos; historial en sesión y reinicio; solo clientes; validación y límite; 503 sin clave; 502 ante error del proveedor; limpieza de markdown.

## P5.3 Centro de ayuda del sitio público

- **Qué es:** una burbuja de **preguntas frecuentes** en todas las páginas públicas (`templates/_ayuda_publica.html`, incluida en `base_paginas.html`).
- **No usa IA:** las respuestas están escritas en la plantilla, y un buscador las filtra ignorando tildes.

## P5.4 Migración `proyectos/0009_normalizar_estados_heredados`

- Convierte los estados heredados de una versión anterior que compartía la base de datos al esquema actual:

  | Estado heredado | Estado actual |
  |---|---|
  | `PENDIENTE`, `EN_VERIFICACION`, `APROBADO` | En Curso |
  | `RECHAZADO` | Pausado |
  | `FINALIZADO` | Finalizado (100 %) |

- Corrige tanto los proyectos como la bitácora.
- Es idempotente: si no hay valores heredados, no cambia nada.

## P5.5 Archivos

- **Nuevos:**
  - `asistente/` (`apps.py`, `contexto.py`, `llm.py`, `views.py`, `urls.py`, `tests.py`)
  - `templates/_asistente_cliente.html`, `templates/_ayuda_publica.html`
  - `proyectos/migrations/0009_normalizar_estados_heredados.py`
  - `.dockerignore`
- **Modificados:**
  - `sinergi/settings.py` (variables `LLM_*` y app `asistente`)
  - `sinergi/urls.py` (`api/chat/`)
  - `templates/base_paginas.html`, `templates/usuario_cliente.html`
  - `.env.example`, `requirements.txt`

---
---

# Parte 6 — Paneles responsivos, portafolio web y contraseñas con Argon2id

**Fecha:** 25-10-2026 · **Commit:** `aba853a` ("Se modifico pagina responsiva, hash(contraseñas) con Argon2id", MxrcoGxzalez). La migración 0010 se generó el 22-10-2026.
**Verificación (25-10-2026, contenedor con PostgreSQL):**
- 56/56 tests aprobados (este commit no agregó tests nuevos).
- Las migraciones 0009 y 0010 están aplicadas.
- El portafolio y el cambio de hash se probaron con un script que crea datos temporales y los deshace al terminar, sin dejar nada en la base: resultados en P6.2 y P6.3.

## P6.1 Paneles de control y páginas responsivas (cambio estético)

**Paneles de cliente, empleado y admin** (`usuario_cliente.html`, `usuario_empresa.html`, `usuario_admin.html`):
- **Menú lateral deslizable en celular y tablet (< 1024 px):**
  - Se abre con el nuevo botón **"Menú"** del header (`_header_portal.html` con `menu=True`) y se cierra con el fondo oscuro, con Esc o al elegir una sección.
  - En escritorio sigue anclado como en P4.13, pero ahora desde 1024 px (antes 768 px).
  - Accesibilidad: `aria-expanded`, `aria-controls` y respeto de "reducir movimiento".
- **Tablas como tarjetas en celular (< 768 px):** las tablas con la clase `tabla-responsive` muestran cada fila como una tarjeta, con el nombre de la columna sobre cada dato. Aplica a usuarios, solicitudes, supervisión de proyectos, empresas y archivados.
- **Ajustes de tamaño en pantallas chicas:**
  - Títulos `text-xl` en celular y `text-2xl` desde `sm`; márgenes internos menores.
  - Los correos y nombres largos se cortan en vez de desbordar.
  - Los botones de acción pasan a una segunda línea cuando no caben.
- **Header del portal en celular:** logo más chico, nombre del panel oculto bajo `md` y "Cerrar Sesión" abreviado a "Salir".
- **Lógica compartida:** el nuevo parcial `templates/_portal_responsivo.html` maneja el menú deslizable y las etiquetas de las tablas en los 3 paneles. Los estilos están en `static/css/style_usuarios.css`.

**Otras páginas internas:** `proyecto_control.html`, `peticion_detalle.html` (chat de 55 % del alto en celular), `_peticiones.html`, `panel_form.html`, `solicitud_asignar.html`, `login.html` y `bloqueo.html` recibieron los mismos ajustes de tamaño y corte de texto.
- Los modales "Observar" y "Portafolio" tienen ahora un alto máximo de 90 % de la pantalla, con scroll propio.

**Sitio público:**
- **Header (`base_paginas.html`):**
  - Menos espacio entre enlaces entre 1024 y 1280 px.
  - "Iniciar proyecto" se oculta en ese rango y en celular pasa al menú móvil.
  - El menú móvil se ubica bajo el header aunque este se achique, se limita al alto visible con scroll y se cierra con Esc o al tocar fuera.
- **Inicio y Contacto:** las grillas de 3 columnas empiezan en `lg` / `md` en vez de `md` / `sm`.
- **Burbujas de ayuda y asistente:** usan el alto visible real del celular (`dvh`), y la de ayuda queda sobre el header cuando está abierta.

## P6.2 Portafolio web: proyectos finalizados en la página pública

- **Qué hace:** el empleado a cargo o el admin publica un proyecto **Finalizado** en la sección **Proyectos** del sitio público (`/proyectos/`), sobre el catálogo histórico escrito a mano.
- **Cómo se usa:**
  1. En Control de Obra de un proyecto Finalizado aparece el botón **"Mostrar en portafolio"**. En el panel del empleado y en la Supervisión del admin hay un enlace a `/control/#portafolio`, que abre el menú directo.
  2. Se abre el modal `_modal_portafolio.html`, que pide dos textos públicos obligatorios: **Cliente** (máx. 150) y **Alcance** (máx. 300). Además advierte que no se incluyan montos, direcciones, contactos ni detalles internos.
  3. **Publicar** guarda la fecha de publicación. Una vez publicado, el botón cambia a "✓ En el portafolio web" y aparecen las opciones **Guardar cambios** y **Quitar de la web**.
- **En el sitio público:**
  - El proyecto aparece primero, con la etiqueta **"Finalizado recientemente"** y los puntos de color de su especialidad.
  - Los contadores de `/proyectos/` (Todos / Ingeniería / TDD) ahora se calculan solos.
  - El enlace "Ver catálogo completo de proyectos (N)" del Inicio suma los 29 históricos más los publicados.
- **Reglas y seguridad:**
  - Solo se publican esos dos textos y la especialidad. Nunca se publican documentos, contactos, ubicación ni avance.
  - Solo aparecen proyectos **Finalizados, no archivados** y con `en_portafolio` activo (`Proyecto.portafolio_publico()`).
  - Solo el **empleado a cargo y el admin** pueden publicar (`_proyectos_editables`), por `POST` y con CSRF.
  - Los textos se escapan antes de mostrarse (`json_script` y escape en JavaScript), así que no hay XSS.
  - Cada publicación o retiro queda en el **Registro de Actividad**.
- **Django Admin:** nuevo filtro "Mostrar en el portafolio web" en la lista de proyectos.
- **Base de datos:** migración `proyectos/0010_portafolio_web` con 4 campos nuevos en `Proyecto`: `en_portafolio`, `portafolio_cliente`, `portafolio_descripcion` y `portafolio_publicado_en`. **Sin tablas nuevas.**
- **Prueba manual (25-10-2026, revertida):**

  | Caso | Resultado |
  |---|---|
  | Publicar un proyecto En Curso | rechazado |
  | Publicar uno Finalizado | publicado, con fecha |
  | Texto con `<script>` en `/proyectos/` | sale escapado, no se ejecuta |
  | Contador del Inicio | sube de 29 a 30 |
  | Un cliente intenta publicar o quitar | 403 |
  | Quitar | deja de mostrarse |

## P6.3 Contraseñas con Argon2id

- **`sinergi/settings.py` → `PASSWORD_HASHERS`:** **Argon2id** (recomendado por OWASP) queda primero y se usa para todas las contraseñas nuevas.
  - PBKDF2 y PBKDF2-SHA1 se mantienen solo para **verificar** hashes antiguos.
  - Django convierte un hash antiguo a Argon2id automáticamente la próxima vez que ese usuario inicia sesión.
  - El hash se calcula en Python, así que funciona igual en PostgreSQL y SQLite.
- **Dependencia nueva:** `argon2-cffi==25.1.0` en `requirements.txt`. Requiere reconstruir la imagen con `docker compose up --build`.
- **Django Admin (`usuarios/admin.py`):** en la ficha de un usuario, el campo contraseña muestra solo el **algoritmo** y la **variante** (`argon2id`) en vez de memoria, iteraciones, salt y hash (`ResumenHashWidget`). El hash guardado no cambia.
- **Prueba manual (25-10-2026, revertida):**
  - Un usuario nuevo queda con `argon2$argon2id$…`.
  - Un usuario con hash `pbkdf2_sha256` inició sesión y su hash pasó a `argon2id`.

## P6.4 Repositorio y entorno

- **`.gitignore`:** agrega `.venv/`, `*.sqlite3` (antes solo `db.sqlite3`) y `celerybeat-schedule`. El archivo `celerybeat-schedule` se quitó del repositorio, porque Celery lo regenera solo.
- **`.env.example`:** trae instrucciones y una `SECRET_KEY` de desarrollo (`dev-cambiar-en-produccion`), para que funcione apenas se copie como `.env`. En producción hay que generar una clave nueva.
- **`.vscode/settings.json`:** se subió con `python.terminal.useEnvFile`. En el clon actual aparece borrado y sin commit.

## P6.5 Pendientes y observaciones

- **Sin tests automáticos para el portafolio ni para Argon2id.** Se verificaron solo a mano (P6.2 y P6.3). Conviene agregar tests a `proyectos/tests.py` y `usuarios/tests.py`.
- `PROYECTOS_HISTORICOS = 29` (`web/views.py`) está escrito a mano. Si se agrega o quita un proyecto de la lista fija de `pagina_proyectos.html`, hay que actualizar ese número.
- El asistente IA (Parte 5) no responde mientras `LLM_API_KEY` esté vacío en `.env`: devuelve 503.
- **Para comprobar visualmente:** el menú deslizable y las tablas como tarjetas, en un celular real o en el modo responsivo del navegador.

## P6.6 Archivos

- **Nuevos:**
  - `templates/_portal_responsivo.html`, `templates/_modal_portafolio.html`
  - `proyectos/migrations/0010_portafolio_web.py`
- **Modificados:**

  | Grupo | Archivos |
  |---|---|
  | App `proyectos` | `models.py`, `forms.py` (`PortafolioForm`), `views.py` (`portafolio_proyecto`), `urls.py`, `admin.py` |
  | Otras apps | `web/views.py` (`inicio`, `proyectos`), `usuarios/admin.py`, `sinergi/settings.py` |
  | Paneles | `usuario_admin.html`, `usuario_cliente.html`, `usuario_empresa.html`, `_header_portal.html` |
  | Otras plantillas | `proyecto_control.html`, `peticion_detalle.html`, `_peticiones.html`, `_archivados.html`, `_modal_observar.html`, `panel_form.html`, `solicitud_asignar.html`, `login.html`, `bloqueo.html` |
  | Sitio público | `base_paginas.html`, `pagina_inicio.html`, `pagina_proyectos.html`, `pagina_contacto.html`, `_ayuda_publica.html`, `_asistente_cliente.html` |
  | Estilos | `static/css/style_usuarios.css` |
  | Entorno | `requirements.txt`, `.env.example`, `.gitignore` |

---
---

# Parte 7 — Base de datos: clientes y personal separados, tipo de documento y respaldos automáticos

**Fecha:** 25-10-2026
**Verificación (contenedor con PostgreSQL):**
- **64/64 tests** aprobados: 56 anteriores y 8 nuevos.
- La migración de datos se probó en una **base aparte, sembrada con datos en el formato anterior**. Esa base se borró al terminar.
- El respaldo y la restauración se probaron de punta a punta.
- La base de desarrollo quedó migrada.

## P7.1 Revisión de la base de datos

| Punto | Estado |
|---|---|
| Modelos y migraciones coinciden (`makemigrations --check`) | ✅ Sin diferencias |
| Reglas de borrado | ✅ `PROTECT` donde perder datos sería grave (obras de un cliente, empresa con clientes); `SET_NULL` en autores, para no perder historial; `CASCADE` solo en lo que pertenece a la obra (fases, documentos, peticiones), y eso solo ocurre al eliminarla definitivamente |
| Unicidad | ✅ Usuario único; RUT único; razón social única sin importar mayúsculas (restricción en la BD) |
| Índices en lo que se consulta seguido | ✅ Fecha de mensajes, última actividad de peticiones y fecha del registro de actividad |
| **Rol de los usuarios** | ❌ **Problema encontrado:** clientes, empleados y admins estaban en **una sola tabla**, diferenciados por un campo `role`. La regla "el cliente de un proyecto debe ser CLIENTE" solo existía en los formularios; **la BD aceptaba a un empleado como cliente de una obra** (comprobado). → **Corregido en P7.2.** |
| "Tabla de informes" | ⚠️ No existía. Los informes se subían como `Documento`, sin forma de distinguirlos de un plano. → **Corregido en P7.5.** |
| Respaldos | ❌ No había. → **Creados en P7.6.** |

## P7.2 Clientes y personal en tablas separadas

**Antes:** una sola tabla, `usuarios_customuser`, para todos (clientes, empleados y admins).

**Ahora** hay dos tablas:

| Tabla | Modelo | Quiénes | Campos propios |
|---|---|---|---|
| `usuarios_customuser` | `CustomUser` ("Personal Sinergi") | Empleados, admins de la página y superusuario Django | `role` (solo ADMIN o EMPLEADO), `is_staff`, `is_superuser`, permisos |
| `usuarios_cliente` (**nueva**) | `Cliente` | Usuarios de la página web de las empresas mandantes | `empresa`; **sin** `is_staff`, `is_superuser` ni permisos |

- **Regla "rol = tabla", garantizada por la base de datos:**
  - La tabla del personal tiene una restricción `CHECK (role IN ('ADMIN','EMPLEADO'))`.
  - `Proyecto.cliente`, `Peticion.cliente` y `SolicitudProyecto.cliente` apuntan a **`usuarios_cliente`**. La BD rechaza a un empleado como cliente de una obra.
  - Responsable, creador, revisor, quien archiva, autor de la bitácora y de los mensajes del equipo, y quien sube documentos apuntan solo al **personal**.
- **Por seguridad:** un cliente no tiene columnas de staff ni de permisos, así que no puede volverse administrador por error. Tampoco puede entrar a Django Admin (`is_superuser` siempre es falso).
- **Datos que se repiten a propósito:** nombre, correo, usuario, contraseña y fechas existen en ambas tablas, tal como se pidió (separadas aunque se repitan los campos).
- **Autoría mixta sin columnas extra:**
  - Un mensaje con `de_cliente = True` tiene como autor al cliente de la petición.
  - `creada_por` y `cerrada_por` de una petición quedan vacíos cuando actúa el cliente.
  - El **Registro de Actividad** tiene ahora dos columnas, `usuario` (personal) y `cliente`, y conserva el nombre en texto.
- **Panel del admin → "Gestión de Usuarios":**
  - Dos tablas: **Personal Sinergi** y **Clientes**, cada una con su botón ("+ Nuevo Personal" / "+ Nuevo Cliente").
  - Las direcciones indican la tabla: `usuarios/gestion/cliente/<id>/…` y `usuarios/gestion/personal/<id>/…`.
- **Django Admin:** sección propia **"Clientes"**, además de "Personal Sinergi". En ambas, la contraseña muestra solo `argon2 / argon2id`.

## P7.3 Un solo login y contraseñas con hash

- **Login único:** el mismo formulario ("Portal Clientes") sirve para ambas tablas.
  - `AUTHENTICATION_BACKENDS` busca primero en el personal y después en los clientes (`usuarios/backends.py`).
  - La sesión recuerda qué tabla autenticó, así un cliente y un empleado con el mismo número de id nunca se confunden. Hay un test que lo comprueba (`test_mismo_id_en_ambas_tablas_no_da_acceso`).
- **Nombre de usuario único entre ambas tablas:** al crear o editar una cuenta se rechaza un nombre que ya exista en la otra tabla, sin importar mayúsculas.
- **Hash Argon2id en ambas tablas:**
  - Al guardar una contraseña, se guarda `argon2$argon2id$parámetros$sal$hash`, nunca la contraseña.
  - **Al iniciar sesión**, Django vuelve a calcular el hash con la sal y los parámetros guardados y **lo compara** con el almacenado.
  - Un hash antiguo (PBKDF2) se convierte solo a Argon2id en el siguiente inicio de sesión.
  - Si el usuario no existe, se calcula un hash igual, para que el tiempo de respuesta no revele qué cuentas existen.
- **Verificado con tests:** el login funciona en ambas tablas, una clave errónea es rechazada, una cuenta con hash PBKDF2 pasa a Argon2id al entrar (cliente y personal), y la BD rechaza el rol CLIENTE en la tabla del personal.

## P7.4 Migración de los datos existentes (sin pérdida)

Seis migraciones en orden, para que funcione también en las bases de los demás integrantes y en producción:

| Paso | Migración | Qué hace |
|---|---|---|
| 1 | `usuarios/0006_cliente` | Crea la tabla `usuarios_cliente` |
| 2 | `proyectos/0011_documento_tipo_registro_cliente` | Agrega `Documento.tipo` y `RegistroActividad.cliente` |
| 3 | `usuarios/0007_copiar_clientes` | Copia cada usuario CLIENTE a la tabla nueva **con el mismo id y el mismo hash de contraseña** (el cliente sigue entrando con su clave). Enlaza su actividad y ajusta el contador de ids |
| 4 | `proyectos/0012_clientes_tabla_propia` | Proyectos, peticiones y solicitudes pasan a apuntar a `usuarios_cliente` (mismos ids: nada cambia de dueño) |
| 5 | `usuarios/0008_quitar_clientes_del_personal` | Quita a los clientes de la tabla del personal |
| 6 | `usuarios/0009_personal_solo_admin_empleado` | Quita `empresa` del personal y crea la restricción del rol |

**Prueba con datos (base aparte, borrada después):**
- **Datos sembrados:** 1 admin, 1 empleado y 2 clientes (uno con hash PBKDF2 antiguo), un proyecto, una petición con mensajes de ambos lados, una solicitud, registro de actividad y un documento.
- **Resultados:**
  - Todo quedó enlazado a las mismas personas.
  - Los dos clientes entraron con su clave de siempre, y el PBKDF2 pasó a Argon2id.
  - El contador de ids siguió correctamente.
  - La BD rechazó un cliente inexistente y el rol CLIENTE en el personal.

## P7.5 Informes: tipo de documento y conexión con el cliente

> **Revertido en P8.1:** el tipo de documento se quitó a pedido del usuario. Los documentos quedan sueltos por proyecto. La conexión con el cliente descrita abajo sigue vigente.

- **`Documento.tipo`** (nuevo): **Informe de avance**, **Plano**, **Protocolo SEC / certificación** u **Otro** (por defecto).
  - El empleado lo elige al subir el archivo, con un selector junto al nombre.
  - Los paneles de cliente, empleado y admin muestran el tipo como etiqueta (los informes en azul).
- **Conexión con el cliente:** `Documento → Proyecto → Cliente` (y `Proyecto → Empresa`).
  - El documento no repite el cliente: lo toma de su obra, así nunca puede quedar asignado a otro cliente.
  - **Acceso:**
    - El cliente descarga solo los documentos de sus obras activas.
    - El empleado, los de sus obras.
    - El admin, todos.
    - Cualquier otro recibe 404 (`descargar_documento`).
- La **bitácora de avance** (`ActualizacionProyecto`) es el otro "informe" del sistema. También está ligada a la obra y, a través de ella, al cliente.

## P7.6 Respaldos automáticos

**Nuevo servicio `respaldos`** en `docker-compose.yml`, con el script `scripts/respaldo.sh`. Usa la imagen `postgres:16`, la misma versión que la BD.

| Respaldo | Cuándo | Se sobrescribe | Antigüedad |
|---|---|---|---|
| `respaldos/diario/` | Todos los días a las **03:00** (hora de Chile) | Cada día | Hasta 1 día |
| `respaldos/semanal/` | Cada **domingo** a las 03:00 | Cada semana | Hasta 1 semana |
| `respaldos/semanal_anterior/` | Cada domingo, antes de sobrescribir el semanal, este pasa aquí | Cada semana | Entre 1 y 2 semanas |

- **Contenido de cada respaldo:**
  - `base_datos.dump`: la BD completa, con `pg_dump` en formato comprimido.
  - `documentos.tar.gz`: los archivos subidos (`media/`).
  - `fecha.txt`: fecha y hora del respaldo.
- **Seguro ante fallos:** el respaldo nuevo se arma aparte y solo reemplaza al anterior si salió completo. Si falla (por ejemplo, la BD está caída), se conserva el último bueno y queda un `ERROR` en el log. Probado.
- **Horario configurable** en `.env`: `HORA_RESPALDO=03:00` y `DIA_RESPALDO_SEMANAL=7` (1 = lunes … 7 = domingo).
- **Comandos:**
  - Ver el log: `docker compose logs respaldos`
  - Respaldar ahora: `docker compose exec respaldos sh /scripts/respaldo.sh ahora`
- **Restaurar** (probado restaurando en una base vacía: quedaron las 20 tablas de ese momento):
  ```
  docker compose exec -T db pg_restore -U sinergi -d sinergi --clean --if-exists < respaldos/diario/base_datos.dump
  tar -xzf respaldos/diario/documentos.tar.gz -C media
  ```
- **Seguridad:** la carpeta `respaldos/` está en `.gitignore` y `.dockerignore`. Contiene hashes de contraseñas y documentos de clientes, así que nunca se sube a GitHub.
- **`.gitattributes`:** los `.sh` se guardan siempre con saltos de línea LF. Así el script funciona en Docker aunque se clone en Windows.

## P7.7 Base de datos actual

**12 modelos propios / 21 tablas** (antes 11 / 20). Tabla nueva: `usuarios_cliente`. Columna nueva: `proyectos_registroactividad.cliente_id` (`proyectos_documento.tipo` se quitó en P8.1). Se quitó la columna `usuarios_customuser.empresa_id`.

| App | Tablas |
|---|---|
| `usuarios` | `customuser` (personal), `customuser_groups`, `customuser_user_permissions`, **`cliente`**, `empresa` |
| `proyectos` | `solicitudproyecto`, `proyecto`, `actualizacionproyecto`, `fase`, `subfase`, `documento`, `peticion`, `mensajepeticion`, `registroactividad` |
| Django | `migrations`, `content_type`, `auth_permission`, `auth_group`, `auth_group_permissions`, `admin_log`, `session` |

## P7.8 Pruebas nuevas (8)

- `SeparacionClientesPersonalTests`:
  - un solo login para ambas tablas;
  - hash Argon2id y conversión de hashes antiguos;
  - nombre de usuario único entre tablas;
  - la BD no admite clientes en la tabla del personal;
  - el mismo id en ambas tablas no da acceso.
- `PortafolioTests`: publicar y quitar; solo el personal y solo proyectos no archivados. Cubre el pendiente de P6.5.
- `TipoDocumentoTests`: el tipo se guarda al subir y, si falta, queda "Otro".
- **Base de tests `sinergi/pruebas.py`:** al simular el inicio de sesión de un cliente en las pruebas, se usa el backend de su tabla.

## P7.9 Pendientes

- **Respaldos en el mismo equipo:** protegen contra errores y datos borrados, pero no contra la pérdida del disco o del servidor. Conviene copiar periódicamente la carpeta `respaldos/` a otro lugar (disco externo o nube).
- Actualizar `Diccionario_Datos_Sinergi.docx` con la tabla `usuarios_cliente` y las columnas nuevas.
- La base de desarrollo de este clon está vacía: crear el superusuario con `docker compose exec web python manage.py createsuperuser`.

## P7.10 Archivos

- **Nuevos:**
  - `usuarios/backends.py`
  - `usuarios/migrations/0006` a `0009`, `proyectos/migrations/0011` y `0012`
  - `sinergi/pruebas.py`
  - `templates/_tabla_cuentas.html`
  - `scripts/respaldo.sh`, `.gitattributes`
- **Modificados:**

  | Grupo | Archivos |
  |---|---|
  | Modelos | `usuarios/models.py` (`Cliente`, `nombre_usuario_ocupado`, restricción del rol), `proyectos/models.py` (FK a `Cliente`, `Documento.tipo`, `RegistroActividad.cliente`) |
  | Formularios y vistas | `usuarios/forms.py` (formularios por tabla), `usuarios/views.py`, `usuarios/urls.py`, `usuarios/admin.py`, `proyectos/forms.py`, `proyectos/views.py` |
  | Configuración | `sinergi/settings.py` (`AUTHENTICATION_BACKENDS`), `docker-compose.yml` (servicio `respaldos`), `.env.example`, `.gitignore`, `.dockerignore` |
  | Plantillas | `usuario_admin.html`, `usuario_empresa.html`, `usuario_cliente.html` |
  | Tests | `usuarios/tests.py`, `proyectos/tests.py`, `sinergi/tests.py`, `asistente/tests.py` |

---
---

# Parte 8 — Sin tipo de documento, usuarios por tipo y antivirus ClamAV

**Fecha:** 25-10-2026
**Verificación (contenedor con PostgreSQL y ClamAV real):**
- 64/64 tests aprobados.
- Prueba de punta a punta: una subida real pasa por ClamAV y se guarda. La prueba usó datos temporales que se deshicieron y no dejó archivos en `media/`.

## P8.1 Se quitó el tipo de documento

- Elegir un tipo en cada subida era un paso de más. **Los documentos vuelven a ser sueltos por proyecto**, con nombre y archivo.
- Se quitaron el campo `Documento.tipo`, el selector del panel del empleado, las etiquetas en los tres paneles y su test.
- **Migraciones:** como la columna nunca llegó a git ni a otras bases, se sacó de la migración `0011`, que ahora se llama `proyectos/0011_registro_actividad_cliente`. En la base de desarrollo se borró la columna a mano. El historial queda limpio, sin una columna que aparece y desaparece.

## P8.2 Gestión de usuarios separada por tipo

- La pestaña **Gestión de Usuarios** del panel admin muestra tres listas: **Administradores**, **Empleados** y **Clientes (usuarios de la página web)**. Cada una muestra cuántas cuentas tiene.
- Cada lista tiene su botón: "+ Nuevo Administrador", "+ Nuevo Empleado" y "+ Nuevo Cliente". Los dos primeros abren el formulario del personal con el rol ya elegido (`?rol=ADMIN` / `?rol=EMPLEADO`).

## P8.3 Antivirus ClamAV en los documentos subidos

- **Nuevo servicio `clamav`** en `docker-compose.yml` (imagen oficial `clamav/clamav:1.4`).
  - Las firmas de virus se guardan en el volumen `clamav_firmas` y se actualizan solas.
  - Al arrancar tarda **unos 45 segundos** en quedar listo.
  - Usa **cerca de 1 GB de RAM**.
- **Cómo funciona** (`proyectos/antivirus.py`):
  - Antes de guardar, el archivo se envía al demonio de ClamAV por la red (protocolo `INSTREAM`), sin librerías nuevas.
  - **Limpio:** se guarda.
  - **Con amenaza:** se rechaza con el mensaje "El archivo fue bloqueado por el antivirus" y queda un aviso en el log de seguridad.
  - **ClamAV no responde** (por ejemplo, recién arrancando): **se rechaza** con "Intenta nuevamente en unos minutos". Un documento sin analizar nunca llega al cliente.
- **Dónde se aplica:** como validador del campo `Documento.archivo`, cubre la subida del panel y también Django Admin. Va después de los controles existentes (tamaño máximo 10 MB, formato permitido y contenido real según la extensión). Al editar, los archivos ya guardados no se vuelven a analizar.
- **Configuración:** `CLAMAV_HOST=clamav` en `.env` (es también el valor por defecto). Si se deja vacío, el antivirus se desactiva; solo los tests lo usan así.
- **Pruebas:**
  - Con ClamAV real: el archivo de prueba estándar **EICAR** se detecta (`Eicar-Test-Signature`) y queda bloqueado. Sin servicio, la subida se rechaza.
  - Test `AntivirusTests`: archivo limpio, infectado y antivirus caído, pasando por la vista real.
- **Tiempos medidos:**

  | Archivo | Análisis |
  |---|---|
  | 0,1 MB | 0,03 s |
  | 2 MB | 0,15 s |
  | 10 MB (el máximo) | 0,74 s |

## P8.4 Animación de carga al subir

- El análisis es rápido, pero se suma al tiempo de subida del archivo, que por internet puede tardar varios segundos en archivos grandes. Por eso se agregó la animación.
- Al presionar **"Subir entregable"**:
  - el botón se bloquea, para evitar subir dos veces;
  - el engranaje de Sinergi (`loader.png`) gira y el texto cambia a "Analizando…";
  - debajo aparece "Subiendo y analizando el archivo con el antivirus… no cierres esta página.".
- Si el sistema tiene activado "reducir movimiento", el engranaje no gira. Al volver con "atrás", la página se recarga para no dejar el botón bloqueado.
- El código está en `templates/_portal_responsivo.html` y aplica a cualquier formulario con `data-subida`.

## P8.5 Archivos

- **Nuevos:** `proyectos/antivirus.py`, `proyectos/migrations/0013_documento_antivirus.py`.
- **Modificados:**
  - Modelos y vistas: `proyectos/models.py`, `proyectos/forms.py`, `usuarios/views.py`
  - Migraciones: `proyectos/migrations/0011_registro_actividad_cliente.py` (renombrada), `usuarios/migrations/0007_copiar_clientes.py`, `proyectos/migrations/0012_clientes_tabla_propia.py` (dependencia)
  - Configuración: `sinergi/settings.py`, `sinergi/pruebas.py`, `docker-compose.yml`, `.env.example`
  - Plantillas: `templates/usuario_admin.html`, `templates/usuario_empresa.html`, `templates/usuario_cliente.html`, `templates/_tabla_cuentas.html`, `templates/_portal_responsivo.html`
  - Tests: `proyectos/tests.py`

---
---

# Parte 9 — Catálogo con "Mostrar más", noticias reales, HTTPS y auditoría OWASP Top 10

**Fecha:** 25-10-2026
**Verificación (contenedor con PostgreSQL):**
- **69/69 tests** aprobados, 5 de ellos nuevos.
- HTTPS probado de punta a punta en modo producción local (Caddy + gunicorn + DEBUG apagado). Al terminar, el entorno volvió a desarrollo.
- "Mostrar más" probado en un navegador simulado (jsdom).

## P9.1 Catálogo de proyectos: "Mostrar más"

- `/proyectos/` ya no despliega los 29+ proyectos en cascada. Muestra **8** y el botón **"Mostrar más proyectos (N restantes)"** agrega 8 más cada vez.
- Arriba de la lista se lee "Mostrando X de Y proyectos". El botón desaparece cuando no quedan más.
- Al cambiar de filtro (Todos / Ingeniería / TDD) o al buscar, se vuelve a empezar desde 8.
- Accesibilidad: al mostrar más, el foco pasa al primer proyecto nuevo, y el contador se anuncia a los lectores de pantalla.
- **Probado** (jsdom con la página real):

  | Acción | Resultado |
  |---|---|
  | Al cargar | 8 de 29 |
  | 1 clic | 16 |
  | 3 clics | 29, botón oculto |
  | Filtro TDD | 8 de 8, sin botón |
  | Búsqueda sin resultados | mensaje "No se encontraron proyectos" |

- **Archivo:** `templates/pagina_proyectos.html`.

## P9.2 Noticias y normativa reales en la portada

- **Antes:** 3 artículos fijos escritos a mano, con enlaces que no llevaban a ningún lado (`#noticias`).
- **Ahora:** noticias reales desde **dos fuentes oficiales** (`web/noticias.py`):
  - **Ley Chile (Biblioteca del Congreso Nacional):** las últimas leyes publicadas, **filtradas por temas que afectan a los proyectos**: electricidad, energía, combustibles, gas, construcción, urbanización, edificación, vivienda, copropiedad, incendio, sanitaria, agua, climatización, infraestructura y permisos. Ejemplo del 25-10: de 60 leyes quedaron las de reconstrucción nacional, copropiedad inmobiliaria, protección tarifaria eléctrica y permisos de urbanización, entre otras.
  - **SEC (Superintendencia de Electricidad y Combustibles):** sus noticias por RSS (fiscalizaciones, cargos, instrucciones a las eléctricas).
- **Cómo se actualiza:**
  - La tarea `web.tasks.actualizar_noticias` (Celery) corre **cada 6 horas** y guarda las 9 más recientes en caché (Redis) por 48 horas.
  - **La portada solo lee la caché**, así que el visitante nunca espera a los sitios externos.
  - Si una fuente falla, se conserva la otra. Si fallan ambas, se sigue mostrando lo último por 2 días.
  - Con la caché vacía (primer arranque), la portada muestra un aviso con enlaces a Ley Chile y la SEC, y pide la actualización en segundo plano.
- **En la portada:** se ven 3 noticias y el botón **"Ver más noticias"** muestra las otras 6. Cada tarjeta tiene la fuente (Ley N° / SEC), la fecha, el título y un enlace a la norma o noticia original, que se abre en otra pestaña.
- **Seguridad:**
  - Las direcciones de las fuentes están fijas en el código: no hay SSRF.
  - Solo se aceptan enlaces `https://` y la descarga tiene un tamaño máximo.
  - Los textos se escapan en la plantilla, y los enlaces externos usan `rel="noopener noreferrer"`.
- **Tests** (`web/tests.py`, sin internet):
  - filtra por tema y ordena por fecha;
  - una fuente caída no borra la otra;
  - la portada muestra el aviso cuando no hay noticias y luego las muestra.

## P9.3 HTTPS

Django no cifra por sí mismo: necesita un proxy delante. Se agregó **Caddy**, que obtiene y renueva solo el certificado de **Let's Encrypt**.

- **`Caddyfile`:**
  - recibe en los puertos 80 y 443 y redirige http → https;
  - sirve los archivos estáticos;
  - pasa el resto a Django, avisándole la IP real y que la conexión es HTTPS.
  - Los documentos de obra (`/media/`) siguen pasando por Django, que exige sesión y permiso.
- **`docker-compose.prod.yml`** (producción, se usa sobre el `docker-compose.yml` normal):
  - `web` con **gunicorn** (no el servidor de desarrollo), que aplica las migraciones y `collectstatic` al arrancar;
  - Django **no queda expuesto**: el puerto 8000 se cierra y solo se entra por Caddy;
  - el código va dentro de la imagen, y solo `media/` y los estáticos se montan como volumen;
  - los certificados se guardan en el volumen `caddy_datos`.
- **Comando:** `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`.
- **Requisitos en `.env`:**
  - `DEBUG=False`
  - `SECRET_KEY` nueva, de 50 o más caracteres aleatorios
  - `DOMINIO=sinergi.cl` (o el dominio que corresponda)
  - `ALLOWED_HOSTS=sinergi.cl`
  - `BEHIND_PROXY=true`
  - El dominio debe apuntar al servidor, con los puertos 80 y 443 abiertos.
- **El desarrollo no cambia:** sigue en http://localhost:8000.
- **Prueba local en modo producción** (`DOMINIO=localhost`, certificado local):

  | Comprobación | Resultado |
  |---|---|
  | http:// → https:// | redirección 308 |
  | Cabeceras | HSTS de 1 año, CSP, X-Frame-Options DENY, nosniff, Referrer-Policy |
  | Cookies | `Secure` y `HttpOnly` |
  | Estáticos | 200 |
  | `/media/` sin sesión | redirige al login |
  | Puerto 8000 | cerrado |
  | Login con CSRF por HTTPS | funciona (usuario temporal, borrado después) |

- **Error encontrado y corregido gracias a la prueba:** en Docker Compose, `!reset` vacía una lista e ignora lo que se escriba después, así que `web` arrancaba **sin el volumen `media/`**. En producción, los documentos subidos se habrían perdido al recrear el contenedor. Se usa `!override`.
- **IP real detrás del proxy** (`sinergi/seguridad.py`): con `BEHIND_PROXY=true` se toma la **última** IP de `X-Forwarded-For`, la que agrega Caddy. Las anteriores las puede inventar el visitante y se ignoran. Sin esto, todos los visitantes compartirían la IP del proxy, y el bloqueo de fuerza bruta (20 fallos por IP) bloquearía a todos a la vez.

## P9.4 Auditoría OWASP Top 10 (2021)

| # | Riesgo | Estado | Detalle |
|---|---|---|---|
| A01 | Control de acceso | ✅ | Todas las vistas privadas exigen sesión y rol, y se filtran por dueño (cliente, empleado a cargo o admin). Documentos descargables solo con permiso (404 si no). Clientes y personal en tablas separadas (Parte 7). Las únicas vistas públicas son las páginas del sitio, el login y el logout (este último solo por POST). |
| A02 | Fallas criptográficas | ✅ **corregido** | HTTPS con HSTS (P9.3), contraseñas con Argon2id y cookies `Secure`. **Nuevo:** Django **se niega a arrancar en producción** con la `SECRET_KEY` de ejemplo (`dev-…`) o con una de menos de 50 caracteres. |
| A03 | Inyección / XSS | ✅ | Solo ORM, sin SQL a mano. Autoescape de plantillas. Los `innerHTML` usan datos fijos o escapados (portafolio). Los `onclick` solo llevan números o códigos. El único filtro `safe` es el texto de ayuda de los formularios, que escribe el propio código. |
| A04 | Diseño inseguro | ✅ | Bloqueo por fuerza bruta (5 fallos por usuario, 20 por IP), formulario de contacto con trampas anti-bot y límites, límite de mensajes del chatbot y antivirus en las subidas. |
| A05 | Configuración insegura | ✅ | `check --deploy`: solo queda el aviso opcional de HSTS *preload*, que se deja apagado hasta tener el dominio definitivo, porque es difícil de revertir. `DEBUG` está apagado por defecto. Ruta de Django Admin configurable (`ADMIN_URL`). CSP y Permissions-Policy activos. **Nuevo:** las imágenes de Docker ya no incluyen `media/` (documentos de clientes) ni `graphify-out/`. |
| A06 | Componentes vulnerables | ✅ **corregido** | `pip-audit` encontró **3 CVE en djangorestframework 3.18.1** → se actualizó a **3.18.2**. Las demás dependencias, sin vulnerabilidades conocidas. |
| A07 | Autenticación | ✅ **corregido** | Contraseñas de 10 caracteres o más, no comunes, no solo números y no parecidas al usuario. La sesión expira en 8 horas o al cerrar el navegador. **Hallazgo:** la API del chatbot aceptaba **HTTP Basic** (comportamiento por defecto de DRF), y así se podían **probar contraseñas sin pasar por el bloqueo de fuerza bruta** del login. Ahora solo se acepta la sesión con CSRF (`REST_FRAMEWORK` en `settings.py`). Test: `test_api_no_acepta_http_basic`. |
| A08 | Integridad de software y datos | ⚠️ **pendiente** | Tailwind se carga desde **su CDN** (`cdn.tailwindcss.com`) en las 5 plantillas base: es código de terceros en todas las páginas, incluidos el login y los paneles, y no se puede verificar su integridad (SRI). Tailwind no lo recomienda para producción. **Recomendado:** compilar el CSS al construir la imagen y quitar el script; así la CSP deja de permitir ese dominio externo. |
| A09 | Registro y monitoreo | ✅ | El log `sinergi.seguridad` registra logins correctos y fallidos, bloqueos, descargas denegadas, archivos con virus y antivirus caído. Se ve con `docker compose logs web`. |
| A10 | SSRF | ✅ | El servidor solo se conecta a direcciones fijas en la configuración (Groq, ClamAV, Ley Chile, SEC). Ningún dato del usuario decide a dónde se conecta. |

## P9.5 Tests nuevos (5)

- `SeguridadApiYProxyTests`: la API rechaza HTTP Basic aunque la clave sea correcta, y la IP real se toma bien detrás del proxy sin aceptar IPs inventadas.
- `NoticiasTests` (3), descritos en P9.2.
- **Base de tests:** usa una caché en memoria propia. Antes, los tests compartían el Redis de desarrollo y borraban sus datos (por ejemplo, las noticias).

## P9.6 Pendientes

- **Tailwind compilado en vez del CDN** (A08).
- Para publicar: un servidor con el dominio apuntando a él, y el `.env` de producción descrito en P9.3.
- Opcional: HSTS *preload*, cuando el dominio sea definitivo.

## P9.7 Archivos

- **Nuevos:** `Caddyfile`, `docker-compose.prod.yml`, `web/noticias.py`, `web/tasks.py`.
- **Modificados:**

  | Grupo | Archivos |
  |---|---|
  | Configuración | `sinergi/settings.py` (`REST_FRAMEWORK`, control de `SECRET_KEY`, `BEHIND_PROXY`, `STATIC_ROOT`, tarea de noticias), `requirements.txt` (DRF 3.18.2), `.env.example` (`DOMINIO`), `.gitignore` y `.dockerignore` (`staticfiles/`, `media/`, `graphify-out/`) |
  | Seguridad y vistas | `sinergi/seguridad.py` (IP detrás del proxy), `web/views.py` |
  | Plantillas | `templates/pagina_proyectos.html`, `templates/pagina_inicio.html` |
  | Tests | `web/tests.py`, `sinergi/tests.py`, `sinergi/pruebas.py` |


---
---

# Parte 10 — Rediseño estético de prueba: colores, textos y portada de sinergi.cl

**Fecha:** 25-10-2026
**Tipo:** cambio **solo estético y de textos**, como prueba. No se tocaron vistas, modelos, URLs ni paneles internos.
**Respaldo para volver atrás:** los archivos anteriores quedaron en `FASE 2/Evidencias Proyecto/respaldo_diseno_anterior/` (ver P10.6).
**Verificación:**
- **69/69 tests** aprobados en Docker.
- Capturas reales con Microsoft Edge (Playwright) en 1440, 1024 y 390 px de ancho: sin errores de consola y sin scroll horizontal en las 5 páginas públicas.

## P10.1 Colores de marca (por ley, los de sinergi.cl)

Los colores se midieron en el logo (`sinergi-logo.png`) y en el CSS del sitio original:

| Color | Valor | Dónde lo usa sinergi.cl | Uso en el rediseño |
|---|---|---|---|
| Rojo Sinergi | `#FF0000` | Engranaje del logo, menú activo, enlaces, botones y footer | Engranajes, líneas, subrayados, menú activo (`brick-vivo`) |
| Rojo Sinergi accesible | `#E60000` | — (mismo rojo, apenas más profundo) | Botones y textos rojos: blanco sobre `#FF0000` tiene contraste 4,0:1 y no cumple WCAG AA; con `#E60000` llega a 4,8:1 (`brick`) |
| Rojo oscuro | `#AA0000` | Botones al pasar el mouse | Hover de botones (`brick-dark`) |
| Gris Sinergi | `#4D4D4D` | Texto "SINERGI" del logo y menú | Textos y plano SVG (`gris`) |
| Fondos | `#FFFFFF` / `#F9F9F9` | Fondo y secciones alternas | Fondo y tarjetas (`paper`) |
| Carbón | `#161616` a `#333333` | — (agregado, derivado del gris) | Secciones oscuras, en lugar del azul marino anterior (`ink`) |

- **Tipografía:** sinergi.cl usa **Futura**. Como es una fuente con licencia, se usa **Jost**, su equivalente libre de Google Fonts. IBM Plex Mono se mantiene para rótulos técnicos.
- Los colores se cambiaron **en los tokens de Tailwind** (`ink`, `paper`, `brick` en `base_paginas.html`), así que las 5 páginas públicas, el chat de ayuda y el modal de portafolio se recolorean solos.
- Los colores de cada red del plano (eléctrica, incendio, clima, sanitaria y seguridad) se mantienen porque **son información**, no decoración. Solo "incendio" pasó al rojo Sinergi.

## P10.2 Encabezado y footer (todas las páginas públicas)

- **Header blanco** como el original, con un **filete rojo** arriba y subrayado rojo animado en el menú activo (el mismo gesto del menú de sinergi.cl). El logo va sin placa.
- **Menú con los nombres originales:** Inicio · Quiénes Somos · Nuestros Servicios · Nuestros Clientes · Noticias · Contacto. "Especialidades" pasó al footer y al botón del hero.
- Botón **"Contáctanos"** en vez de "Iniciar proyecto".
- **Footer** carbón con franja roja (el footer original es rojo) y los títulos originales **"Mapa del Sitio"** y **"Datos de Contacto"**.
- Menú móvil blanco.

## P10.3 Portada nueva

| Sección | Antes | Ahora |
|---|---|---|
| Hero | Foto con titular salmón | Titular "Ingeniería de especialidades técnicas, **desde 2006**" con subrayado rojo que se dibuja, y **dos engranajes del logo que giran en sentidos opuestos** (la idea de sinergia). Las **tres frases del slider original** (Somos Sinergi / Nuestro Objetivo / Nuestros Clientes) rotan cada 7 s, con barras de progreso clicables, y se pausan con el mouse. Las cifras suben desde 0. |
| Quiénes Somos (nueva) | — | Texto original "Sinergi Engineering & Consultancy", tarjeta roja **"Nuestro Objetivo"**, y **Visión** y **Misión** textuales de sinergi.cl, con el enlace característico **"+ Leer más"**. |
| Plano SVG | — | **Se mantiene igual** (dibujo, animación y leyenda interactiva). Solo cambian los colores de línea a gris Sinergi y el título: "Coordinación de las ingenierías multidisciplinarias". |
| Carrusel | Un color por especialidad | **Mismo mecanismo** (cortinilla, zoom, barras de progreso, pausa). El acento pasa a rojo Sinergi en todas las diapositivas y el botón es rojo con texto blanco. |
| Clientes y proyectos | Descripciones propias | Las **descripciones textuales** de la página "Nuestros Clientes" original. |
| Noticias | — | Sin cambios de funcionamiento; tarjetas con el borde rojo animado. |
| Cierre | Tarjeta azul marino | **Franja roja "¡Contáctanos!"** con la frase original: "Rellena el siguiente formulario para ponernos en contacto. Nuestro equipo responderá su solicitud a la brevedad." |

- **"Más de 14 años":** la frase original está desactualizada (era de 2020). Se usa "desde 2006" y "En 2006 nace en Chile", que también son frases del sitio y no envejecen.

## P10.4 Animaciones y accesibilidad

- **Animaciones nuevas** (`static/css/style.css`):
  - engranajes que giran (`.engranaje`);
  - subrayado que se dibuja (`.subrayado`);
  - destello en los botones principales (`.btn-brillo`);
  - tarjetas con borde rojo que crece (`.tarjeta-roja`);
  - "+" que gira en "Leer más" (`.leer-mas`);
  - aparición escalonada al hacer scroll (`--i`).
- **`prefers-reduced-motion`:** quien pide menos movimiento en su sistema ve todo quieto y visible: sin giro, sin rotación de frases y sin contadores.
- Los engranajes son decorativos (`aria-hidden`). Las frases ocultas llevan `aria-hidden` y sus botones tienen nombre.
- **Responsivo:** el engranaje grande se muestra al 100 % solo desde 1280 px. Por debajo queda tenue para no tapar el titular (detectado en la captura a 1024 px).
- `style.css` pasó a `?v=3` para que los navegadores no usen la versión vieja.
- Se eliminó de `pagina_inicio.html` un bloque `<style>` de 120 líneas que **duplicaba** `style.css` con los colores viejos.

## P10.5 Archivos

- **Modificados:**
  - `templates/base_paginas.html`: tokens de color, tipografía, header, menú móvil y footer.
  - `static/css/style.css`
  - `templates/pagina_inicio.html`
  - `templates/pagina_servicios.html`, `pagina_nosotros.html`, `pagina_proyectos.html` y `pagina_contacto.html`: solo los colores fijos (`#101417`, `#0A0E11`, `#0E1520`, `#A84B43`) pasan a los tokens de marca, más el header blanco al hacer scroll.
- **Sin cambios:** paneles internos (`base_usuarios.html`, `style_usuarios.css`), vistas, modelos y tests.

## P10.6 Cómo volver al diseño anterior

Si el rediseño no convence, se copian de vuelta los archivos del respaldo (desde `Evidencias Sistema/`):

```powershell
Copy-Item ..\respaldo_diseno_anterior\templates\* templates\ -Force
Copy-Item ..\respaldo_diseno_anterior\static\css\style.css static\css\ -Force
```

Si se aprueba, se puede borrar la carpeta `respaldo_diseno_anterior/`.

## P10.7 Ajustes tras la revisión del usuario (25-10-2026)

- **Titular:** ahora dice solo **"Ingeniería de especialidades técnicas"**. Se quitaron el subrayado y ", desde 2006.", y con ellos el CSS que ya no se usaba (`.subrayado`).
- **Header siempre blanco al bajar.** La causa fue un error del propio rediseño: el script de cada página hacía `add('bg-white')` y justo después `remove('bg-white')`, porque las dos clases que alternaba antes quedaron con el mismo nombre. Ahora el fondo es fijo y el script solo cambia la sombra y el borde. Corregido en las 5 páginas.
- **Engranajes sincronizados** (engranan de verdad):

  | | Grande | Chico |
  |---|---|---|
  | Dientes | 24 | 8 |
  | Radio | 205 | 205/3 ≈ 68,33 |
  | Vuelta completa | 60 s, horario | 20 s, antihorario |

  - Tienen **el mismo paso de diente**, así que el chico gira **3 veces más rápido**.
  - Los centros están a 273,33, la suma de ambos radios, y la fase está ajustada con `stroke-dashoffset` para que en el punto de contacto un diente quede frente a un hueco.
  - Se verificó congelando la animación en 0; 2,5; 7 y 13 s: engranan en todos los instantes.
- **Catálogo de proyectos: botón "Mostrar menos".**
  - Aparece cuando hay más de 8 proyectos visibles.
  - Vuelve a los primeros 8 y sube al inicio de la lista. Sin eso, el usuario quedaría abajo, en el footer.
  - El foco pasa al primer proyecto.
  - Con una búsqueda sin resultados se ocultan ambos botones.
- **Verificación:**
  - 69/69 tests;
  - prueba en Edge: header `rgb(255, 255, 255)` al bajar en las 5 páginas, catálogo 8 → 24 → 8, sin errores de JavaScript.
- **Archivos:** `templates/pagina_inicio.html`, `templates/pagina_proyectos.html`, el script del header en `pagina_servicios.html`, `pagina_nosotros.html` y `pagina_contacto.html`, y `static/css/style.css`.


---
---

# Parte 11 — Entorno local sin Docker y verificación en dos pasos (2FA)

**Fecha:** 30-10-2026
**Motivo:** Docker no funcionaba en uno de los equipos del grupo. Hacía falta poder correr el proyecto directamente con Python.
**Verificación (local, sin Docker, SQLite):**
- 86/87 tests aprobados al cierre de la Parte 12. La falla se explica en P11.1.
- Migraciones completas aplicadas sobre una base limpia.
- Portada y Django Admin responden 200.

## P11.1 Desarrollo local sin Docker

Cada servicio de Docker tiene un reemplazo local:

| Servicio en Docker | Reemplazo local |
|---|---|
| PostgreSQL | **SQLite** (`db.sqlite3` en la carpeta del proyecto; no se instala nada) |
| Redis (caché y límites de intentos) | Caché en memoria del proceso |
| Celery worker / beat | Tareas ejecutadas **en el mismo proceso** (`CELERY_TASK_ALWAYS_EAGER=True`) |
| ClamAV | **Desactivado** (`CLAMAV_HOST=` vacío). Las subidas no se analizan; solo sirve para desarrollo. |

- **Nuevo `.env.local.example`:** la configuración local. Se copia como `.env`.
- **Nuevo `iniciar_local.ps1`:** crea el `venv` si no existe, instala `requirements.txt`, crea el `.env` si falta, aplica las migraciones y levanta `runserver`.

  ```powershell
  powershell -ExecutionPolicy Bypass -File .\iniciar_local.ps1
  .\venv\Scripts\python.exe manage.py createsuperuser   # una sola vez, en otra terminal
  ```

- **`sinergi/settings.py`:**
  - `CELERY_BROKER_URL` y `CELERY_RESULT_BACKEND` ahora se leen del `.env`.
  - Nuevo `CELERY_TASK_ALWAYS_EAGER`.
  - Con Docker no cambia nada: los valores por defecto son los de antes.
- **Diferencias con Docker:**
  - La purga diaria de archivados no corre sola, porque no hay `celery beat`.
  - La base local es independiente de la de Docker.
- **Test que falla solo en SQLite:** `test_mismo_id_en_ambas_tablas_no_da_acceso`.
  - SQLite reinicia los ids en cada test, así que el cliente "gemelo" del test termina **sobrescribiendo** al cliente dueño de la obra (mismo id).
  - En PostgreSQL las secuencias no se reinician y el test no choca. No es una falla de la aplicación.

## P11.2 Verificación en dos pasos (2FA) con TOTP

- **Estándar TOTP (RFC 6238):** funciona con **Microsoft Authenticator**, Google Authenticator, Authy, Bitwarden, etc.
  - La app y el servidor comparten un secreto, entregado una sola vez por QR.
  - Cada 30 segundos ambos calculan el mismo código de 6 dígitos a partir de la hora.
  - Es gratuito y local: sin SMS ni APIs externas.
- **Librerías:** `pyotp` (cálculo de los códigos) y `qrcode` (QR como `<svg>` insertado en la página, sin imágenes ni Pillow).
- **Diferencias con la especificación `Sistema_2FA_Sinergi.md`:**
  - Se usa `pyotp` en vez de `django-otp`, y el limitador de intentos propio (`sinergi/seguridad.py`) en vez de `django-axes`.
  - `django-otp` protege con un middleware y un decorador `otp_required` que hay que poner en cada vista. Basta olvidar uno para que una vista quede abierta solo con la contraseña.
  - Aquí la sesión no existe hasta validar el código (P11.3). `django-axes` duplicaría el bloqueo que ya existe.
  - **Política final:** el 2FA quedó **opcional para todos los roles** (decisión del equipo, ver Parte 12), no obligatorio para Admin y Empleado como dice la especificación. Esto debe quedar registrado en la matriz de control de cambios.

## P11.3 Flujo de inicio de sesión

```
Usuario + contraseña correctos
        │
        ├── sin 2FA activado ──────────► sesión abierta ─► panel
        │
        └── con 2FA activado ──► datos "pendientes" en la sesión (5 min, SIN iniciar sesión)
                                        │
                                        ▼
                               /usuarios/login/2fa/  código de 6 dígitos
                                        │ válido
                                        ▼
                                 sesión abierta ─► panel
```

- **La sesión no se abre hasta validar el código.** Mientras tanto la persona no está autenticada. Ninguna vista con `@login_required`, ni la API, ni Django Admin la dejan pasar, sin tener que proteger cada vista por separado.
- Funciona igual para el personal y para los clientes. La sesión recuerda qué backend (qué tabla) validó la contraseña.

## P11.4 Protecciones

| Riesgo | Protección |
|---|---|
| Probar códigos al azar | 5 códigos incorrectos por cuenta → bloqueo de 15 minutos (HTTP 429). Hay que volver a ingresar la contraseña. |
| Reutilizar un código visto (*replay*) | Se guarda el último paso de tiempo usado (`totp_ultimo_paso`). Un código aceptado no sirve de nuevo aunque siga dentro de sus 30 s. |
| Dos envíos simultáneos del mismo código | El código se marca como usado con un `UPDATE` condicional atómico: solo uno de los dos pasa. |
| Reloj del celular desfasado | Se acepta ±1 paso (±30 s). |
| Entrar por el login propio de Django Admin (pedía solo la contraseña) | `admin.site.login` redirige al login del sitio. |
| Comparación de códigos | `hmac.compare_digest` (tiempo constante). |
| Celular perdido | El admin reinicia el 2FA (P12.6). |

---
---

# Parte 12 — Mi perfil por rol, verificación de correo, foto de perfil y engranaje del hero

**Fecha:** 30-10-2026
**Verificación (local, SQLite):**
- **87/88 tests** aprobados, **19 de ellos nuevos** (10 de 2FA y 9 de perfil). La única falla es la de SQLite explicada en P11.1.
- `makemigrations --check` sin cambios pendientes.
- **Revisión responsiva con Microsoft Edge (Playwright):**
  - las 5 páginas públicas en 360, 390, 768, 1024 y 1440 px de ancho;
  - "Mi perfil" (empleado y cliente), "Activar 2FA" y el panel del empleado en 390 y 1440 px;
  - sin scroll horizontal, sin elementos fuera de pantalla y sin errores de JavaScript.

## P12.1 Mi perfil (`/usuarios/perfil/`)

- Se entra desde el **avatar del header**, que ahora es un enlace y se ve también en móvil.
- Lo que puede cambiar cada rol:

| Rol | Foto | Nombre | Usuario y correo | Contraseña | Verificar correo | 2FA |
|---|:-:|:-:|:-:|---|:-:|---|
| **Cliente** | ✅ | ❌ | ❌ | **Solicitud al administrador** (P12.4) | ✅ | ✅ opcional ("Recomendada") |
| **Empleado** | ✅ | ✅ | ❌ (los gestiona el admin) | ✅ | ✅ | ✅ opcional, con aviso **"MUY RECOMENDABLE"** |
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ opcional, con aviso **"MUY RECOMENDABLE"** |

- Las reglas se aplican **en el servidor**, no solo ocultando campos:
  - el formulario del empleado no tiene los campos `username` ni `email`, así que aunque alguien los envíe a mano se ignoran;
  - el cliente no recibe formularios de datos ni de contraseña.
- **Cambio de contraseña (personal):** pide la contraseña actual y aplica las mismas reglas de siempre (mínimo 10 caracteres, no común, no solo números). La sesión actual sigue abierta y **las demás sesiones se cierran**.
- Cambiar el correo (admin) lo deja **sin verificar**.
- Los cambios quedan en el **registro de actividad**: datos, contraseña, 2FA activado y 2FA desactivado.
- En el login, **el cliente entra como siempre**. El 2FA y la verificación de correo son opciones dentro de su perfil.

## P12.2 Verificación en dos pasos desde el perfil

- **2FA opcional para todos.** Ya no se fuerza al iniciar sesión, como en la primera versión de la Parte 11.
- Para el personal la tarjeta queda **destacada en rojo** con **"MUY RECOMENDABLE PARA LA SEGURIDAD"**, porque tiene acceso a proyectos, documentos y datos de clientes. Al cliente se le muestra como "Recomendada".
- **Activar** (`/usuarios/perfil/2fa/`):
  - se muestran el QR y la clave para escribirla a mano si la cámara no lee el QR;
  - el secreto vive en la sesión y **solo se guarda cuando el primer código de la app es correcto**. Un QR escaneado a medias no deja la cuenta inutilizable.
- **Desactivar:** exige **el código actual de la app**. Quien encuentre una sesión abierta en un equipo ajeno no puede quitar el 2FA.
- Mismo límite de intentos que el login.

## P12.3 Verificación de correo electrónico

- Botón **"Enviar correo de verificación"** en el perfil. Llega un enlace firmado que vale **48 horas**.
- **Seguridad del enlace:**
  - firmado con `SECRET_KEY` (`django.core.signing`): no se puede inventar ni modificar;
  - incluye el correo: si la cuenta lo cambia después, el enlace viejo ya no verifica nada;
  - **no exige sesión**, porque puede abrirse en el celular; el token firmado es la prueba;
  - máximo **3 correos por hora** por cuenta.
- **Configuración** (variables `EMAIL_*` en `.env`; ver `.env.example`):
  - **sin `EMAIL_HOST`** (entorno local, sin Docker): el correo **no sale a internet**. Se imprime en la terminal del servidor y la página lo advierte con "Modo desarrollo: el correo NO se envió de verdad".
  - **Gmail:** `EMAIL_HOST=smtp.gmail.com`, la cuenta en `EMAIL_HOST_USER` y una **contraseña de aplicación** (16 letras, sin espacios) en `EMAIL_HOST_PASSWORD`. Requiere la verificación en 2 pasos de Google.
  - **Brevo (producción):** `EMAIL_HOST=smtp-relay.brevo.com`, con el usuario y la clave SMTP del panel de Brevo.
  - Puerto 587 con TLS por defecto. Hay un tiempo límite de 15 s: un SMTP caído no deja la página colgada.
  - Si el SMTP falla, se avisa al usuario y queda en el log.
  - Prueba rápida de la configuración: `python manage.py sendtestemail tu@correo.cl`.
  - Al principio la configuración era una sola variable `EMAIL_URL` (`smtp+tls://usuario:clave@host:587`). Se cambió a variables separadas porque obligaba a escribir la `@` del usuario como `%40` y era fácil equivocarse.
- Si el cliente no tiene correo registrado, puede **solicitar su registro** al administrador.

## P12.4 Contraseña del cliente: solicitud al administrador

- Nuevo tipo de petición **"Cuenta / cambio de contraseña"** (`Peticion.TIPOS`, migración `proyectos/0014`).
- El botón **"Solicitar cambio de contraseña"** abre una petición ya preparada (tipo y asunto). Le llega al admin en su bandeja de peticiones.
- El admin cambia la contraseña desde **Gestión de Usuarios → Editar** y responde en la misma conversación.

## P12.5 Foto de perfil

- **JPG, PNG o WEBP, máximo 5 MB.** Se valida el **contenido real** con Pillow, no la extensión: un `<script>` renombrado a `.png` se rechaza.
- **Nunca se guarda el archivo subido.** Se genera una imagen nueva:
  - JPEG cuadrado de 256×256;
  - orientación corregida;
  - **sin metadatos EXIF** (por ejemplo, la ubicación GPS de una foto de celular).
- Nombre aleatorio (`fotos_perfil/<uuid>.jpg`). Al cambiarla se borra la anterior, y al eliminar la cuenta se borra su foto.
- **Protegida:** se sirve en `/usuarios/foto/<nombre>.jpg` **solo con sesión iniciada**. Las rutas de `/media/` siguen sin servir nada que no sea un documento autorizado.
- Se muestra en el header y en el perfil. Sin foto, se ven las iniciales como antes (`templates/_avatar.html`).

## P12.6 Reinicio del 2FA (celular perdido)

- **Panel web del admin:** casilla **"Reiniciar 2FA"** al editar una cuenta de personal o de cliente.
- **Django Admin:** columna "2FA" y acción **"Reiniciar 2FA"** en Personal y en Clientes.
- La persona vuelve a entrar solo con su contraseña y puede activarlo de nuevo desde su perfil.

## P12.7 Base de datos

Nuevo modelo abstracto `Perfil` (`usuarios/models.py`), heredado por **`CustomUser` y `Cliente`**. Las dos tablas tienen los mismos campos:

| Campo | Tipo | Uso |
|---|---|---|
| `foto` | ImageField (`fotos_perfil/`) | Foto reprocesada; vacío = iniciales |
| `email_verificado` | Boolean | El dueño abrió el enlace de verificación |
| `totp_secreto` | Char(32) | Secreto del 2FA; vacío = desactivado |
| `totp_ultimo_paso` | PositiveBigInteger | Último código usado (anti *replay*) |

- Ningún campo es editable en los formularios genéricos (`editable=False`): solo cambian por sus flujos propios.
- **Migraciones:** `usuarios/0010_dos_factores` (2FA del personal), `usuarios/0011_perfil_foto_correo_2fa_clientes` y `proyectos/0014_peticion_tipo_cuenta`.

## P12.8 Engranaje del hero: más chico y más robusto

- **Antes:** dibujado con trazos (`stroke-dasharray`), con anillo delgado y dientes largos ("palos"), de 24 y 8 dientes.
- **Ahora:** engranajes **macizos** como en la referencia, con agujero central:

  | | Grande | Chico |
  |---|---|---|
  | Dientes | 16 | 8 |
  | Radio de paso | 170 (antes 205) | 85 |
  | Alto del diente | 27 (antes 34 y delgado) | 27 |
  | Cuerpo (raíz − agujero) | 71 | 32 |
  | Vuelta completa | 60 s, horario | **30 s**, antihorario |

- **Dientes trapezoidales cortos.** El ancho de cada diente es una **fracción del paso en cada radio** (55 % en la raíz y 30 % en la punta). Así el diente del grande cabe en los huecos del chico, que son más angostos.
- **Engranan de verdad:**
  - mismo paso de diente, por eso el chico gira **2 veces más rápido**;
  - centros a 255, la suma de los radios de paso;
  - fase ajustada para que en el punto de contacto un diente quede frente a un hueco.
  - Se verificó renderizando **12 posiciones de un paso completo**: siempre queda holgura y **nunca se traslapan**.
- Se movieron más abajo dentro del dibujo, porque el header tapaba la punta del chico. En escritorio (≥1280 px) la opacidad bajó de 100 % a 60 %: relleno al 100 %, competía con el titular. Bajo 1280 px sigue al 25 %.
- Los paths se generaron con un script que calcula la geometría, por eso las coordenadas son exactas.
- `style.css` pasó a `?v=4`.

## P12.9 Ajustes del hero tras la revisión del usuario (30-10-2026)

- **El color de la tuerca cambiaba justo entre 1279 y 1280 px.**
  - **Causa:** el SVG tenía `opacity-25 … xl:opacity-60`, y en Tailwind `xl` es "desde 1280 px". Bajo ese ancho la opacidad caía de golpe del 60 % al 25 %.
  - Venía del rediseño (P10.4): bajo 1280 px el engranaje queda detrás del titular y se oscureció para que el texto se pudiera leer.
  - **Corrección:** el SVG pasó **debajo del degradado oscuro** del hero (`-z-[15]`, entre la foto y el degradado), sin opacidad por ancho. El degradado va de negro a la izquierda (texto) a transparente a la derecha, así que protege el texto en cualquier ancho y el color ya no salta.
- **También saltaba la posición en 1280 px** (`sm:-right-32` → `xl:right-[-4%]`: 76 px de golpe).
  - Ahora es una sola fórmula continua: `right: min(16vw − 256px, −4vw)`. Da −194 px en 390 px y −4 % desde 1280 px.
  - Medido en Edge: el centro del engranaje se mueve **1 px entre 1279 y 1280** (antes 76 px). La opacidad calculada es 1 en todos los anchos.
- **Tercera tuerca, chiquitita**, para llenar el espacio vacío abajo a la izquierda del grupo en pantallas grandes:

  | | Grande | Chico | Mini (nueva) |
  |---|---|---|---|
  | Dientes | 16 | 8 | 6 |
  | Radio de paso | 170 | 85 | 63,75 |
  | Posición | — | arriba a la izquierda | abajo a la izquierda |
  | Vuelta completa | 60 s, horario | 30 s, antihorario | **22,5 s**, antihorario |
  | Color | rojo | blanco 55 % | blanco 35 % |

  - Mismo paso de diente que las otras dos. Engrana con la grande en un hueco existente (a 135°, 12 pasos de la fase de la grande).
  - Se verificó en 12 posiciones de un paso completo: **no se traslapa**.
- **Verificación:**
  - capturas en 390, 1024, 1279, 1280, 1440 y 1920 px sin scroll horizontal;
  - tests de `web` aprobados;
  - `style.css` pasó a `?v=5`.
- **Archivos:** `templates/pagina_inicio.html`, `static/css/style.css` (`.engranaje.mini`), `templates/base_paginas.html`.

## P12.10 Tests nuevos (19)

- **`DosFactoresTests` (10):**
  - sin 2FA se entra solo con contraseña;
  - un código incorrecto no activa el 2FA;
  - con 2FA, la contraseña sola no abre sesión, para personal y para clientes;
  - un código no se puede reutilizar;
  - bloqueo tras 5 códigos incorrectos;
  - el paso 2 vence a los 5 minutos;
  - no hay paso 2 sin pasar por la contraseña;
  - desactivar exige el código;
  - Django Admin no tiene login propio;
  - el admin reinicia el 2FA de personal y de clientes.
- **`PerfilTests` (9):**
  - permisos por rol (el empleado no cambia su usuario aunque lo envíe a mano; el cliente no cambia su contraseña);
  - el correo cambiado queda sin verificar;
  - cambio de contraseña del personal sin cerrar la sesión;
  - foto reprocesada a JPEG 256×256 y protegida por sesión;
  - un archivo que no es imagen se rechaza;
  - verificación de correo por enlace, sin sesión;
  - un enlace alterado o de un correo anterior no verifica;
  - límite de 3 correos por hora;
  - sin SMTP configurado, la página avisa que el correo no salió.

## P12.11 Pendientes

- **Actualizar `Sistema_2FA_Sinergi.md`** y la **matriz de control de cambios**: 2FA opcional, `pyotp` en vez de `django-otp`, limitador propio en vez de `django-axes`.
- **Correo real: se configura solo en Docker y lo prueban los compañeros que usan Docker.** En el entorno local (`.env.local.example`) queda en modo consola, a propósito.
  1. En el `.env` de Docker, completar el bloque `EMAIL_*` (ya viene en `.env.example`): `EMAIL_HOST`, `EMAIL_HOST_USER` y `EMAIL_HOST_PASSWORD`.
     - Con Gmail: contraseña de aplicación de 16 letras, sin espacios.
     - En producción: Brevo.
  2. Recrear los contenedores para que lean el `.env` nuevo: `docker compose up --build`.
  3. Probar el envío: `docker compose exec web python manage.py sendtestemail tucorreo@dominio.cl`.
  4. Probar el flujo completo: Mi perfil → "Enviar correo de verificación" → abrir el enlace → el correo queda "Verificado".
- **Quienes usan Docker** deben correr `docker compose up --build` una vez: `requirements.txt` agregó `pyotp`, `qrcode` y `pillow`.
- Opcional: aplicar el mismo diseño macizo a los engranajes decorativos de la tarjeta "Nuestro Objetivo" y de la franja "¡Contáctanos!", que siguen con el estilo de trazos.

## P12.12 Archivos

- **Nuevos:**

  | Grupo | Archivos |
  |---|---|
  | Código | `usuarios/dos_factores.py`, `usuarios/perfil.py` |
  | Plantillas | `templates/perfil.html`, `templates/perfil_2fa.html`, `templates/login_2fa.html`, `templates/_codigo_2fa.html`, `templates/_avatar.html` |
  | Migraciones | `usuarios/migrations/0010_dos_factores.py`, `usuarios/migrations/0011_perfil_foto_correo_2fa_clientes.py`, `proyectos/migrations/0014_peticion_tipo_cuenta.py` |
  | Entorno local | `.env.local.example`, `iniciar_local.ps1` |

- **Modificados:**

  | Grupo | Archivos |
  |---|---|
  | Modelos, vistas y formularios | `usuarios/models.py` (modelo `Perfil`), `usuarios/views.py` (login en dos pasos), `usuarios/forms.py` (`EdicionCuentaMixin`, `FotoPerfilForm`, `DatosPerfilForm`, casilla "Reiniciar 2FA"), `usuarios/urls.py`, `usuarios/admin.py`, `proyectos/models.py` (tipo de petición `CUENTA`) |
  | Configuración | `sinergi/settings.py` (correo, Celery desde `.env`), `requirements.txt` (`pyotp`, `qrcode`, `pillow`), `.env.example` |
  | Plantillas y estilos | `templates/_header_portal.html` (avatar con enlace a Mi perfil), `templates/pagina_inicio.html`, `templates/base_paginas.html` (`?v=4`), `static/css/style.css` |
  | Tests | `usuarios/tests.py` |


---
---

# Parte 13 — Noticias internacionales (NFPA), filtro por temas de Sinergi y API pública de noticias

**Fecha:** 30-10-2026
**Verificación (local, SQLite):**
- **13/13 tests de `web`** aprobados, 10 de ellos nuevos o reescritos. En la suite completa, la única falla sigue siendo la de SQLite (P11.1).
- Prueba **con las fuentes reales**:
  - la primera actualización tarda ~18 s; la portada siguiente carga desde la caché en 0,01 s;
  - quedan 8 leyes, 4 noticias de la SEC y 6 artículos de NFPA;
  - en Edge, sin scroll horizontal ni errores de JavaScript en 1440 y 390 px.

## P13.1 Objetivo

- Sumar **noticias internacionales** a las de Chile (Ley Chile y SEC), que ya existían.
- Que **todas** sean del rubro de Sinergi: instalaciones eléctricas y corrientes débiles, HVAC, protección contra incendio, seguridad electrónica, sistemas sanitarios y edificación/inmuebles (cartera inmobiliaria y Technical Due Diligence).
- Al hacer clic, cada tarjeta lleva al artículo real.

## P13.2 Fuente internacional: NFPA

- **Lo que se investigó:**
  - NFPA **no tiene API pública ni RSS vigente**: su feed de Feedburner dejó de actualizarse en 2023.
  - Su versión en español está abandonada: 5 artículos, el último de 2024.
  - Su listado de blogs carga los artículos con Coveo, un buscador externo, usando una clave privada. No se usa, por no estar autorizado.
- **Lo que se usa:** el **sitemap público** (`nfpa.org/sitemap.xml`), pensado justamente para que lo lean programas.
  - Tiene 744 artículos técnicos del blog y del NFPA Journal, con la fecha en la URL.
  - De cada artículo nuevo se lee **solo** el título, la bajada y la fecha. No se copia el contenido. `robots.txt` permite estas páginas.
- **Se respeta lo que NFPA marca:** se omiten los artículos exclusivos para miembros (`Require Member Access`), los no indexables (`noIndex`) y los que NFPA excluye de su propio RSS (`HideForRSS`).
- **Carga mínima sobre NFPA:**
  - 1 descarga del sitemap cada 6 horas;
  - los datos de cada artículo se guardan **30 días**, así que solo se descargan los nuevos;
  - máximo 12 artículos por actualización.
- **El sitemap tarda ~16 s en generarse** (medido, para cualquier cliente). Por eso esa descarga tiene un límite de 45 s; las demás siguen en 15 s. Como corre en segundo plano (Celery), el visitante nunca espera.
- **Tarjeta:**
  - etiqueta "Blog NFPA" o "NFPA Journal" más "Internacional";
  - título y bajada;
  - enlace "Leer en nfpa.org (en inglés)", en pestaña nueva y con `rel="noopener noreferrer"`.

## P13.3 Filtro por temas de Sinergi (las tres fuentes)

| Fuente | Entra si… | Queda fuera |
|---|---|---|
| **NFPA** | Toca rociadores, alarmas y detección, humo, evacuación, electricidad (NEC, NFPA 70E, arco eléctrico), baterías y energía, HVAC, seguridad electrónica, agua, edificios (altura, data centers, bodegas, oficinas, conversiones, hospitales) o normas NFPA del rubro (13, 72, 75, 101, 241, 800, 855…) | Bomberos, incendios forestales, rescate, premios, conferencias, nombramientos, campañas educativas |
| **SEC** | Todo, salvo exclusiones | Gas vehicular, Fiestas Patrias (fondas, ramadas, parrillas), combustibles líquidos, cortes de luz y temporales |
| **Ley Chile** | El **título** toca energía, electricidad, construcción, urbanización, edificación, vivienda, copropiedad, incendio, sanitaria, desalinización, climatización o ascensores; o la dicta la SEC, la SISS, el MINVU o el Ministerio de Energía | Derechos de aprovechamiento de aguas, beneficios de bomberos, tránsito, días nacionales |

- **Corrección del filtro de Ley Chile que ya existía.** Dejaba pasar leyes ajenas al rubro:
  - "Reconstrucción nacional y desarrollo económico": *re**construcción*** contiene "construcción".
  - "Beneficios para bomberos accidentados", por la palabra *bomberos*.
  - "Derechos de aprovechamiento de aguas": todo lo del Ministerio de Obras Públicas entraba por el organismo.
  - Con datos reales pasó de 13 a **8 leyes, todas del rubro**.
- Resultado real de NFPA (6 artículos): incendio en data centers (NFPA 75), seguridad de baterías de litio en obras (2), seguridad de edificios de altura, conversión de oficinas a viviendas y seguridad de locales con público.

## P13.4 Traducción al español

- Los títulos y bajadas de NFPA se traducen con **el mismo proveedor de IA del chatbot** (Groq, `LLM_API_KEY`).
  - Es **una sola llamada por actualización**, solo para los artículos nuevos. Cada traducción se guarda 30 días.
  - Las siglas y normas (NFPA 70E, NEC…) no se traducen.
- **Sin `LLM_API_KEY`**, o si la IA falla o responde algo inválido, el artículo se muestra en inglés. La API indica el idioma (`idioma: "en"`) y la tarjeta marca el texto con `lang="en"` para los lectores de pantalla.
- El título original siempre queda disponible (`titulo_original`).

## P13.5 Portada: primero una noticia por fuente

- Ley Chile publica mucho más que las otras fuentes. Si se ordenara solo por fecha, la primera fila serían puras leyes y NFPA quedaría escondida tras "Ver más".
- Ahora **la primera fila muestra la más reciente de cada fuente** (Ley Chile · SEC · NFPA) y después vienen las demás por fecha.
- Se muestran hasta 12: 3 a la vista y el resto con "Ver más noticias".
- Se agregó el enlace "NFPA →" junto a "Ley Chile →" y "Sitio SEC →", y el texto de la sección menciona las fuentes internacionales.

## P13.6 API pública de noticias: `/api/noticias/`

| Petición | Respuesta |
|---|---|
| `GET /api/noticias/` | Todas (hasta 30), de la más reciente a la más antigua |
| `GET /api/noticias/?fuente=nfpa` | Solo una fuente: `leychile`, `sec` o `nfpa` |
| `?fuente=otra` | **400** con las fuentes válidas |
| `POST`, `PUT`, `DELETE` | **405**: solo lectura |
| Más de 60 peticiones por minuto desde una IP | **429** |

- **Formato:**

  ```json
  {"total": 6, "fuentes": {"leychile": "Ley Chile", "sec": "SEC", "nfpa": "NFPA"},
   "noticias": [{"fuente": "NFPA", "codigo": "nfpa", "etiqueta": "Blog NFPA",
                 "titulo": "...", "titulo_original": "...", "bajada": "...", "idioma": "en",
                 "fecha": "2026-09-09", "url": "https://www.nfpa.org/news-blogs-and-articles/..."}]}
  ```

- Hecha con Django REST Framework (`APIView`). Desde el navegador se ve la **API navegable** de DRF, con su documentación.
- **Seguridad:**
  - pública y de solo lectura;
  - **no lee la sesión** (`authentication_classes = []`), así que no expone datos del usuario ni necesita CSRF;
  - **solo lee la caché** y nunca consulta las fuentes durante la petición;
  - el límite por IP usa `ip_cliente()`, que no se deja engañar con un `X-Forwarded-For` falso (P9.4).

## P13.7 Actualización automática, sin intervención manual

El objetivo es que los dueños del sitio nunca tengan que actualizar las noticias a mano, y que la portada no quede desactualizada sin que nadie lo note.

- **Programación con horarios fijos** (`CELERY_BEAT_SCHEDULE`, hora de Chile):

  | Tarea | Antes | Ahora |
  |---|---|---|
  | Noticias y normativa (Ley Chile, SEC, NFPA) | "cada 6 h desde que arrancó beat" | **Todos los días a las 00:00, 06:00, 12:00 y 18:00** |
  | Purga de archivados vencidos | "cada 24 h desde que arrancó beat" | **Todos los días a las 03:30** |

  **Por qué:** en producción `celery-beat` no guarda su archivo de estado. Con intervalos, cada reinicio o despliegue volvía a contar desde cero, y con despliegues diarios la purga podía no correr nunca. Con horarios de reloj eso ya no pasa.
- **Respaldo si la programación falla:**
  - si las noticias guardadas tienen **más de 7 horas** (beat o el worker caídos, Redis reiniciado), la primera visita a la portada o a la API pide una actualización en segundo plano;
  - mientras tanto se sigue mostrando lo guardado;
  - un candado de 15 minutos evita que cada visita repita el pedido.
- **Servicios que vuelven solos:** `celery-worker` y `celery-beat` tienen `restart: unless-stopped` también en `docker-compose.yml` (en producción ya lo tenían).
- **Las noticias ya no desaparecen:** si las fuentes fallan, lo último se conserva **7 días** (antes 2). Si ninguna fuente responde, queda un error en el log: `Noticias: ninguna fuente respondió`.
- **Se ve cuándo se actualizó:**
  - la portada muestra "Se actualizan solas cada 6 horas · Última actualización: 30 oct 2026, 18:18";
  - la API devuelve `"actualizado"` (fecha y hora ISO).
- **Verificación:**
  - `celery beat` arrancado localmente carga ambas tareas con su horario (`0 */6 * * *` y `30 3 * * *`);
  - la tarea ejecutada como lo haría el worker terminó con `SUCCESS`, 18 noticias guardadas y la hora registrada;
  - tests nuevos en `ActualizacionAutomaticaTests`:
    - los horarios corresponden a tareas reales;
    - con datos al día no se pide actualizar;
    - con datos viejos se pide una sola vez aunque haya varias visitas.
- **Los tests ya no descargan noticias reales.** En local Celery ejecuta las tareas en el mismo proceso, así que los tests que abrían la portada con la caché vacía descargaban Ley Chile, SEC y NFPA de verdad. La base de tests (`sinergi/pruebas.py`) ahora lo impide para todos, y la suite completa bajó de ~75–100 s a ~30 s.
- **En local sin Docker** no hay `celery-beat`. Ahí actúa solo el respaldo: la primera visita después de 7 horas actualiza, y esa visita espera unos 18 s.

## P13.8 Tests (`web/tests.py`)

- Las descargas se simulan por URL, con un sitemap y páginas de artículos de NFPA de prueba. **Ningún test llama a la IA real**, aunque el `.env` tenga clave.
- Tests:
  - filtro por tema en las tres fuentes;
  - título sin el prefijo "NFPA |", y bajada desde `Subtitle` o `metaDescription`;
  - un artículo no se descarga dos veces;
  - traducción guardada: la IA no se vuelve a llamar;
  - una respuesta inválida de la IA deja el texto en inglés;
  - una fuente caída no borra las otras;
  - la portada muestra NFPA;
  - orden de la portada: una por fuente;
  - API: filtro, 400, 405 y límite 429.

## P13.9 Pendientes

- **Traducción en Docker:** basta con poner `LLM_API_KEY` en el `.env`; es la misma clave del chatbot. En local, sin clave, NFPA se ve en inglés.
- NFPA cubre bien incendio, electricidad y edificación. **No cubre HVAC ni sanitarios.** Si se quiere, se puede evaluar una fuente internacional para esos temas (por ejemplo, ASHRAE) con el mismo filtro.
- Si NFPA rediseña su sitio, la lectura puede dejar de funcionar. Las otras fuentes siguen y lo último de NFPA se mantiene 48 h. El aviso queda en el log: `Noticias: no se pudo leer…`.

## P13.10 Archivos

- **Modificados:**
  - `web/noticias.py`: fuente NFPA, filtros, traducción, orden de portada y `todas()` para la API.
  - `web/views.py`: `NoticiasAPI`.
  - `web/urls.py`: `api/noticias/`.
  - `templates/pagina_inicio.html`: tarjeta NFPA, bajada, enlaces y textos.
  - `web/tests.py`: reescrito.
  - `sinergi/settings.py`: horarios fijos con `crontab`.
  - `docker-compose.yml`: `restart` del worker y de beat.
  - `sinergi/pruebas.py`: los tests no descargan noticias reales.
- **Sin cambios de base de datos:** todo vive en la caché (Redis en Docker, memoria en local).

---
---

# Parte 14 — Avisos por correo, paneles en vivo, curaduría de noticias, fuentes HVAC/sanitaria y engranajes

**Fecha:** 16-11-2026
**Motivo:** cerrar funciones que pide la Definición del proyecto (secciones 2.2 y 2.3, Módulo 3) y pendientes de las Partes 12 y 13.
**Verificación (local, SQLite):**
- 116/117 tests aprobados. La única falla es la conocida de SQLite (P11.1).
- 19 tests nuevos: `proyectos/test_notificaciones.py` (9), `proyectos/test_en_vivo.py` (5) y `web/tests.py` (5: curaduría y fuentes nuevas).
- Descarga real de las 5 fuentes de noticias: Ley Chile, SEC, NFPA, CSE y CIBSE Journal.

## P14.1 Notificaciones automáticas por correo (Definición 2.3)

- **Flujo:** `django signal → tarea Celery → SMTP` (Brevo en producción). La señal solo encola la tarea cuando la transacción se confirma (`on_commit`); el correo lo envía `celery-worker`, nunca la petición web.
- **Si el SMTP falla**, la tarea reintenta sola a los 1, 2 y 4 minutos. **Si Celery o Redis no responden**, la acción del usuario no falla: queda en el log.

  | Evento | Destinatario |
  |---|---|
  | Cuenta creada (cliente o personal) | La persona de la cuenta. Bienvenida con su usuario y el enlace para entrar. **Nunca la contraseña.** |
  | Petición nueva abierta por el cliente | El ingeniero a cargo de la obra. Si no hay, los admins. |
  | Petición nueva abierta por Sinergi | El cliente. |
  | Respuesta de Sinergi en una petición, con la casilla **"Enviar por correo electrónico"** marcada | El cliente, con el mensaje completo. Sin marcar, la respuesta queda solo en el chat. |
  | Avance de la obra: proyecto registrado, cambio de estado, fases y subfases | El cliente dueño del proyecto. |

- **Avance agrupado:** el primer cambio de la bitácora programa el correo para dentro de `AVISOS_AGRUPAR_MINUTOS` (5 por defecto); los cambios de ese lapso salen en el mismo correo como resumen. Así el cliente no recibe un correo por cada clic del ingeniero. En local (`CELERY_TASK_ALWAYS_EAGER=True`) no hay espera: cada cambio se imprime de inmediato.
- **Correo en texto y HTML** (`templates/correos/aviso.txt` y `aviso.html`, con estilos en línea para Gmail y Outlook). Un correo por destinatario: nadie ve el correo de los demás.
- **Nuevo en `.env`:** `SITIO_URL` (dirección pública para los enlaces del correo; vacío = `http://localhost:8000`, o `https://DOMINIO` si `DOMINIO` no es localhost) y `AVISOS_AGRUPAR_MINUTOS`.
- **Pendiente (Definición 2.1, paso 3):** la activación de cuenta por enlace (el cliente define su propia contraseña). Hoy el admin crea la cuenta con contraseña y la entrega por otro medio; el correo de bienvenida lo dice.

## P14.2 Estado del proyecto que se actualiza solo (Definición 2.2)

- **Cada 3 segundos** los paneles del cliente, del empleado y del admin piden `GET /proyectos/en-vivo/`: una "huella" por proyecto visible para ese usuario (solo JSON, una consulta liviana).
- La huella cambia con todo lo que se ve en los paneles: datos del proyecto, estado, fases y subfases (cada cambio deja una anotación en la bitácora) y documentos.
- **Si cambió**, el navegador vuelve a pedir el panel en segundo plano y reemplaza solo las zonas marcadas con `data-vivo` (tarjetas, detalle con hitos/ficha/bitácora, documentos, filas e indicadores del admin). La pestaña abierta, el proyecto seleccionado, los filtros y los formularios a medio llenar no se tocan.
- **Si aparece o desaparece un proyecto**, muestra un aviso "Hay cambios en los proyectos · Actualizar" en vez de reordenar la página sola.
- No consulta con la pestaña oculta. Si la sesión expira, deja de consultar.
- La consulta en segundo plano lleva la cabecera `X-En-Vivo` y `_mensajes.html` no lee los avisos en ella, para no "gastar" un mensaje que el usuario aún no ve.

## P14.3 Curaduría de noticias (Módulo 3)

- **Nueva pestaña "10. Noticias"** en el panel del admin: todo el feed actual con un botón **Ocultar / Mostrar otra vez** por noticia.
- Lo oculto deja de verse en la portada y en `/api/noticias/`; su lugar lo toma la siguiente noticia.
- Solo se pueden ocultar noticias que están en el feed (no URLs arbitrarias). Solo el rol ADMIN. Queda en el Registro de Actividad.
- **Base de datos:** modelo `web.NoticiaOculta` (migración `web/0001_noticia_oculta`): enlace, título, fuente, quién y cuándo.

## P14.4 Fuentes internacionales de HVAC y sanitaria (pendiente P13.9)

- **ASHRAE no se pudo usar:** su sitio responde 403 a cualquier programa (también el RSS y el sitemap). Lo mismo las revistas de BNP Media (ACHR News, PM Engineer). No se intentó saltar ese bloqueo.
- **Se agregaron dos revistas técnicas de ingeniería de instalaciones** con RSS público y `robots.txt` sin restricciones:
  - **Consulting-Specifying Engineer (CSE)**, EE. UU. (`csemag.com`).
  - **CIBSE Journal**, de la Chartered Institution of Building Services Engineers, Reino Unido (`cibsejournal.com`).
- **Filtro:** solo artículos de HVAC y sanitaria, buscando en el título y la bajada (CSE etiqueta todo con categorías genéricas). Fuera premios, webcasts, conferencias y anuncios de la revista. Hasta 5 por revista.
- Se usa solo lo que trae el RSS (título, bajada, fecha); no se descargan páginas. Se traducen con la misma IA que NFPA.
- **Portada:** etiqueta celeste, "Internacional" y enlace "Leer en csemag.com / cibsejournal.com (en inglés)". **API:** `?fuente=cse` y `?fuente=cibse`.

## P14.5 Engranajes decorativos macizos (pendiente P12.11)

- Los engranajes de la tarjeta **"Nuestro Objetivo"** y de la franja **"¡Contáctanos!"** pasaron del estilo de trazos (`stroke-dasharray`) al macizo del hero: 16 dientes trapezoidales cortos (55 % del paso en la raíz, 30 % en la punta) y agujero central. Path generado por script con la misma geometría del hero, escalada a 200×200.
- Opacidad un poco menor (20 % → 15 % y 15 % → 12 %): un engranaje relleno pesa más a la vista que uno de trazos.

## P14.5b Peticiones: "Enviar por correo electrónico" reemplaza a "Nota interna"

- En la conversación de una petición, la casilla del personal **"Nota interna (el cliente no la ve)"** se reemplazó por **"Enviar por correo electrónico"**: el mensaje se publica en el chat como siempre y, además, le llega completo al cliente por correo (con el enlace a la conversación).
- Ya no se crean notas internas nuevas. Las que existían siguen ocultas para el cliente y se siguen mostrando al personal como "NOTA INTERNA".
- Solo el personal ve la casilla; si un cliente la envía igual (manipulando el formulario), se ignora.

## P14.5c Ventana sobrepuesta: peticiones y formularios del panel sin salir de él

- **Abrir un chat** (bandeja "Peticiones & Chat") lo muestra en un **panel lateral** que se desliza desde la derecha; **"+ Nueva Petición"** (bandeja, "Nueva Petición sobre esta Obra" del portal del cliente y los botones de "Mi perfil") abre una **ventana centrada** (pantalla completa en móvil). Al enviar la petición nueva, la misma ventana pasa a mostrar su conversación.
- Se cierra con la X, con Esc, con clic fuera o con "Cancelar". Al cerrar se actualiza la bandeja y el contador del menú sin recargar el panel. El ícono ↗ abre la página completa; Ctrl+clic abre en otra pestaña como antes.
- **Cómo funciona:** la ventana (`templates/_ventana.html`) carga la página existente en un `iframe` del mismo sitio, así el chat, las validaciones y los avisos funcionan igual que solos; dentro de la ventana se ocultan la barra superior y el pie. Las páginas siguen existiendo (los enlaces de los correos las abren normalmente).
- **Seguridad:** el sitio sigue sin poder mostrarse dentro de otros sitios (`X-Frame-Options: DENY`, `frame-ancestors 'none'`). Solo las dos vistas de peticiones llevan el decorador `ventana_interna` (`sinergi/seguridad.py`), que permite enmarcarlas **solo desde el mismo sitio** (`SAMEORIGIN`, `frame-ancestors 'self'`). Si la sesión venció, la ventana se cierra y el panel recarga (va al login).
- **También en ventana centrada:** Solicitar nuevo proyecto (cliente), Crear / editar usuario y Crear / editar empresa (admin), Nueva subfase y Editar fase / subfase (pantalla de control de obra). **Asignar cliente a una solicitud** (admin) usa una ventana centrada más ancha, porque tiene dos formularios lado a lado.
- **Al guardar** un formulario desde la ventana, se cierra y el panel (o el control de obra) se recarga en el destino de siempre, mostrando el aviso de "guardado". Si hay errores de validación, se ven dentro de la ventana.
  - Cómo: dentro de la ventana, `base_usuarios.html` agrega `_ventana=1` a los formularios. Si la vista termina en una redirección a una página que no va en ventana, `ventana_interna` responde `templates/ventana_cerrar.html` con el destino en vez de redirigir el iframe (así el aviso no se pierde dentro de la ventana). Sin `_ventana`, la vista redirige como siempre.
- Para sumar otra pantalla a la ventana: decorar su vista con `@ventana_interna` y poner `data-ventana` en el enlace (`data-ventana="lateral"` o `"ancha"` para otras formas).

## P14.5d Pestaña "Inicio" en los tres portales

- **Nueva opción "Inicio"** al principio del menú lateral del cliente, del empleado y del admin. Es la pestaña que abre por defecto al entrar (antes: Mis Proyectos / Proyectos Asignados / Mi Perfil). Con `?tab=...` en la dirección sigue abriendo esa pestaña.
- **Contenido** (`templates/_inicio.html`, compartido por los tres):
  - Saludo "Bienvenido, nombre", el panel y la fecha.
  - **Tarjeta de perfil** con foto (o iniciales), nombre y correo: lleva a **Mi perfil** (foto, datos, contraseña y 2FA).
  - **Proyectos** del usuario (el cliente, los suyos; el empleado, los asignados; el admin, todos los activos) con código, avance y estado. Al tocar uno, abre su pestaña, lo selecciona y lo resalta. Se actualiza solo con el estado en vivo (P14.2).
  - **Resumen** de obras por estado y mensajes sin leer.
  - **Accesos rápidos:** un botón por cada opción del menú lateral, con su ícono y contador. Se arman solos desde el menú, así que si se agrega o quita una opción aparece o desaparece también aquí, y la grilla se reacomoda según cuántas haya (y según el ancho de pantalla).
- "Marcar como Finalizado" (y los demás cambios rápidos de estado) ahora vuelven a la pestaña de proyectos, no al Inicio.

## P14.5e Borrado automático de las conversaciones (Peticiones & Chat) a los 60 días

- **Regla:** una petición que lleva más de `DIAS_CHAT` días (60 por defecto) **sin actividad** se elimina completa, con todos sus mensajes, de PostgreSQL. Cuenta como actividad un mensaje nuevo o un cambio de estado (`ultima_actividad`): una conversación que sigue en uso nunca se corta a la mitad, aunque haya empezado hace más de 60 días.
- **Cuándo:** tarea diaria de Celery `proyectos.tasks.purgar_chats`, a las 03:45 (hora de Chile), justo después de la limpieza de archivados (03:30).
- **Constancia:** cada borrado queda en el Registro de Actividad como `sistema · Eliminación · PET-N asunto · Automático: 60 días sin actividad (N mensajes)`. El contenido de los mensajes no se guarda.
- **Aviso a los usuarios:** en la bandeja "Peticiones & Chat" y dentro de cada conversación se avisa que se eliminan tras 60 días sin actividad.
- **Configurable** en el `.env`: `DIAS_CHAT=60`.
- **Probarla a mano** (borra de verdad): `docker compose exec web python manage.py shell -c "from proyectos.tasks import purgar_chats; print(purgar_chats())"`.

## P14.5f SuperAdmin de demostración: una sesión, tres vistas

- **Para qué:** presentar el sistema completo sin cerrar e iniciar sesión con tres usuarios. Una cuenta **SuperAdmin** tiene en la barra superior el selector **"SuperAdmin · Vista: Admin | Empleado | Cliente"**.
- **Cómo funciona** (`usuarios/superadmin.py`): son tres cuentas reales, una por rol. Solo la principal tiene contraseña.

  | Cuenta | Tabla y rol | Contraseña |
  |---|---|---|
  | `superadmin` | Personal, Admin web (no superusuario Django) | Sí: con ella se inicia sesión |
  | `superadmin_empleado` | Personal, Empleado | No: nadie puede entrar directo |
  | `superadmin_cliente` | Cliente (empresa "Empresa Demo (SuperAdmin)") | No: nadie puede entrar directo |

  Al iniciar sesión como `superadmin`, la sesión queda marcada. Solo una sesión marcada puede cambiar de vista: abre la sesión de la cuenta de ese rol y conserva la marca. Como cada vista es una cuenta real, ve y puede hacer exactamente lo mismo que un usuario normal de ese rol (los permisos de las vistas no se tocaron).
- **Seguridad:** cualquier otro usuario (otro admin, un cliente) no ve el selector y recibe 403 si lo intenta. El cambio es solo por POST con CSRF. Si se desactiva la cuenta `superadmin`, el selector desaparece. Cerrar sesión borra la marca. Cada cambio queda en el log de seguridad.
- **Crear las cuentas** (una vez; repetirlo no duplica nada):
  - `docker compose exec web python manage.py crear_superadmin --proyecto-demo`
  - Pide la contraseña del SuperAdmin (o `--password "..."`). `--proyecto-demo` crea además una obra de ejemplo con las fases estándar, del cliente demo y a cargo del empleado demo, para que las tres vistas tengan algo que mostrar.
- **Nombre configurable** en el `.env`: `SUPERADMIN_USUARIO=superadmin`.
- **Para quitarlo** después de la demostración: desactivar o eliminar las tres cuentas desde "Gestión de Usuarios".

## P14.5g Peticiones como WhatsApp: editar y eliminar mensajes, eliminar el chat solo para mí

- **Menú ⋯ en cada mensaje** (aparece al pasar el mouse; en celular, siempre visible):

  | Opción | Quién | Plazo | Efecto |
  |---|---|---|---|
  | **Editar** | Solo quien lo escribió | 15 minutos desde que lo envió | Ambos lados ven el texto nuevo, marcado "editado". |
  | **Eliminar para todos** | Solo quien lo escribió | 48 horas | El texto se borra de la base de datos. Ambos lados ven "Se eliminó este mensaje" (quien lo eliminó ve "Eliminaste este mensaje"). |
  | **Eliminar para mí** | Cualquiera, cualquier mensaje | Sin plazo | Desaparece solo para esa persona. La otra parte (y el resto del personal) lo sigue viendo. |

  Con la petición **cerrada** no se puede editar ni eliminar para todos (sí eliminar para mí). Los plazos los controla el servidor, no solo la pantalla (`MensajePeticion.EDITAR_MINUTOS` y `ELIMINAR_HORAS`). En el personal, "quien lo escribió" es esa persona: un admin no puede editar el mensaje de un ingeniero.
- **Eliminar chat (solo para mí):** botón "Eliminar chat" en la conversación y papelera en cada fila de la bandeja. La conversación desaparece de la bandeja de quien la elimina, con todo lo conversado hasta ese momento; **la otra parte la sigue viendo completa**. En el personal es por persona: si el ingeniero la elimina, el admin la sigue viendo. Si después llega un mensaje nuevo, la conversación reaparece solo con lo nuevo (como en WhatsApp). Nunca se borra de la base de datos por esto; el borrado real sigue siendo el automático de los 60 días (P14.5e).
- **En vivo:** los cambios (editados y eliminados para todos) llegan al otro lado en la siguiente actualización del chat (cada 4 s), sin recargar.
- **Base de datos** (migración `proyectos/0015_mensajes_editar_eliminar`): en `MensajePeticion`, `editado_en`, `eliminado_en`, `actualizado_en`, `oculto_cliente` y `ocultos_para`; en `Peticion`, `borrada_cliente_hasta`; tabla nueva `PeticionBorrada` (eliminar chat de cada persona del personal).


## P14.7 Archivos

- **Nuevos:** `proyectos/notificaciones.py`, `proyectos/test_notificaciones.py`, `proyectos/test_en_vivo.py`, `templates/correos/aviso.html`, `templates/correos/aviso.txt`, `templates/_en_vivo.html`, `web/migrations/0001_noticia_oculta.py`.
- **Modificados:** `proyectos/apps.py`, `proyectos/tasks.py`, `proyectos/views.py`, `proyectos/urls.py`, `sinergi/settings.py`, `.env.example`, `.env.local.example`, `web/models.py`, `web/noticias.py`, `web/views.py`, `web/urls.py`, `web/tests.py`, `usuarios/views.py`, `templates/usuario_cliente.html`, `templates/usuario_empresa.html`, `templates/usuario_admin.html`, `templates/_mensajes.html`, `templates/pagina_inicio.html`, `templates/peticion_detalle.html`, `proyectos/tests.py`, `sinergi/seguridad.py`, `templates/base_usuarios.html`, `templates/_peticiones.html`, `templates/panel_form.html`, `templates/perfil.html`, `static/css/style_usuarios.css`. `usuarios/views.py`, `templates/solicitud_asignar.html`, `templates/proyecto_control.html`, `templates/_tabla_cuentas.html`, `templates/usuario_empresa.html`. `usuarios/tests.py`, `.env.example`, `.env.local.example`. `usuarios/apps.py`, `usuarios/urls.py`, `templates/_header_portal.html`, `proyectos/models.py`, `proyectos/admin.py`, `proyectos/notificaciones.py`. **Migración:** `proyectos/migrations/0015_mensajes_editar_eliminar.py`. **Nuevos:** `usuarios/superadmin.py`, `usuarios/management/commands/crear_superadmin.py`, `sinergi/contexto.py`, `templates/_ventana.html`, `templates/ventana_cerrar.html`, `templates/_inicio.html`.

---
---

# Parte 15 — Activación de cuentas por enlace, descargas múltiples y en ZIP, y resumen 2x2

**Fecha:** 30-11-2026
**Motivo:** cerrar tres pendientes del alcance: el link de activación de cuentas (Definición 2.1, paso 4), las descargas de documentos y el dashboard simple.
**Verificación (Docker, PostgreSQL):**
- **158/158 tests** aprobados, 16 de ellos nuevos: `usuarios/test_activacion.py` (8), `proyectos/test_descargas.py` (7) y `test_cuenta_con_contrasena_recibe_bienvenida`.
- ZIP probado con el `celery-worker` y el Redis reales: con archivo, el ZIP sale con el documento; sin archivos físicos, responde "no disponible" en vez de entregar un ZIP vacío. Los archivos de prueba se borraron.
- Recorrido de solo lectura con los datos reales: 10 cuentas activas × 3 pestañas, todas 200.
- `makemigrations --check`: sin cambios. **No hay migraciones nuevas.**

## P15.1 Link de activación de cuentas

**Antes:** el admin creaba la cuenta escribiendo una contraseña y se la entregaba al cliente por otro medio.

**Ahora** nadie recibe una contraseña puesta por otro:

```
Solicitud web de un cliente nuevo ──► el admin crea la cuenta (usuario + correo, SIN contraseña)
                                         │   queda "Pendiente de activación"; mientras tanto registra
                                         │   el proyecto y la empresa como siempre
                                         ▼
                      correo automático (Celery) con el enlace "Crear mi contraseña"
                                         │
                                         ▼
     /usuarios/activar/... : ve su nombre de usuario y crea su contraseña ──► cuenta activa ──► login
```

- **Aplica a clientes y a personal** (empleados y admins) creados desde el panel: desde "Asignar cliente" de una solicitud web y desde "Gestión de Usuarios". Las cuentas creadas por el superusuario en Django Admin siguen con contraseña y reciben la bienvenida de antes.
- **Formularios:** se quitaron los campos de contraseña del alta. El **correo pasa a ser obligatorio**, porque ahí llega el enlace.
- **El enlace** (`usuarios/activacion.py`):
  - va firmado con `SECRET_KEY` (el generador de tokens de Django): no se puede inventar ni modificar;
  - **vence en 48 horas** (`PASSWORD_RESET_TIMEOUT`);
  - **sirve una sola vez**: la firma incluye el hash de la contraseña, así que al crearla deja de valer;
  - también deja de valer si el admin reenvía otro o cambia el correo de la cuenta;
  - lleva la tabla (`cliente` o `personal`): el enlace de un cliente no sirve para un empleado con el mismo id.
- **Al activar:** la contraseña se valida con las reglas de siempre (10 caracteres o más, no común) y se guarda con Argon2id. El correo queda **verificado**, porque la persona abrió el enlace que llegó a ese correo. Queda en el Registro de Actividad ("Cuenta activada").
- **Sin activar no se puede entrar:** la cuenta tiene una contraseña aleatoria inutilizable.
- **Gestión de Usuarios:** las cuentas sin activar muestran **"Pendiente de activación"** y el botón **"Reenviar enlace"**, que manda uno nuevo e invalida el anterior. Las cuentas vinculadas del SuperAdmin de demostración no cuentan como pendientes.
- **No hay columna nueva:** "pendiente" se deduce de la contraseña inutilizable (`Perfil.pendiente_activacion`).
- Los textos del sitio público que ya mencionaban el enlace de activación (login, Contacto y centro de ayuda) quedan coherentes con lo implementado.

## P15.2 Descargas de documentos

En la pestaña de documentos de los tres paneles (cliente, empleado y admin), cada obra tiene ahora una barra con:

| Forma | Cómo |
|---|---|
| **Un documento** | Botón "Descargar" de siempre, en su formato original. |
| **Varios seleccionados** | Casilla en cada documento (y "Seleccionar todos") → **"Descargar seleccionados (N)"**: cada archivo se baja por separado, como en Drive. El navegador puede preguntar una vez si permite descargas múltiples. |
| **Todo en un ZIP** | **"Descargar todo (ZIP)"**: lo arma `celery-worker` en segundo plano. La página espera sin recargarse y la descarga comienza sola al estar listo. |

- **PDF descartado** por decisión del usuario: convertir Word o Excel exigía instalar LibreOffice en la imagen (+300-400 MB) y los DWG no se pueden convertir con herramientas gratuitas. Si los clientes lo piden, se implementa después.
- **ZIP:**
  - mismo permiso que la descarga individual (cliente dueño, empleado a cargo o admin);
  - **solo quien lo pidió** puede bajarlo (la clave incluye la tabla del usuario);
  - los nombres son los mismos de la descarga individual; si dos se repiten, el segundo queda como "nombre (2).ext";
  - si un documento no tiene su archivo físico, se omite; si ninguno lo tiene, avisa en vez de entregar un ZIP vacío;
  - se guarda en `media/descargas_zip/` y la tarea horaria `limpiar_zips` (Celery Beat, minuto 20 de cada hora) borra los de más de una hora;
  - esa carpeta está en `.gitignore` y fuera de los respaldos (`scripts/respaldo.sh`).

## P15.3 Resumen 2x2 en la pestaña Inicio

- El bloque "Resumen" de Inicio (los tres paneles) pasa a ser un cuadro **2x2: Total · Completados · En curso · Pendientes**.
- **Regla** (las tres categorías suman el total):
  - **Completados:** estado Finalizado.
  - **En curso:** En Curso con avance mayor a 0 %.
  - **Pendientes:** sin iniciar (En Curso con 0 %) o Pausado.
- Cada rol ve sus obras: el cliente las suyas, el empleado las asignadas y el admin todas las activas.
- Se actualiza solo con el estado en vivo (P14.2). "Mensajes sin leer" sigue debajo.

## P15.4 Corrección en los tests

- `AntivirusTests` guardaba su PDF de prueba en la carpeta `media/` real, uno por cada corrida de la suite. Ahora usa una carpeta temporal. Se borraron los 4 restos de prueba (`%PDF-1.4 plano`) de las corridas del 30-11-2026; ningún documento real se tocó.

## P15.5 Decisiones sobre los demás pendientes

| Tema | Decisión |
|---|---|
| Migración de datos históricos | La hará a mano Sinergi (o el equipo) cuando tenga la plataforma, subiendo sus proyectos. Sin desarrollo. |
| Tailwind compilado | Se mantiene el CDN, como funciona hoy. |
| Despliegue en producción | Cuando exista el hosting. |
| Inventario e inglés | Condicionales: fuera de esta etapa. |

## P15.6 Archivos

- **Nuevos:** `usuarios/activacion.py`, `templates/activar_cuenta.html`, `templates/_descargas.html`, `usuarios/test_activacion.py`, `proyectos/test_descargas.py`.
- **Modificados:**

  | Grupo | Archivos |
  |---|---|
  | Usuarios | `usuarios/forms.py` (`AltaSinContrasenaMixin`), `usuarios/models.py` (`pendiente_activacion`), `usuarios/views.py` (`reenviar_activacion`, `_resumen_obras`), `usuarios/urls.py`, `usuarios/tests.py` |
  | Proyectos | `proyectos/notificaciones.py` (correo con el enlace, `avisar_cuenta`), `proyectos/views.py` (`preparar_zip`, `descargar_zip`), `proyectos/tasks.py` (`preparar_zip`, `limpiar_zips`), `proyectos/models.py` (`Documento.nombre_descarga`), `proyectos/urls.py`, `proyectos/tests.py`, `proyectos/test_notificaciones.py` |
  | Configuración | `sinergi/settings.py` (`PASSWORD_RESET_TIMEOUT`, tarea `limpiar-zips`), `scripts/respaldo.sh`, `.gitignore` |
  | Plantillas | `_tabla_cuentas.html`, `solicitud_asignar.html`, `_inicio.html`, `_portal_responsivo.html`, `usuario_cliente.html`, `usuario_empresa.html`, `usuario_admin.html` |

- **Para quienes usan Docker:** basta con `docker compose up` (no cambió `requirements.txt`). Hay que reiniciar `celery-worker` y `celery-beat` para que tomen las tareas nuevas: `docker compose restart celery-worker celery-beat`.

---
---

# Parte 16 — Auditoría de código: limpieza, unificación, rendimiento y comentarios

**Fecha:** 30-11-2026 y 01-12-2026
**Rama:** `auditoria-codigo` (un commit por etapa; se fusiona a `main` cuando el equipo lo apruebe).
**Informe completo:** `auditoria_codigo.md`, en esta misma carpeta. Contiene los hallazgos, la evidencia, lo que se descartó y las preguntas del usuario con sus respuestas.
**Restricción:** no se podía romper ninguna función ni cambiar ningún aspecto visual.

**Verificación después de cada etapa:**
- **Tests en Docker (PostgreSQL):** la línea base era 158 OK; al final son 162 OK (se agregan 4 tests de rendimiento).
- **HTML por pantalla y rol:** 132 pantallas (visitante, cliente, empleado, administrador y SuperAdmin) comparadas contra la etapa anterior. Solo cambia lo que se quiso cambiar.
- **Capturas en Microsoft Edge:** escritorio (1440 px) y celular (390 px), 98 por etapa, con "reducir movimiento" para que se puedan comparar píxel a píxel. Resultado: 98 de 98 iguales en todas las etapas.
- **Comportamiento en Edge:** 162 comprobaciones sin fallas: header que se achica, aparición al hacer scroll, menú móvil, modal del portal, etapas de Servicios, "Mostrar más" del catálogo, validación del contacto, frases y carrusel de inicio, cada pestaña de los paneles, `?tab=` y selección de obra.
- **Datos:** no se tocaron migraciones ni la estructura de la base.

## P16.1 Etapa 1: limpieza de lo que no se usa (`8255359`)

| Se eliminó | Por qué |
|---|---|
| `templates/login.html` y su CSS `.btn-rojo` | Plantilla huérfana: el login es el modal del sitio público y ninguna vista la usaba |
| Subida de documentos del cliente desactivada: 4 bloques comentados, el JS `openReplaceModal`/`closeReplaceModal`, `DocumentoClienteForm` y su import | Estaba apagada "hasta nuevo aviso"; queda guardada en git si se reactiva |
| `superadmin.cuenta_principal()`, alias `ClienteNuevoForm`, `Proyecto.ESPECIALIDADES`, parámetro `countdown` de `_encolar` | Sin ningún uso (verificado con búsquedas en todo el proyecto) |
| Widgets y rama CLIENTE de `DocumentoForm` | El formulario no se dibuja (la plantilla tiene sus propios inputs) y el cliente no sube documentos |
| `web/admin.py` | Archivo vacío |
| `default_auto_field` en las 4 apps | Repetía el valor de settings (no genera migraciones) |
| CSS sin uso: `.no-scrollbar`, `.stages .track`, `.chat-ch-selected`, variables `--color-*` | Ninguna plantilla ni JS los usaba |
| `restart` repetido de los workers en `docker-compose.prod.yml` | Ya venía del compose base |

## P16.2 Etapa 2: rendimiento sin cambios visibles (`2004512`)

| Cambio | Efecto |
|---|---|
| Firmas en vivo (`/proyectos/en-vivo/`, cada 3 s) con una subconsulta por relación | Antes unía bitácora y documentos a la vez y multiplicaba las filas (con 100 obras, unas 200.000 filas por consulta). Devuelve la misma huella |
| Conexiones persistentes a PostgreSQL (`CONN_MAX_AGE=60`, con chequeo de salud) | Cada consulta del polling ya no abre una conexión nueva (~13 ms menos) |
| Sesiones `cached_db` cuando hay Redis | Una consulta menos en cada poll |
| Panel del cliente sin N+1 (`select_related` de cliente y empresa) | De 12 consultas a un número fijo que no crece con las obras |
| Totales del admin calculados sobre la lista ya recorrida | 2 consultas menos |
| El chat deja de consultar con la pestaña oculta | 0 consultas desde pestañas de fondo; al volver se actualiza al instante |
| Inicio: la 1ª diapositiva del carrusel ya no tiene prioridad alta; preconnect a `fonts.gstatic.com` en los paneles | La imagen principal carga antes |
| `RegistroActividad` guarda la IP real también detrás de Caddy | Auditoría correcta en producción |

## P16.3 Etapa 3: código repetido unificado (`a968a1e`)

| Antes | Ahora |
|---|---|
| Script de header, aparición al hacer scroll, menú móvil y modal del portal copiado en las 5 páginas públicas | Una sola copia en `base_paginas.html` |
| Franja "¡Contáctanos!" idéntica en Nosotros, Servicios y Proyectos | `_banner_contacto.html` |
| `switchTab`/`switchAdminTab`, `selectProjectCard`/`selectEmployeeProject` y la pestaña inicial, una copia por panel | `switchTab`, `selectProject` y `?tab=` una vez en `_portal_responsivo.html` |
| Bucle de estilos de formularios ×4, selector de fecha ×6, validación de 20 caracteres ×2 | `_estilizar`, `_fecha` y `_descripcion_minima` en `proyectos/forms.py` |
| 13 redirecciones `redirect(f"{reverse('dashboard')}?tab=…")` | Helper `a_pestana(tab)` |
| Validación repetida en editar y eliminar mensaje | `_no_modificable()`, con los mismos mensajes |
| `diagrama_proyecto` con su propia regla de visibilidad | Usa `proyectos_visibles` |
| La bandeja de peticiones se armaba en cada rama del panel | Se arma una sola vez |

## P16.4 Etapa 4: puntos de mayor riesgo (`f6a2e95`)

| Cambio | Detalle |
|---|---|
| `base_panel.html` | `<head>`, header, menú lateral, contenido y parciales finales comunes a los 3 paneles. El HTML resultante es idéntico byte a byte |
| `_fila_documento.html` | Fila de documento única, con los textos y acciones de cada rol |
| Refresco en vivo del admin más liviano | Con la cabecera `X-En-Vivo` no se consulta lo que solo usan pestañas sin zonas en vivo: de 15 a 5 consultas por refresco, con zonas idénticas al panel completo |
| Marca de leído del chat | Solo escribe si el otro lado mandó algo nuevo (antes: un UPDATE cada 4 s por chat abierto). "Leído ✓" y no leídas dan lo mismo |
| Gunicorn con hilos (producción) | `--worker-class gthread --threads 4`: 12 peticiones simultáneas en vez de 3; una pregunta al chatbot o una descarga ya no bloquean el sitio. Probado con 28 peticiones concurrentes |
| Celery | `CELERY_TASK_IGNORE_RESULT`: ninguna tarea devuelve un resultado que se lea (se quita `CELERY_RESULT_BACKEND`) |
| `style.css` | Versión automática por fecha de modificación (antes `?v=5` a mano) |
| Imagen principal de inicio | `srcset`: en escritorio sigue la misma imagen y en celular baja una más liviana |
| Test nuevo `proyectos/test_rendimiento.py` | Firmas iguales al conteo a mano, panel del cliente que no crece con las obras, refresco en vivo con menos consultas y marca de leído condicional |

## P16.5 Etapa 5: comentarios (`0dd9a67` y `c75276b`)

- Los 267 comentarios `<!-- -->` de las plantillas pasaron a comentarios de Django: `{# #}` (254) o `{% comment %}` (13 de varias líneas). Ya no se envían al navegador ni se ven con "Ver código fuente".
- Se agregaron comentarios breves (qué es y qué hace, en una línea) en todo el código: 48 archivos Python (356 líneas: una línea en cada módulo, clase, función y método que no tenía comentario; en los tests, módulo, clases y auxiliares), 46 plantillas y el correo de texto (358 comentarios `{# #}` por sección, include, formulario y función JS) y los 2 CSS (36 comentarios `/* */`). Las migraciones no se tocaron.
- Se verificó que el código Python, sin contar los comentarios, es idéntico (comparación del árbol sintáctico), que el CSS es idéntico sin comentarios y que el HTML de las 132 pantallas no cambia.

## P16.6 Lo que no se aplicó y por qué

| Tema | Motivo |
|---|---|
| Tailwind compilado | El usuario decidió mantener el CDN (Parte 15). Es el mayor bloqueo de carga: 126 KB comprimidos de JS que compila en el navegador |
| Foto de Unsplash `photo-1541888946425` caída (404) | Las portadas de Contacto y Servicios y una diapositiva no la muestran. Reemplazarla cambia lo visual: lo decide el usuario |
| Quitar Django REST Framework | `/api/noticias/` muestra la API navegable de DRF (una función visible) y el DAS lo nombra |
| Quitar `MensajePeticion.interno` (notas internas antiguas) | Exige una migración que podría borrar datos de otras bases: no se toca la estructura de la base |
| Portada (hero) de las subpáginas como pieza con parámetros | Necesitaría 8 parámetros y se leería peor que el original |
| Catálogo de proyectos en Python (`PROYECTOS_HISTORICOS`) | Decisión de contenido |
| `LOGIN_URL` directo, Manifest de estáticos con caché larga, `--concurrency` de Celery | Corresponden al despliegue en producción, que se hará cuando exista el hosting |
| Validación de firma y tamaño al subir documentos desde Django Admin | Es un tema de seguridad que afecta solo al superusuario; queda anotado en el informe |

## P16.7 Resumen de cifras

| | Antes | Después |
|---|---|---|
| Plantillas | 47 | 49 (−1 huérfana, +3 piezas compartidas) |
| Líneas de código (etapas 1 a 4, sin contar comentarios) | | **−438** (+453 / −891 en 36 archivos): plantillas −467, Python −17, CSS −27, configuración −3; test nuevo +76 |
| Consultas del panel del cliente con 5 obras | 18 | 10 |
| Consultas del refresco en vivo del admin | 15 | 5 |
| UPDATE del chat abierto | 1 cada 4 s | solo con mensajes nuevos |
| Tests | 158 | 162 |

## P16.8 Herramientas de verificación

Los scripts de comparación (HTML por rol, capturas, comportamiento y comparación del árbol sintáctico) quedaron en el scratchpad de la sesión: no son parte del proyecto. Las sesiones de prueba que usaron las capturas se borraron al terminar.

---
---
