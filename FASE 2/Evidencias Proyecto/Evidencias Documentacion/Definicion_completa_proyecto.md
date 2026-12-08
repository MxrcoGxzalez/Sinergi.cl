# Definición Completa del Proyecto — Plataforma Web Integral Sinergi

> **Propósito de este documento:** consolidar en un solo archivo toda la información funcional, técnica, arquitectónica y de gestión del proyecto, tal como está definida, para que cualquier persona o IA que lo lea tenga contexto completo sin necesidad de revisar documentos separados. Es un documento de **consolidación**, no reemplaza los documentos formales del proyecto (Acta de Constitución, DAS, Documento de Requerimientos, Product Backlog, Historias de Usuario, etc.), que siguen siendo la fuente oficial para efectos de entrega académica. Los cambios realizados durante el desarrollo se registran en la **Matriz de Control de Cambio**.
>
> **Versión:** 5 — 3 de diciembre de 2026.
>
> Estado: versión final. Todo el alcance comprometido está implementado y verificado con pruebas automáticas. Lo que queda fuera de esta versión se indica como **funcionalidad futura** o **condicional** (sección 10).

---

## 0. Contexto general del proyecto

- **Empresa:** Sinergi, empresa de ingeniería que ejecuta proyectos encargados por otras empresas (ingeniería eléctrica y corrientes débiles, protección contra incendios, climatización y ventilación mecánica, seguridad electrónica, sanitaria y agua potable, technical due diligence y coordinación multidisciplinaria, entre otros).
- **Qué se está construyendo:** migración del sitio actual de Sinergi (landing simple de presentación y contacto) hacia una **plataforma web integral** con sitio público, portal de clientes y panel de administración/empresa, enfocada en dar seguimiento **casi en tiempo real** a los proyectos (obras) de los clientes.
- **Naturaleza académica del proyecto:** es un **Proyecto de Título (APT)** de Duoc UC (Ingeniería Informática, Sede Melipilla; docente Juan Hernandez Aliaga), desarrollado bajo **metodología ágil Scrum** y siguiendo el **estándar de PMO (Project Management Office)**, usando como guía las plantillas de **pmoinformatica.com**.
- **Equipo:** proyecto grupal de **3 integrantes** (Bruno Zuñiga, Marco Gonzalez y Simon Benavente; Marco Gonzalez cumple además los roles de Product Owner y Scrum Master), que comparten un mismo repositorio de GitHub (`https://github.com/MxrcoGxzalez/Sinergi.cl`). El sistema vive en la ruta `FASE 2/Evidencias Proyecto/Evidencias Sistema`.
- **Duración:** 18 semanas. Fase 1 (semanas 1-4): definición del proyecto. Fase 2 (semanas 5-16): desarrollo en 6 Sprints de 2 semanas. Fase 3 (semanas 17-18): informe final y defensa.
- **Historias de usuario:** se documentan con formato de código `SNG-EPxx-xx`; los requerimientos con `RF-xx` / `RNF-xx` y los casos de uso con `CU-xx`.
- **Regla de diseño transversal, no negociable:** **no existe autoregistro de usuarios en ninguna parte del sistema.** El acceso siempre se origina desde un contacto real entre el cliente y Sinergi, y es el administrador quien crea la cuenta. Esta decisión es intencional y atraviesa todo el diseño de seguridad.

---

## 1. Roles de usuario

Los usuarios se guardan en **dos tablas separadas**: la del **personal de Sinergi** (administradores y empleados, con restricción de rol en la base de datos) y la de **clientes** (sin permisos de staff, por lo que un cliente nunca puede convertirse en administrador por error). Existe un **login único** para ambas tablas y el **nombre de usuario es único entre ellas**.

| Rol | Permisos |
|---|---|
| **Visitante** (sin cuenta) | Navegar el sitio público, ver el portafolio y las noticias, enviar una solicitud de proyecto desde el formulario de contacto y usar el centro de ayuda (preguntas frecuentes). |
| **Cliente** | Iniciar sesión (sin autoregistro). Solicitar nuevos proyectos desde su portal y ver el estado de sus solicitudes. Ver la ficha, las fases y subfases, la bitácora y el diagrama de cada uno de sus proyectos (siempre separados entre sí). Descargar los documentos de sus proyectos. Abrir y responder peticiones (chat) con Sinergi, editar o eliminar sus mensajes y cerrarlas. Usar el asistente IA del portal sobre sus propios proyectos. Gestionar "Mi perfil" (foto, verificación de correo, 2FA opcional); el cambio de contraseña lo solicita al administrador mediante una petición de tipo "Cuenta". **No sube documentos** (la gestión documental la realiza el personal). |
| **Empleado** (ingeniero de Sinergi) | Registrar proyectos (queda asignado como encargado y no puede reasignarlos) y editarlos. Gestionar fases y subfases de sus obras ("Control de Obra"). Subir, observar y eliminar documentos de sus proyectos. Responder peticiones de sus obras (con la opción de enviar la respuesta también por correo al cliente) y cambiar su estado. Marcar proyectos como finalizados y publicarlos en el portafolio. Gestionar "Mi perfil" (incluido el cambio de su propia contraseña). 2FA opcional, indicado como **muy recomendable**. |
| **Administrador** (admin de la página) | Todas las funciones del empleado sobre **todos** los proyectos. Además: crear, editar, desactivar, reactivar y eliminar usuarios (único rol con este permiso), gestionar empresas mandantes, revisar solicitudes de proyecto (aprobar, rechazar, archivar), archivar/restaurar/eliminar definitivamente proyectos y solicitudes, ocultar noticias del feed público, consultar el Registro de Actividad y el resumen de métricas. 2FA opcional, indicado como **muy recomendable**. **No accede a Django Admin.** |
| **Superusuario Django** (equipo técnico) | Único con acceso a Django Admin, en una ruta configurable (`ADMIN_URL`). Es un rol técnico de mantenimiento, separado del administrador de la página. |

---

## 2. Flujo de trabajo completo (proceso central del sistema)

### 2.1 Paso a paso funcional

1. **Contacto inicial / solicitud de proyecto:** el cliente contacta a Sinergi por canales tradicionales (teléfono, WhatsApp, correo, redes sociales, referidos) o mediante el **formulario de contacto del sitio público**, que crea una **Solicitud de Proyecto** con origen *web* (contacto, empresa, teléfono, especialidad y descripción) en estado **Pendiente**. El formulario **nunca crea una cuenta** y está protegido por **antispam en 5 capas** (campo oculto *honeypot*, trampa de tiempo firmada de 3 s a 24 h, reglas de contenido, control de duplicados de 24 h y límite por IP de 3 envíos por hora y 10 por día).
   - Un **cliente con cuenta** también puede solicitar nuevos proyectos desde su portal ("+ Solicitar Nuevo Proyecto"), con origen *portal*: nombre de la obra, especialidad, ubicación, sucursal, fecha tentativa y descripción; sus datos de contacto se completan desde la cuenta. Máximo 5 solicitudes pendientes por cliente.

2. **Revisión de la solicitud (por el administrador):** el administrador ve cada solicitud con su origen. Una solicitud *web* se aprueba **asignando un cliente** (existente o creando uno nuevo) y luego se registra el proyecto con el formulario precargado; una solicitud *portal* se aprueba **creando el proyecto directamente**. También puede **rechazarla** con una nota de revisión o **archivarla** (spam o duplicada).

3. **Creación de cuenta (por el administrador):** el administrador crea la cuenta del cliente (nombre de usuario, nombre, **correo obligatorio** y **empresa mandante**, obligatoria para clientes) o del personal (con el rol de administrador o empleado), **sin contraseña**. Solo el administrador crea o elimina usuarios; un cliente con proyectos no se elimina, se desactiva.

4. **Entrega de acceso — link de activación:**
   1. El nuevo usuario se guarda en estado **"Pendiente de activación"** (con una contraseña aleatoria inutilizable: no puede iniciar sesión).
   2. Al guardarse la cuenta se encola una tarea en **Celery** (con **Redis** como broker), sin bloquear al administrador.
   3. El worker envía por SMTP (**Brevo** en producción) un correo con el enlace **"Crear mi contraseña"**: firmado, **de un solo uso** y con **vencimiento de 48 horas**. Nunca se envía una contraseña.
   4. El usuario ve su nombre de usuario, crea su contraseña (con la política de siempre: 10 caracteres o más, no común) y la cuenta queda **activa**, con el correo **verificado**. Queda constancia en el Registro de Actividad.
   5. En "Gestión de Usuarios" las cuentas sin activar muestran "Pendiente de activación" y el botón **"Reenviar enlace"**, que envía uno nuevo e invalida el anterior. El enlace también deja de valer si cambia el correo de la cuenta.

5. **Ingreso:** el usuario inicia sesión con su nombre de usuario y contraseña en el formulario único del portal. Si tiene **2FA activado**, la sesión no se abre hasta que ingresa el código de 6 dígitos de su app. No existe la opción "registrarse".

6. **Registro del proyecto (por el personal):** el empleado o el administrador registra el proyecto con nombre, descripción, especialidad, ubicación, sucursal (opcional), cliente, fecha de inicio y término estimado. La **empresa mandante** se toma del cliente y queda fija en el proyecto. El empleado que lo registra queda como **encargado**. Los proyectos creados en los últimos 7 días muestran la insignia **"NUEVO"**.

7. **Desglose en fases ("Control de Obra"):** el empleado a cargo o el administrador arma las **fases** del proyecto y sus **subfases** (nombre, descripción visible para el cliente, fechas planificadas o fecha límite y estado Pendiente / En curso / Completada). Puede cargar **4 fases estándar** (Levantamiento de requerimientos; Diseño e ingeniería; Ejecución y supervisión; Cierre y entrega). Las fases quedan en el orden en que se crean.

8. **Avance automático:** el avance del proyecto **no se ingresa a mano**: es el promedio del avance de sus fases (una fase con subfases avanza según el % de subfases completadas; sin subfases, 100 % si está completada y 0 % si no). Sin fases el avance es 0 % y un proyecto Finalizado queda en 100 %. Cada cambio de fases, subfases o estado queda en la **bitácora** que ve el cliente.

9. **Seguimiento del cliente:** el cliente ve, por cada proyecto y por separado, la **ficha de la obra**, sus fases y subfases con estado, avance y fechas, las últimas 5 entradas de la bitácora y el **diagrama del proyecto**, que puede imprimir o guardar como PDF.

10. **Comunicación bidireccional — peticiones:** cliente y personal se comunican mediante **peticiones** (consulta, solicitud de cambio, documento, coordinación de visita, reclamo, cuenta/cambio de contraseña u otro), asociadas o no a una obra. Estados: **Abierta → En proceso → Cerrada**. Cualquiera de los lados puede cerrarlas; solo el personal las reabre. Los mensajes muestran la marca "Enviado / Leído ✓"; al responder, el personal puede marcar **"Enviar por correo electrónico"** para que el mensaje le llegue también al correo del cliente. Quien escribe un mensaje puede **editarlo durante 15 minutos** (queda marcado "editado") o **eliminarlo para todos durante 48 horas**; cualquiera puede eliminar un mensaje o el chat completo **solo para sí mismo**. Una petición con **más de 60 días sin actividad** se elimina automáticamente con sus mensajes (tarea diaria, con constancia en el Registro de Actividad). Las conversaciones se abren en una **ventana lateral** sobre el panel. Cuando el personal **observa un documento**, se crea una petición tipo documento con el nombre del documento y el motivo.

11. **Gestión documental:** el personal sube los documentos del proyecto (validados y analizados con antivirus) y el cliente los **descarga** en su formato original: uno a uno, **varios seleccionados** (cada archivo por separado) o **todos en un ZIP** que arma Celery en segundo plano; la descarga comienza sola al estar listo, solo la puede bajar quien la pidió y el ZIP se elimina después de una hora.

12. **Finalización y portafolio:** el empleado a cargo o el administrador marca el proyecto como **Finalizado** y puede publicarlo en el **portafolio del sitio público**, con dos textos públicos obligatorios (**Cliente** y **Alcance**) y su especialidad. Nunca se publican documentos, contactos, ubicación ni avance.

13. **Archivado:** el administrador puede **archivar** proyectos y solicitudes (dejan de verse para el cliente y el empleado), **restaurarlos** o **eliminarlos definitivamente** escribiendo su código (por ejemplo `SNG-12`). Lo archivado se elimina automáticamente a los **60 días** (valor configurable). Toda acción queda en el **Registro de Actividad**.

### Reglas transversales del flujo

- **Multiproyecto por cliente:** un cliente puede tener varios proyectos, siempre mostrados separados entre sí.
- **Aislamiento:** cada consulta se filtra por rol y dueño; un acceso indebido responde **404** (sin revelar que el recurso existe).
- **Un encargado por proyecto** en esta versión.
- **Estados del proyecto:** En Curso / Pausado / Finalizado. **Estados de la solicitud:** Pendiente / Aprobada / Rechazada. **Estados de la petición:** Abierta / En proceso / Cerrada. **Estados de fase y subfase:** Pendiente / En curso / Completada.

### 2.2 Actualización de estado — polling (no WebSockets)

No se implementa tiempo real estricto. La acción se guarda de inmediato en la base de datos y la interfaz se actualiza mediante **polling** (JavaScript vanilla + endpoints Django/DRF, vía `fetch()` periódico):

| Función | Frecuencia |
|---|---|
| Conversación de una petición (chat) | cada 4 segundos, sin recargar; si el otro lado cierra o reabre, la página se recarga sola |
| Aviso de mensajes nuevos en el menú del panel | cada 30 segundos |
| Estado de los proyectos en los paneles del cliente, del empleado y del administrador (ficha, fases, bitácora, documentos, resumen) | cada 3 segundos: se consulta una "huella" liviana por proyecto y, si cambió, se reemplazan solo las zonas afectadas, sin perder la pestaña, el proyecto seleccionado ni los formularios a medio llenar |

Ninguna consulta se hace con la pestaña oculta. Las frecuencias se pueden ajustar según el volumen real de uso.

### 2.3 Notificaciones automáticas por correo

Los cambios relevantes disparan, además de reflejarse en la interfaz, un correo automático vía `django signal → tarea Celery → SMTP` (**Brevo** en producción). La señal encola la tarea al confirmarse la transacción; el correo nunca se envía desde la petición web.

| Evento | Destinatario |
|---|---|
| Cuenta creada | La persona de la cuenta: enlace de activación (o bienvenida, si la creó el superusuario con contraseña). Nunca una contraseña. |
| Petición nueva abierta por el cliente | El ingeniero a cargo de la obra (o los administradores, si no hay). |
| Petición nueva abierta por Sinergi | El cliente. |
| Respuesta con "Enviar por correo electrónico" marcado | El cliente, con el mensaje completo y el enlace a la conversación. |
| Avance de la obra (proyecto registrado, cambio de estado, fases y subfases) | El cliente dueño del proyecto, en un solo correo que agrupa los cambios de 5 minutos. |

Si el SMTP falla, la tarea reintenta a los 1, 2 y 4 minutos; si Celery o Redis no responden, la acción del usuario no falla y queda en el log. Los correos van en texto y HTML, uno por destinatario. El mismo SMTP envía la **verificación del correo** desde "Mi perfil" (enlace con vencimiento de 48 horas).

---

## 3. Módulos del sistema

### MÓDULO 1 — Sitio público (landing/corporativo)

- Páginas: Inicio, Quiénes Somos, Nuestros Servicios, Nuestros Clientes (portafolio), Noticias y Contacto, con los **colores corporativos del sitio original sinergi.cl**, logo real de Sinergi, diseño responsive y accesible (respeta "reducir movimiento").
- Home institucional: quiénes son, objetivo, misión, visión, trayectoria y ventajas; áreas de especialización.
- **Portafolio / catálogo de proyectos:** catálogo histórico de Sinergi más los proyectos finalizados publicados desde el panel (con la etiqueta "Finalizado recientemente"), con filtro por especialidad, buscador y botones **"Mostrar más" / "Mostrar menos"** (de 8 en 8).
- **Noticias y normativa automáticas:** desde fuentes oficiales — **Ley Chile** (Biblioteca del Congreso Nacional, últimas leyes filtradas por temas que afectan a los proyectos), **SEC** (Superintendencia de Electricidad y Combustibles, por RSS) y, como fuentes internacionales, **NFPA** (artículos de su blog y del NFPA Journal), **Consulting-Specifying Engineer (CSE)** y **CIBSE Journal** (artículos de climatización y sanitaria), con títulos traducidos al español por el proveedor de IA. Un **filtro automático por las especialidades de Sinergi** selecciona las noticias y el administrador puede **ocultar o volver a mostrar** cualquiera desde la pestaña "Noticias" de su panel. La tarea Celery `actualizar_noticias` corre a las **00, 06, 12 y 18 horas** (Celery Beat) y guarda las noticias en caché (Redis); la portada solo lee la caché y, si las fuentes fallan, se mantiene lo último disponible. Se muestran 3 en portada y el resto con "Ver más noticias"; cada noticia enlaza a la fuente original.
- Presencia de Instagram integrada al diseño e ícono de LinkedIn en el footer.
- Formulario de contacto que genera una solicitud de proyecto (ver 2.1, paso 1).
- **Centro de ayuda:** burbuja de **preguntas frecuentes sin IA**, con buscador que ignora tildes, presente en todas las páginas públicas (se descartó la IA en el sitio público por el costo de tokens).

### MÓDULO 2 — Portal de clientes

- Pestaña **"Inicio"** (la que abre por defecto): saludo, tarjeta de perfil, proyectos con avance y estado, resumen de obras (Total, Completados, En curso y Pendientes), mensajes sin leer y accesos rápidos.
- Login único (sin autoregistro) con 2FA opcional; acceso inicial mediante el link de activación.
- Solicitud de nuevos proyectos y pestaña "Mis Solicitudes" con su estado y el proyecto creado.
- "Mis Proyectos": ficha de cada obra, fases y subfases, bitácora (últimas 5 entradas) y "Ver Diagrama del Proyecto" (imprimible / guardar PDF).
- Multiproyecto por cliente, siempre separados entre sí.
- Descarga protegida de documentos en formato original: individual, varios seleccionados o todos en un ZIP.
- Peticiones (chat) bidireccionales con Sinergi, con edición y eliminación de mensajes.
- Asistente IA del portal, aislado por cliente (ver Módulo 4).
- "Mi perfil": foto, verificación de correo y 2FA.
- Notificaciones por correo ante cambios relevantes.
- Actualización automática del estado de sus obras (cada 3 segundos).

### MÓDULO 3 — Panel de administración / empresa

- **Pestaña "Inicio"** en los paneles del empleado y del administrador, igual a la del cliente (el administrador ve todas las obras activas).
- **Panel del empleado:** proyectos asignados, registro de proyectos, subida y observación de documentos, peticiones de sus obras y "Control de Obra" (fases, subfases, avance calculado y diagrama).
- **Panel del administrador**, organizado en pestañas: solicitudes de proyecto, supervisión de proyectos (con acceso al Control de Obra de cualquier proyecto), auditoría documental (descargar, observar y eliminar documentos), peticiones (bandeja en tarjetas por obra, con "Consultas generales" para las que no tienen obra), gestión de usuarios (tres listas: Administradores, Empleados y Clientes, con el estado "Pendiente de activación" y "Reenviar enlace"), empresas, archivados, noticias (ocultar o mostrar) y Registro de Actividad (últimos 150 eventos). Los formularios del panel (usuarios, empresas, solicitudes, fases y subfases) se abren en **ventanas sobrepuestas**, sin salir de él.
- Finalización de proyectos y publicación en el portafolio.
- **Métricas:** tarjetas de clientes activos, proyectos activos y total histórico, y el resumen 2x2 de la pestaña Inicio (**Total · Completados · En curso · Pendientes**, donde En curso es En Curso con avance mayor a 0 % y Pendientes es sin iniciar o Pausado), actualizado en vivo. Sin información financiera/contable, descartada por temas legales y de complejidad.
- **Carga de proyectos históricos:** Sinergi registra sus proyectos anteriores desde el panel, con el registro de proyectos y la gestión documental; el catálogo histórico de Sinergi ya se muestra en el sitio público.
- **Cuenta SuperAdmin de demostración:** una sesión con un selector "Vista: Admin | Empleado | Cliente" para presentar el sistema completo sin cerrar sesión. Son tres cuentas reales (solo la principal tiene contraseña) que se crean con el comando `crear_superadmin` y se pueden desactivar después de la demostración.

### MÓDULO 4 — Inteligencia Artificial

- **Asistente IA del portal de clientes:** burbuja de chat que responde sobre Sinergi y sobre los proyectos, solicitudes y peticiones del propio cliente. Proveedor **Groq** mediante API compatible con OpenAI (modelo por defecto `openai/gpt-oss-120b`, configurable por variables de entorno). Endpoint `POST /api/chat/cliente/` con Django REST Framework.
  - **Requisito crítico:** aislamiento estricto por cliente — el contexto se arma en el servidor en cada pregunta, solo con los proyectos activos del cliente autenticado; nunca se envían datos de otros clientes ni datos internos del personal.
  - Solo rol cliente; preguntas de hasta 800 caracteres; límite de 20 mensajes cada 10 minutos; historial de los últimos 6 mensajes en la sesión del servidor; la clave del proveedor solo vive en `.env`. Si el proveedor falla, el resto del portal sigue funcionando.
- El sitio público usa el **centro de ayuda de preguntas frecuentes, sin IA** (Módulo 1).
- El proveedor de IA también traduce los títulos de las noticias internacionales (NFPA, CSE y CIBSE Journal).
- **Descartado del alcance:** chatbot con base de conocimiento de normativas técnicas.

### MÓDULO 5 — Datos, seguridad e infraestructura

Ver secciones 4-6 de este documento para el detalle técnico completo. Incluye además los respaldos automáticos.

### MÓDULO 6 — Inventario (condicional)

Módulo **condicional**, no desarrollado en esta etapa: se aborda en una versión futura, una vez en uso los módulos 1-5. Alcance previsto: inventario general de la empresa (materiales/insumos, herramientas/maquinaria), en un módulo aislado que no se conecta con el de proyectos en esta versión.

### Funcionalidades futuras (fuera de esta versión)

Subida de documentos por parte del cliente, adjuntos en peticiones, más de un empleado por proyecto, relación formal empresa ↔ sucursales y migración automática de datos históricos.

---

## 4. Arquitectura del sistema

```
                 Internet (HTTPS 443)
                        │
┌───────────────────────▼──────────────────────────┐
│                 VPS  —  Docker Compose            │
│                                                   │
│   ┌──────────────┐                                │
│   │    Caddy     │  reverse proxy + Let's Encrypt │
│   └──────┬───────┘                                │
│          ▼                                        │
│   ┌──────────────┐      ┌──────────────┐          │
│   │ web (Django  │─────▶│ db           │          │
│   │ + DRF +      │      │ (PostgreSQL) │◀──┐      │
│   │ gunicorn)    │      └──────────────┘   │      │
│   └──┬───┬───┬───┘                         │      │
│      │   │   └──────▶ clamav (antivirus)   │      │
│      │   └──────────▶ redis (broker/caché) │      │
│      ▼                    ▲                │      │
│   /media/          celery-worker           │      │
│   (documentos)     celery-beat             │      │
│      ▲                                     │      │
│      └──────────── respaldos ──────────────┘      │
└───────────────────────────────────────────────────┘
   Servicios externos: Groq (IA), Brevo (SMTP),
   Ley Chile, SEC, NFPA, CSE y CIBSE Journal (noticias)
```

**Almacenamiento de archivos:** los archivos reales (PDF, planos DWG, Word, Excel, imágenes) se guardan **localmente en el VPS**, en la carpeta `/media/` montada como volumen de Docker, con **nombre aleatorio (UUID)** y permisos `0640`. `/media/` **no se sirve públicamente**: toda descarga pasa por una vista que exige sesión y permiso. PostgreSQL guarda solo la referencia (nombre, proyecto, quién lo subió y fecha).

**Servicios de Docker Compose:** `web` (Django), `db` (PostgreSQL 16), `redis`, `celery-worker`, `celery-beat`, `clamav` (ClamAV 1.4) y `respaldos`. En producción se agrega `docker-compose.prod.yml`: `web` con **gunicorn** (3 procesos con 4 hilos cada uno), **Caddy** como reverse proxy con HTTPS y el puerto de Django cerrado.

**Apps de Django:** `usuarios` (cuentas, empresas, login, 2FA, perfil), `proyectos` (solicitudes, proyectos, fases, documentos, peticiones, bitácora, archivado, registro de actividad, antivirus), `web` (sitio público, portafolio, noticias y su curaduría) y `asistente` (asistente IA).

### Cómo funciona Docker en este proyecto (concepto clave)

Docker **no es "el local" ni "el VPS"** — es la capa que hace que el mismo contenedor corra igual en cualquiera de los dos. El `Dockerfile`/`docker-compose.yml` es la "receta" idéntica en ambos entornos. Lo que cambia entre desarrollo (PC) y producción (VPS) es: dónde corre Docker, quién accede (`localhost:8000` vs. dominio público), el valor de `DEBUG` en `.env`, el uso de `docker-compose.prod.yml` (gunicorn + Caddy con HTTPS) y que los datos de producción son reales y se respaldan.

---

## 5. Stack tecnológico completo

### Backend
- **Django 5.2 (Python):** lógica de negocio, autenticación, permisos por rol y dueño, paneles, formularios, gestión de usuarios, empresas, solicitudes, proyectos, documentos y peticiones.
- **Django REST Framework (DRF):** endpoints del asistente IA y de las noticias; solo acepta sesión con CSRF (sin HTTP Basic).

### Tareas en segundo plano
- **Celery:** procesa lo que no debe bloquear al usuario: correos, generación de ZIP, actualización de noticias y eliminaciones automáticas.
- **Celery Beat:** tareas programadas: noticias (00, 06, 12 y 18 h), purga diaria de archivados (03:30), purga diaria de conversaciones inactivas (03:45) y limpieza horaria de los ZIP (minuto 20).
- **Redis:** *broker* de mensajes entre Django y Celery, caché (noticias, sesiones y estado de los ZIP) y contadores de bloqueo.

### Base de datos
- **PostgreSQL 16:** base de datos única del sistema, conectada vía ORM (sin SQL manual), con esquema versionado mediante migraciones (`makemigrations` + `migrate`). Los datos viven en un volumen de Docker, independiente del código fuente. Contiene 14 modelos propios (empresas, personal, clientes, solicitudes, proyectos, fases, subfases, documentos, bitácora, peticiones, mensajes, conversaciones eliminadas por persona, noticias ocultas y registro de actividad), con conexiones persistentes y con relaciones `PROTECT` donde perder datos sería grave, `SET_NULL` en autores y `CASCADE` solo en lo que pertenece a una obra.

### Almacenamiento y validación de archivos
- Carpeta `/media/` local en el VPS (ver sección 4). Validación de cada archivo **antes de guardarlo**:
  1. **Tamaño máximo:** 10 MB.
  2. **Formato permitido:** pdf, png, jpg/jpeg, doc/docx, xls/xlsx y dwg.
  3. **Contenido real ("magic bytes")**, que debe coincidir con la extensión (un `.exe` o `.html` renombrado a `.pdf` se rechaza).
  4. **Antivirus ClamAV:** el archivo se envía al demonio `clamd` del contenedor `clamav` (protocolo INSTREAM). Limpio → se guarda; con amenaza → se rechaza; antivirus sin respuesta → se rechaza ("Intenta nuevamente en unos minutos"). Ningún documento sin analizar llega al cliente.

### Frontend
- **Django Templates + HTML**, **Tailwind CSS** (cargado desde su CDN en una versión fija) y **JavaScript vanilla** (polling, ventanas sobrepuestas, menú responsive, diagrama, "Mostrar más"). Una plantilla base común para los tres paneles y piezas compartidas evitan código repetido.

### Correo
- **SMTP configurable** por variables de entorno; proveedor de producción **Brevo** (300 correos/día gratis). Usado para el link de activación, las notificaciones y la verificación de correo de "Mi perfil". Sin servidor SMTP configurado (desarrollo), el correo se muestra en la terminal y no sale a internet.

### Inteligencia Artificial
- **Groq** (API compatible con OpenAI), modelo `openai/gpt-oss-120b` por defecto, sin librerías adicionales.

### Infraestructura
- **Docker + Docker Compose:** obligatorio, en desarrollo y en despliegue final.
- **Caddy** + **Let's Encrypt** (HTTPS) y **gunicorn** en producción.
- **Git + GitHub**, **VS Code**.

### Entornos
- **3 entornos:** desarrollo, staging y producción.
- **Staging/desarrollo:** VPS propio del equipo (gama económica).
- **Producción:** VPS con acceso root/SSH compatible con Docker (un hosting compartido con cPanel tradicional **no es compatible**). La configuración de producción está lista; la publicación se realiza cuando Sinergi disponga del hosting y del dominio.
- Un mismo `Dockerfile` para los tres entornos; configuración diferenciada vía `.env` y `docker-compose.prod.yml`.
- Todo entorno expuesto a internet (incluido staging) aplica las mismas medidas de seguridad que producción.

---

## 6. Seguridad

Referencias: **OWASP Top 10 (2021)** y checklist de despliegue de Django (`check --deploy`).

- **HTTPS obligatorio** en todo entorno expuesto, con Caddy y certificado Let's Encrypt: redirección http→https, cookies `Secure` y `HttpOnly` y HSTS de 1 año con subdominios. Detrás del proxy se toma la IP real del visitante de forma segura.
- **Contraseñas:** hash **Argon2id** para todas las cuentas (los hashes antiguos se convierten solos en el siguiente inicio de sesión); mínimo 10 caracteres, no comunes, no solo números y no parecidas al usuario. Nunca se envían por correo.
- **Bloqueo por fuerza bruta (implementación propia):** 15 minutos tras 5 fallos por IP + usuario o 20 fallos por IP; también 5 códigos 2FA incorrectos por cuenta. El tiempo de respuesta no revela qué cuentas existen.
- **2FA (TOTP, RFC 6238)** con `pyotp` y `qrcode`, compatible con Google Authenticator, Microsoft Authenticator, Authy u otras apps gratuitas: **opcional para todos los roles**, activado desde "Mi perfil"; para el personal se indica como **muy recomendable**. Un código ya usado no vale de nuevo.
- **Sesiones:** expiran a las 8 horas o al cerrar el navegador; el identificador se renueva al iniciar sesión.
- **Cuentas:** se activan con un enlace firmado de un solo uso que vence en 48 horas; nadie recibe una contraseña puesta por otro.
- **Control de acceso** por rol y dueño en cada vista; 404 ante acceso indebido. Clientes y personal en tablas separadas; separación superusuario / administrador.
- **Protección web:** CSRF (logout y acciones destructivas solo por POST), XSS (autoescape y `textContent` en el chat), inyección SQL (ORM), redirección abierta bloqueada tras el login.
- **Cabeceras HTTP:** Content-Security-Policy, Permissions-Policy, X-Frame-Options DENY, nosniff y Referrer-Policy. Solo las ventanas internas de peticiones y formularios se pueden mostrar dentro del propio sitio (`SAMEORIGIN`), nunca dentro de otros sitios.
- **Archivos:** validación en capas + antivirus ClamAV, nombres UUID, descarga protegida.
- **Secretos** fuera del código (`django-environ`, `.env` fuera de GitHub); Django no arranca en producción sin una `SECRET_KEY` segura.
- **Auditoría:** log de seguridad (logins, bloqueos, descargas denegadas, spam, virus, antivirus caído) y Registro de Actividad que sobrevive a la eliminación del objeto.
- **Respaldos automáticos** de la base de datos y de `/media/`: diario (03:00), semanal (domingo) y semanal anterior; el respaldo nuevo solo reemplaza al anterior si sale completo. La carpeta de respaldos nunca se sube a GitHub. Se recomienda copiarla periódicamente fuera del servidor.

---

## 7. Metodología de gestión del proyecto

- Proyecto de título (APT), metodología ágil **Scrum**, con estándar de **PMO**.
- **Roles Scrum:** Product Owner y Scrum Master: Marco Gonzalez. Equipo de desarrollo: Bruno Zuñiga, Marco Gonzalez y Simon Benavente. Cliente/Sponsor: Sinergi (representada por su usuario administrador), que firma las Actas de Aceptación de cada Sprint y el Acta de Entrega Final.
- **Sprints:** 6 Sprints de 2 semanas en la Fase 2 (semanas 5-16), con Sprint Planning, Daily Scrum, Sprint Review con demo a Sinergi y Retrospectiva.
- **Priorización:** MoSCoW.
- Plantillas base usadas (de **pmoinformatica.com**): Acta de Constitución, Matriz de Riesgos, Diccionario de Datos (formato texto), Plantilla de Minuta, Plan de Capacidad y Presupuesto, Product Backlog, Historias de Usuario y Criterios de Aceptación (formato **SNG-EPxx-xx**) y **Matriz de Control de Cambio**, donde se registra cada cambio aprobado durante el desarrollo.
- Documentos técnicos: Documento de Arquitectura de Software (DAS, modelo 4+1, incluye los casos de uso), Documento de Requerimientos Funcionales y No Funcionales (con matriz de trazabilidad), Stack Tecnológico y especificaciones de 2FA y de antivirus.
- **Pruebas automáticas:** suite de Django ejecutada en PostgreSQL dentro del contenedor (162 pruebas aprobadas).
- **Auditoría de código** al cierre del desarrollo: limpieza de código sin uso, unificación de lo repetido y optimización de consultas, sin cambios de funciones ni de apariencia.

---

## 8. Resumen del modelo de casos de uso

Los casos de uso se documentan en el **DAS** y en el Documento de Requerimientos. Actores:

| Actor | Tipo |
|---|---|
| Visitante | Primario / Humano |
| Cliente | Primario / Humano |
| Empleado | Primario / Humano |
| Administrador | Primario / Humano (hereda de Empleado) |
| Superusuario | Primario / Humano (técnico) |
| Planificador de Tareas (Celery Beat) | Primario / Temporal |
| Proveedor de API de IA (Groq) | Secundario / Sistema |
| Proveedor SMTP (Brevo) | Secundario / Sistema |
| Fuentes de contenido externas (Ley Chile, SEC, NFPA, CSE, CIBSE Journal) | Secundario / Sistema |
| Antivirus (ClamAV) | Secundario / Sistema |

Épicas: EP-01 Sitio Público, EP-02 Portal de Clientes, EP-03 Panel de Administración / Empresa, EP-04 Inteligencia Artificial, EP-05 Datos, Seguridad, Notificaciones e Infraestructura, EP-06 Inventario (condicional).

---

## 9. Guía de entorno de trabajo (desarrollo con Docker)

### Instalación en el computador (una vez, por persona)
Git, Docker Desktop, Python 3.11+ (solo para autocompletado en el editor), VS Code (+ extensiones Python, Pylance, Docker, Dev Containers, Tailwind CSS IntelliSense).

### Primera vez que se clona el repositorio
```powershell
git clone https://github.com/MxrcoGxzalez/Sinergi.cl.git
cd "Sinergi.cl\FASE 2\Evidencias Proyecto\Evidencias Sistema"
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
# El .env NO está en el repositorio: pídelo al responsable del proyecto y déjalo en esta carpeta
docker compose up --build
# en otra terminal:
docker compose exec web python manage.py createsuperuser
```
Las migraciones se aplican solas al arrancar el contenedor `web` (y, en desarrollo, un middleware aplica las pendientes en la primera petición).

### Rutina diaria
```powershell
git pull
venv\Scripts\Activate.ps1
docker compose up            # sin --build, salvo excepción (ver abajo)
```
Al terminar: `Ctrl + C` (o `docker compose down` si se levantó con `-d`), luego `git add . / git commit / git push`. Para dejar la terminal libre, levantar con `docker compose up -d`.

### Cuándo usar `--build`
Solo si cambió `Dockerfile`, `requirements.txt` o `docker-compose.yml`. Para cambios normales de código, `docker compose up` basta — Django recarga solo (Celery no: reiniciar `celery-worker` y `celery-beat` si cambian sus tareas).

### Producción
```powershell
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```
Requiere en `.env`: `DEBUG=False`, `SECRET_KEY` nueva de 50+ caracteres, `DOMINIO`, `ALLOWED_HOSTS`, `BEHIND_PROXY=true`, y el dominio apuntando al servidor con los puertos 80 y 443 abiertos.

### Cuenta de demostración
```powershell
docker compose exec web python manage.py crear_superadmin --proyecto-demo
```
Pide la contraseña del SuperAdmin (o se indica con `--password`) y crea una obra de ejemplo para las tres vistas.

### Respaldos
Ver el log: `docker compose logs respaldos` · respaldar ahora: `docker compose exec respaldos sh /scripts/respaldo.sh ahora`.

### Sobre la base de datos local
Vive en un volumen de Docker, independiente de la carpeta del proyecto. Solo se pierde con `docker compose down -v`. Cada integrante tiene su propia base de datos de desarrollo.

### Qué se sube a GitHub y qué no
Se sube: código de las apps, `requirements.txt`, `Dockerfile`, `docker-compose.yml`, `docker-compose.prod.yml`, `Caddyfile`, migraciones y `scripts/`.
No se sube: `venv/`, `__pycache__/`, ningún archivo de entorno (`.env`, `.env.*`, `*.env`: el `.env` lo entrega aparte el responsable del proyecto), `media/` (documentos reales de obras), `respaldos/`, `staticfiles/`, `celerybeat-schedule` ni `*.sqlite3`.

---

## 10. Estado final del alcance

Todo el alcance comprometido (módulos 1 a 5) está **implementado y verificado** con la suite de pruebas automáticas. La configuración de producción está lista y la plataforma se publica cuando Sinergi disponga del hosting y del dominio.

Fuera de esta versión:
- **Condicional:** Módulo 6 (Inventario).
- **Futuras:** subida de documentos por el cliente, adjuntos en peticiones, más de un empleado por proyecto, relación formal empresa ↔ sucursales y migración automática de datos históricos.

Cualquier cambio futuro sobre lo aquí descrito debe registrarse en la Matriz de Control de Cambio.
