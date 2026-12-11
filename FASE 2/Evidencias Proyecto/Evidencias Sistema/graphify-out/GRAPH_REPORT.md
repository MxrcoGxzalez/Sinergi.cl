# Graph Report - Evidencias Sistema  (2026-12-10)

## Corpus Check
- 99 files · ~77,138 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1714 nodes · 3162 edges · 159 communities (50 shown, 109 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 335 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Vistas de proyectos
- Modelos de usuarios y tests del chatbot
- Perfil, seguridad y vistas de usuarios
- Registro de actividad (auditoría)
- Tests de 2FA
- Sitio público y asistentes
- Formularios de fases y subfases
- Docker Compose
- Descarga de documentos en ZIP
- Contexto del chatbot del cliente
- Formularios de panel y 2FA
- Formulario de contacto antispam
- Cliente LLM (Groq)
- Formularios de cuentas
- Lector de noticias
- Tests de autenticación
- Configuración de apps
- SuperAdmin de demostración
- Modelo Proyecto
- Tests de mensajes del chat
- Actualización en vivo de paneles
- Noticias guardadas y portada
- Activación de cuentas por enlace
- Antivirus ClamAV
- Modelo Petición
- Tests antispam de contacto
- Utilidades de autenticación de Django
- Migraciones de proyectos (datos)
- Tests de avisos por correo
- Paneles responsivos y descargas
- Control de obra (fases sin recargar)
- Migraciones iniciales de proyectos
- Tests de peticiones
- Tests de perfil
- Tests de noticias
- Documentos y peticiones en paneles
- Archivados en el panel admin
- Construcción de avisos por correo
- Migraciones de usuarios
- Señales de notificaciones
- Admin de Django: proyectos
- Modelo archivable
- Dos factores (TOTP)
- Portafolio web
- Purga de archivados
- Dependencias (requirements)
- Chat de peticiones (JS)
- Modelos de noticias
- Base de tests y limpieza Markdown
- Tests de estado en vivo
- Tests de bitácora
- RUT de empresas
- Curaduría de noticias
- Comando crear_superadmin
- Admin de Django: usuarios
- Encolado de avisos
- Tests de rendimiento
- Tests de control de obra
- Tests de solicitudes
- Editar y eliminar mensajes
- Formulario de usuario en el admin
- Tests del SuperAdmin
- Ficha, bitácora e hitos de obra
- Formulario de documentos
- Modelo MensajePeticion
- Migraciones automáticas en desarrollo
- Auditoría de solo lectura en el admin
- Modelo Etapa
- Tests de ficha y bitácora
- Celery y tareas de noticias
- Modelo Fase
- Modelo Subfase
- Consultas de archivables
- Tests de diagrama y perfiles
- Tests de ventana sobrepuesta
- Script de respaldos
- Tests de fuentes de noticias
- Aviso de petición nueva
- Tests de solicitud desde el portal
- Ajustes para plantillas
- Login de clientes (backend)
- Manager de clientes
- Migración copiar clientes
- manage.py
- Formulario del portafolio
- Tareas de correo
- Resumen 2x2 de inicio
- Admin de fases
- Admin de proyectos
- Cliente de pruebas
- Enlaces de activación
- Migración empresa del cliente
- Reiniciar 2FA desde el admin
- Migración empresa existente
- Migración avance automático
- Cabeceras de seguridad
- Logo de Sinergi
- Plantillas de correo
- Migración separar superusuario
- Migración quitar clientes del personal
- API de noticias
- Selector de fecha
- Ruta de documentos
- Indicador de carga
- Contador de no leídas
- Campo nueva contraseña
- Casilla reiniciar 2FA
- Alta de cliente (campos)
- Edición de cliente (campos)
- Datos de perfil (campos)
- Campos de empresa
- Alta de personal (campos)
- Edición de personal (campos)
- Orden de clientes en el admin
- Reglas del personal
- Orden de empresas
- Modelo abstracto de usuario
- Verificar correo
- Archivado con restauración
- Menú móvil del sitio
- Lista o diagrama de fases

## God Nodes (most connected - your core abstractions)
1. `Cliente` - 79 edges
2. `Proyecto` - 73 edges
3. `CustomUser` - 68 edges
4. `TestCase` - 54 edges
5. `RegistroActividad` - 46 edges
6. `Peticion` - 34 edges
7. `Empresa` - 34 edges
8. `SolicitudProyecto` - 31 edges
9. `Documento` - 25 edges
10. `AvisosCorreoTests` - 24 edges

## Surprising Connections (you probably didn't know these)
- `refrescarBandeja()` --references--> `peticiones_no_leidas()`  [INFERRED]
  templates/_ventana.html → proyectos/views.py
- `Formulario Portafolio Web (publicar/quitar)` --references--> `portafolio_proyecto()`  [INFERRED]
  templates/_modal_portafolio.html → proyectos/views.py
- `Ventana sobrepuesta (iframe same-origin con data-ventana)` --references--> `ventana_interna()`  [EXTRACTED]
  templates/_ventana.html → sinergi/seguridad.py
- `proyectos_del_cliente()` --uses--> `Proyecto`  [INFERRED]
  asistente/contexto.py → proyectos/models.py
- `construir_system_prompt()` --uses--> `Peticion`  [INFERRED]
  asistente/contexto.py → proyectos/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Flujo de actualización en vivo (data-vivo + X-En-Vivo)** — templates__en_vivo, templates__inicio, templates__peticiones, templates__mensajes, concept_actualizacion_en_vivo [INFERRED 0.85]
- **Gestión de documentos de obra (descarga, observación)** — templates__fila_documento, templates__descargas, templates__modal_observar, concept_documento [INFERRED 0.85]
- **Burbujas flotantes de ayuda (IA y FAQ)** — templates__asistente_cliente, templates__ayuda_publica, templates__asistente_cliente_abrir, templates__ayuda_publica_abrir [INFERRED 0.75]
- **Flujo de verificación en dos pasos (2FA)** — templates_perfil_seccion_2fa, templates_perfil_2fa, templates_login_2fa [INFERRED 0.85]
- **Cinco páginas públicas sobre base_paginas.html** — templates_base_paginas, templates_pagina_inicio, templates_pagina_nosotros, templates_pagina_servicios, templates_pagina_proyectos, templates_pagina_contacto [EXTRACTED 1.00]
- **Paneles por rol (admin, cliente, empleado) sobre base_panel** — templates_usuario_admin, templates_usuario_cliente, templates_usuario_empresa, templates_base_panel [EXTRACTED 1.00]
- **Flujo de aprobación de solicitud de contacto web** — templates_usuario_admin_view_solicitudes_proyectos, templates_solicitud_asignar, templates_solicitud_asignar_form_nuevo, templates_solicitud_asignar_form_existente [INFERRED 0.85]
- **Gestión documental por rol vía _fila_documento** — templates_usuario_admin_view_documentos_admin, templates_usuario_cliente_view_documentos, templates_usuario_empresa_view_documentos, templates__fila_documento [EXTRACTED 1.00]
- **Refresco sin recarga tras guardar en ventana sobrepuesta** — templates__ventana_cerrar, templates_proyecto_control_sinergirefrescar, templates_proyecto_control_refrescar, templates_proyecto_control_mostrar, templates_proyecto_control_aplicarvista [EXTRACTED 1.00]
- **Control de obra compuesto por lista, diagrama y portafolio** — templates_proyecto_control, templates__diagrama_fases, templates__modal_portafolio, templates__ventana [INFERRED 0.85]

## Communities (159 total, 109 thin omitted)

### Community 0 - "Vistas de proyectos"
Cohesion: 0.05
Nodes (27): PeticionBorrada, Meta, accion_etapa(), asignar_cliente_solicitud(), _bandeja(), borrar_peticion(), cargar_fases_estandar(), con_no_leidas() (+19 more)

### Community 1 - "Modelos de usuarios y tests del chatbot"
Cohesion: 0.09
Nodes (7): Documento, SolicitudProyecto, Meta, Cliente, CustomUser, Empresa, Perfil

### Community 2 - "Perfil, seguridad y vistas de usuarios"
Cohesion: 0.06
Nodes (15): ip_cliente(), registrar(), superado(), clave_fallos(), usar_codigo(), activar_2fa(), _codigo_correcto(), desactivar_2fa() (+7 more)

### Community 3 - "Registro de actividad (auditoría)"
Cohesion: 0.06
Nodes (26): RegistroActividad, Meta, a_pestana(), crear_proyecto(), detalle_peticion(), estado_peticion(), nueva_peticion(), _personal() (+18 more)

### Community 4 - "Tests de 2FA"
Cohesion: 0.06
Nodes (5): DosFactoresTests, empresa(), InicioPortalTests, SeparacionAdminTests, SeparacionClientesPersonalTests

### Community 5 - "Sitio público y asistentes"
Cohesion: 0.06
Nodes (46): Activación de cuenta por enlace único (sin registro abierto), base_paginas.html (sitio público), Endpoint asistente:chat_cliente (/api/chat/cliente/), Technical Due Diligence, URL contacto (formulario de contacto), Alta de cuenta por enlace de activacion (sin registro abierto), _asistente_cliente.html — Asistente IA del Portal de Clientes, abrir() (+38 more)

### Community 6 - "Formularios de fases y subfases"
Cohesion: 0.05
Nodes (10): _estilizar(), EtapaForm, FaseForm, Meta, PeticionForm, Meta, ProyectoForm, Meta (+2 more)

### Community 7 - "Docker Compose"
Cohesion: 0.04
Nodes (44): build, command, depends_on, env_file, restart, volumes, build, command (+36 more)

### Community 8 - "Descarga de documentos en ZIP"
Cohesion: 0.05
Nodes (15): carpeta_zip(), limpiar_zips(), preparar_zip(), DescargaZipTests, _agregado(), clave_zip(), descargar_zip(), diagrama_proyecto() (+7 more)

### Community 9 - "Contexto del chatbot del cliente"
Cohesion: 0.06
Nodes (7): _bloque_proyecto(), construir_system_prompt(), _fecha(), proyectos_del_cliente(), AsistenteClienteTests, ChatClienteAPI, EsCliente

### Community 10 - "Formularios de panel y 2FA"
Cohesion: 0.10
Nodes (26): Autenticación de dos factores (2FA), _campos_form.html — Campos de formulario Django, _codigo_2fa.html — Formulario de código 2FA, _tabla_cuentas.html (lista de cuentas), Estado de cuenta: pendiente de activación / activo / inactivo, abrir(), cerrar(), refrescarBandeja() (+18 more)

### Community 11 - "Formulario de contacto antispam"
Cohesion: 0.07
Nodes (5): _descripcion_minima(), SolicitudPortalForm, Meta, SolicitudPublicaForm, Meta

### Community 12 - "Cliente LLM (Groq)"
Cohesion: 0.10
Nodes (8): completar(), limpiar_markdown(), LLMError, LLMNoConfigurado, _campos_nfpa(), traducir(), pagina_nfpa(), rss_wordpress()

### Community 13 - "Formularios de cuentas"
Cohesion: 0.11
Nodes (12): AltaSinContrasenaMixin, ClienteCrearForm, ClienteEditarForm, DatosPerfilForm, EdicionCuentaMixin, EmpresaClienteMixin, FotoPerfilForm, NuevaPasswordMixin (+4 more)

### Community 14 - "Lector de noticias"
Cohesion: 0.12
Nodes (11): actualizar(), articulos_nfpa(), _clave(), _descargar(), _detalle_nfpa(), leyes_relevantes(), noticias_rss(), noticias_sec() (+3 more)

### Community 15 - "Tests de autenticación"
Cohesion: 0.07
Nodes (5): AutenticacionTests, DocumentosTests, empresa(), PaginasPorRolTests, SeguridadApiYProxyTests

### Community 16 - "Configuración de apps"
Cohesion: 0.08
Nodes (4): AsistenteConfig, ProyectosConfig, UsuariosConfig, WebConfig

### Community 17 - "SuperAdmin de demostración"
Cohesion: 0.11
Nodes (6): cambiar_vista(), contexto(), cuenta(), _marcar_sesion(), nombres(), sesion_superadmin()

### Community 20 - "Actualización en vivo de paneles"
Cohesion: 0.12
Nodes (22): usuarios.views._resumen_obras (cuadro 2x2), selectProject() (JS del panel), Selector de vistas SuperAdmin (usuarios/superadmin.py), URL proyectos:firmas (huellas de proyectos), _avatar.html — Avatar de cuenta (foto o iniciales), _en_vivo.html — Actualización en vivo de paneles, refrescar() — reemplaza zonas data-vivo, revisar() — compara huellas cada 3 s (+14 more)

### Community 21 - "Noticias guardadas y portada"
Cohesion: 0.10
Nodes (6): actualizado(), recientes(), todas(), visibles(), ActualizacionAutomaticaTests, inicio()

### Community 23 - "Antivirus ClamAV"
Cohesion: 0.12
Nodes (5): AntivirusNoDisponible, escanear(), validar_sin_virus(), Migration, AntivirusTests

### Community 24 - "Modelo Petición"
Cohesion: 0.12
Nodes (4): Peticion, Meta, purgar_chats(), BorradoChatsTests

### Community 25 - "Tests antispam de contacto"
Cohesion: 0.13
Nodes (4): AntispamContactoTests, datos_contacto(), InyeccionYXSSTests, ts()

### Community 26 - "Utilidades de autenticación de Django"
Cohesion: 0.12
Nodes (4): activar_cuenta(), _cuenta_del_enlace(), EmpresaAdmin, EmpresaForm

### Community 27 - "Migraciones de proyectos (datos)"
Cohesion: 0.11
Nodes (8): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration

### Community 29 - "Paneles responsivos y descargas"
Cohesion: 0.16
Nodes (15): _portal_responsivo.html (comportamiento JS del portal), proyectos.views.preparar_zip (ZIP vía celery-worker), _descargas.html — Barra de descargas de documentos, _fila_documento.html — Fila de documento de obra, _portal_responsivo.html (comportamiento responsivo de paneles), contarSeleccion(), Descargar todo (ZIP) con sondeo de estado, Descargar seleccionados por separado (+7 more)

### Community 30 - "Control de obra (fases sin recargar)"
Cohesion: 0.16
Nodes (13): proyecto_control.html, URL proyectos:etapa, _boton_etapa.html — Botón de cambio de estado de fase/subfase, url proyectos:etapa, Diagrama de fases y subfases (flujo con avance), Formulario Portafolio Web (publicar/quitar), url proyectos:portafolio, aplicarVista() (+5 more)

### Community 31 - "Migraciones iniciales de proyectos"
Cohesion: 0.12
Nodes (7): Migration, Migration, Migration, Migration, Migration, Migration, Migration

### Community 34 - "Tests de noticias"
Cohesion: 0.20
Nodes (3): descargar_falso(), descargar(), NoticiasTests

### Community 35 - "Documentos y peticiones en paneles"
Cohesion: 0.17
Nodes (14): DIAS_CHAT (eliminación automática de chats inactivos), Modelo Documento de obra, Modelo Petición (consulta/chat cliente-Sinergi), URL proyectos:estado_peticion, URL proyectos:nueva_peticion, URL proyectos:peticiones_no_leidas, _estado_peticion.html — Selector de estado de petición, url proyectos:estado_peticion (+6 more)

### Community 36 - "Archivados en el panel admin"
Cohesion: 0.15
Nodes (14): Archivado con eliminación programada, URL proyectos:archivo (restaurar/eliminar), _archivados.html — Tabla de archivados (proyectos/solicitudes), url proyectos:archivo (restaurar/eliminar), .tabla-responsive (filas como tarjetas con data-label), usuario_admin.html (Panel de Administración), Vista 9: Registro de Actividad, Vista 8: Archivados (+6 more)

### Community 37 - "Construcción de avisos por correo"
Cohesion: 0.19
Nodes (6): aviso_avance(), aviso_cuenta(), aviso_mensaje(), _enlace(), enviar(), _nombre()

### Community 38 - "Migraciones de usuarios"
Cohesion: 0.17
Nodes (5): Migration, Migration, Migration, Migration, Migration

### Community 39 - "Señales de notificaciones"
Cohesion: 0.18
Nodes (4): _avance_registrado(), programar(), clave_avance(), aviso_avance()

### Community 40 - "Admin de Django: proyectos"
Cohesion: 0.15
Nodes (6): DocumentoInline, MensajeInline, PeticionAdmin, SolicitudProyectoAdmin, ActualizacionProyecto, Meta

### Community 42 - "Dos factores (TOTP)"
Cohesion: 0.23
Nodes (3): nuevo_secreto(), paso_valido(), qr_svg()

### Community 45 - "Dependencias (requirements)"
Cohesion: 0.17
Nodes (11): argon2-cffi 25.1.0 (password hashing), Celery 5.6.3, Django 5.2.17, django-environ 0.14.0, Django REST Framework 3.18.2, gunicorn 26.2.0, Pillow 13.0.0, psycopg2-binary 2.9.12 (PostgreSQL) (+3 more)

### Community 46 - "Chat de peticiones (JS)"
Cohesion: 0.39
Nodes (11): peticion_detalle.html (chat de petición), abrirMenu() menú ⋯, cargar() mensajes en vivo, cerrarMenus(), construir() burbuja de mensaje, editar() mensaje, eliminarParaMi(), eliminarParaTodos() (+3 more)

### Community 47 - "Modelos de noticias"
Cohesion: 0.17
Nodes (3): NoticiaOculta, Meta, curar_noticia()

### Community 48 - "Base de tests y limpieza Markdown"
Cohesion: 0.18
Nodes (3): LimpiarMarkdownTests, TestCase, CabecerasTests

### Community 50 - "Tests de bitácora"
Cohesion: 0.18
Nodes (3): BitacoraTests, ClienteSinSubidaTests, empresa()

### Community 55 - "Encolado de avisos"
Cohesion: 0.20
Nodes (4): avisar_cuenta(), avisar_mensaje(), _cuenta_creada(), _encolar()

### Community 59 - "Editar y eliminar mensajes"
Cohesion: 0.24
Nodes (5): editar_mensaje(), eliminar_mensaje(), _mensaje_visible(), _no_modificable(), _respuesta()

### Community 62 - "Ficha, bitácora e hitos de obra"
Cohesion: 0.31
Nodes (9): Modelo Proyecto (obra), Proyecto.actualizaciones (historial de avance), _bitacora.html — Bitácora de avance del proyecto, _ficha_proyecto.html — Ficha de la obra, _hitos_proyecto.html — Hitos/fases del proyecto (solo lectura), Vista 2: Mis Proyectos, filterProjects(), Formulario Marcar Proyecto como Finalizado (+1 more)

### Community 63 - "Formulario de documentos"
Cohesion: 0.22
Nodes (3): DocumentoForm, Meta, validar_archivo()

### Community 70 - "Modelo Fase"
Cohesion: 0.29
Nodes (3): FaseInline, Fase, Meta

### Community 71 - "Modelo Subfase"
Cohesion: 0.29
Nodes (3): SubfaseInline, Subfase, Meta

### Community 75 - "Script de respaldos"
Cohesion: 0.52
Nodes (6): generar(), log(), PGPASSWORD, respaldar(), semanal(), respaldo.sh script

### Community 77 - "Aviso de petición nueva"
Cohesion: 0.33
Nodes (3): aviso_peticion(), _peticion_creada(), aviso_peticion()

### Community 100 - "Logo de Sinergi"
Cohesion: 1.00
Nodes (3): Sinergi Logo (sinergi-logo.png), Red/gray gear emblem (logo mark), SINERGI Engineering & Consultancy (brand)

## Knowledge Gaps
- **71 isolated node(s):** `url proyectos:etapa`, `Polling de no leidas cada 30s`, `url proyectos:peticiones_no_leidas`, `Archivado con restauracion (dias_archivo)`, `Mobile menu positioner (ResizeObserver)` (+66 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 828 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **109 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Cliente` connect `Modelos de usuarios y tests del chatbot` to `Vistas de proyectos`, `Perfil, seguridad y vistas de usuarios`, `Nombre completo del cliente`, `Rol del cliente`, `Nombre de pila del cliente`, `Formularios de fases y subfases`, `Permisos de módulo del cliente`, `Descarga de documentos en ZIP`, `Contexto del chatbot del cliente`, `Permisos del cliente`, `Orden de clientes en el admin`, `Rótulo del cliente`, `Formularios de cuentas`, `Cliente LLM (Groq)`, `Tests de autenticación`, `Registro de actividad (auditoría)`, `SuperAdmin de demostración`, `Tests de mensajes del chat`, `Tests de 2FA`, `Activación de cuentas por enlace`, `Antivirus ClamAV`, `Modelo Petición`, `Utilidades de autenticación de Django`, `Tests de avisos por correo`, `Tests de peticiones`, `Tests de perfil`, `Construcción de avisos por correo`, `Señales de notificaciones`, `Portafolio web`, `Purga de archivados`, `Tests de estado en vivo`, `Tests de bitácora`, `RUT de empresas`, `Curaduría de noticias`, `Comando crear_superadmin`, `Tests de rendimiento`, `Tests de control de obra`, `Tests de solicitudes`, `Tests del SuperAdmin`, `Tests de ficha y bitácora`, `Tests de diagrama y perfiles`, `Tests de ventana sobrepuesta`, `Tests de solicitud desde el portal`, `Login de clientes (backend)`, `Resumen 2x2 de inicio`, `Enlaces de activación`?**
  _High betweenness centrality (0.140) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `Cliente` (e.g. with `AsistenteClienteTests` and `PeticionForm`) actually correct?**
  _`Cliente` has 46 INFERRED edges - model-reasoned connections that need verification._
- **What connects `url proyectos:etapa`, `Polling de no leidas cada 30s`, `url proyectos:peticiones_no_leidas` to the rest of the system?**
  _71 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Vistas de proyectos` be split into smaller, more focused modules?**
  _Cohesion score 0.05311676909569798 - nodes in this community are weakly interconnected._
- **Why does `Proyecto` connect `Modelo Proyecto` to `Vistas de proyectos`, `Modelos de usuarios y tests del chatbot`, `Perfil, seguridad y vistas de usuarios`, `Registro de actividad (auditoría)`, `Tests de 2FA`, `Formularios de fases y subfases`, `Descarga de documentos en ZIP`, `Contexto del chatbot del cliente`, `Tests de autenticación`, `SuperAdmin de demostración`, `Tests de mensajes del chat`, `Noticias guardadas y portada`, `Antivirus ClamAV`, `Tests de avisos por correo`, `Tests de peticiones`, `Construcción de avisos por correo`, `Señales de notificaciones`, `Admin de Django: proyectos`, `Modelo archivable`, `Portafolio web`, `Purga de archivados`, `Tests de estado en vivo`, `Tests de bitácora`, `Comando crear_superadmin`, `Tests de rendimiento`, `Tests de control de obra`, `Tests de solicitudes`, `Tests del SuperAdmin`, `Formulario de documentos`, `Tests de ficha y bitácora`, `Tests de diagrama y perfiles`, `Tests de ventana sobrepuesta`, `Tests de solicitud desde el portal`, `Formulario del portafolio`, `Resumen 2x2 de inicio`?**
  _High betweenness centrality (0.108) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Proyecto` (e.g. with `proyectos_del_cliente()` and `AsistenteClienteTests`) actually correct?**
  _`Proyecto` has 40 INFERRED edges - model-reasoned connections that need verification._
- **Should `Modelos de usuarios y tests del chatbot` be split into smaller, more focused modules?**
  _Cohesion score 0.09062980030721966 - nodes in this community are weakly interconnected._