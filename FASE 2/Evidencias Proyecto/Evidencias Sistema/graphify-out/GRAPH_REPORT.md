# Graph Report - Evidencias Sistema  (2026-11-30)

## Corpus Check
- 84 files · ~67,309 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1269 nodes · 2453 edges · 117 communities (60 shown, 57 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 283 edges (avg confidence: 0.93)
- Token cost: 131,691 input · 0 output

## Community Hubs (Navigation)
- Tests de 2FA, perfil y separación
- Avisos por correo (notificaciones)
- Docker Compose
- Admin de proyectos, fases y mensajes
- Vistas web, seguridad y asistente
- Suites de tests por app
- Mi perfil (foto, 2FA, correo)
- Modelos y formularios de proyectos
- Registro de actividad y gestión
- Modelo de usuarios, empresa y superadmin
- Noticias NFPA
- Vistas de peticiones y mensajes
- Plantillas del portal (cliente/empleado)
- Tests de noticias y fuentes
- Vistas de proyectos y control de obra
- Verificación en dos pasos (TOTP)
- Django Admin de usuarios
- Migraciones de datos (proyectos)
- Tests de documentos y páginas por rol
- Tabla Cliente y backend de login
- Login y límite de intentos
- Antivirus ClamAV
- Modelo Proyecto y avance
- Tests editar/eliminar mensajes
- Tests de seguridad y antispam
- Dashboard y curaduría de noticias
- SuperAdmin de demostración
- Migraciones iniciales
- Peticiones y borrado de chats
- Dependencias (requirements)
- AppConfigs
- Tests base (TestCase)
- Formularios de cuentas
- URLs y vistas de usuarios
- Formulario público de contacto
- Tests de peticiones
- Panel admin y tablas de cuentas
- Migraciones de esquema
- Solicitudes de proyecto
- Plantillas internas (base_usuarios)
- Chat de petición (JS)
- Cliente LLM (Groq)
- Noticias Ley Chile y SEC
- Bandeja de peticiones
- Páginas públicas (inicio/servicios)
- Contexto de plantillas y NoticiaOculta
- Asistente IA y ayuda pública
- Plantillas de proyecto y fases
- Tests de diagrama y perfiles
- Tests del asistente IA
- Ventana sobrepuesta (vistas)
- Layout público y contacto
- Parciales de peticiones y modales
- Formularios de fases
- Archivado
- Ventana sobrepuesta (plantillas)
- Mixins de empresa
- Usuario único entre tablas
- Tests de curaduría
- Migraciones automáticas en desarrollo
- Tests del estado en vivo
- Tests de solicitudes
- Formularios de alta de cuentas
- Validación RUT
- Tests SuperAdmin
- Modelo CustomUser
- Admin de cuentas y 2FA
- Tests de archivado
- Tests de control de obra
- Respaldos automáticos
- Catálogo de proyectos y TDD
- Contexto del chatbot
- Comando crear_superadmin
- Portafolio web
- Tests ficha y bitácora
- Tests de portafolio
- Tests de ventana
- Revisión de solicitudes (admin)
- API de mensajes en vivo
- Celery y tarea de noticias
- Paneles en vivo (polling)
- Feed visible de noticias
- Migración copiar clientes
- manage.py
- Formulario de petición
- QuerySet de archivados
- Tests de solicitud portal
- Antispam del formulario
- Modelo Perfil
- Portada y portafolio público
- Página Quiénes Somos
- Migración empresa_cliente
- Grupo menor 92
- Grupo menor 93
- Grupo menor 94
- Grupo menor 95
- Grupo menor 96
- Grupo menor 97
- Grupo menor 98
- Grupo menor 99
- Grupo menor 100
- Grupo menor 101
- Grupo menor 104
- Grupo menor 105
- Grupo menor 106
- Grupo menor 107
- Grupo menor 111

## God Nodes (most connected - your core abstractions)
1. `Cliente` - 69 edges
2. `Proyecto` - 67 edges
3. `CustomUser` - 61 edges
4. `TestCase` - 46 edges
5. `RegistroActividad` - 41 edges
6. `Peticion` - 33 edges
7. `SolicitudProyecto` - 29 edges
8. `Empresa` - 28 edges
9. `MensajesComoWhatsAppTests` - 24 edges
10. `AvisosCorreoTests` - 22 edges

## Surprising Connections (you probably didn't know these)
- `construir_system_prompt()` --uses--> `Peticion`  [INFERRED]
  asistente/contexto.py → proyectos/models.py
- `proyectos_del_cliente()` --uses--> `Proyecto`  [INFERRED]
  asistente/contexto.py → proyectos/models.py
- `AsistenteClienteTests` --uses--> `Peticion`  [INFERRED]
  asistente/tests.py → proyectos/models.py
- `AsistenteClienteTests` --uses--> `Proyecto`  [INFERRED]
  asistente/tests.py → proyectos/models.py
- `AsistenteClienteTests` --uses--> `Cliente`  [INFERRED]
  asistente/tests.py → usuarios/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Burbujas flotantes de ayuda (FAQ publica vs asistente IA)** — templates__ayuda_publica, templates__asistente_cliente, groq_llm_api [INFERRED 0.75]
- **Parciales compartidos que renderizan un Proyecto** — templates__ficha_proyecto, templates__bitacora, templates__diagrama_fases, templates__hitos_proyecto, modelo_proyecto [INFERRED 0.85]
- **Public site pages extending base_paginas.html** — templates_base_paginas, templates_pagina_inicio, templates_pagina_nosotros, templates_pagina_servicios, templates_pagina_proyectos, templates_pagina_contacto [EXTRACTED 1.00]
- **Contact form anti-spam defenses** — templates_pagina_contacto_lead_contact_form, templates_pagina_contacto_honeypot_antispam, templates_pagina_contacto_signed_time_trap, templates_pagina_contacto_rate_limit_block [EXTRACTED 1.00]
- **Two-factor (TOTP) login flow** — templates_base_paginas_portal_dialog, templates_login_2fa, templates_codigo_2fa, requirements_pyotp [INFERRED 0.85]
- **Portales por rol comparten parciales (header, inicio, peticiones, en vivo, ventana, responsivo)** — templates_usuario_admin, templates_usuario_cliente, templates_usuario_empresa, templates_inicio, templates_peticiones, templates_en_vivo, templates_ventana, templates_portal_responsivo [EXTRACTED 1.00]
- **Flujo ventana sobrepuesta: abrir iframe, _ventana=1, ventana_cerrar, cerrar** — templates_ventana_abrir, templates_ventana_cerrar, templates_base_usuarios_cerrar_ventana_postmessage, templates_ventana_ventana_sobrepuesta [EXTRACTED 1.00]
- **Refresco en segundo plano sin recargar (firmas, bandeja, badge, chat)** — templates_en_vivo_revisar, templates_en_vivo_refrescar, templates_ventana_refrescarbandeja, templates_peticiones_poll_badge_peticiones, templates_peticion_detalle_cargar [INFERRED 0.85]

## Communities (117 total, 57 thin omitted)

### Community 0 - "Tests de 2FA, perfil y separación"
Cohesion: 0.05
Nodes (6): DosFactoresTests, empresa(), InicioPortalTests, PerfilTests, SeparacionAdminTests, SeparacionClientesPersonalTests

### Community 1 - "Avisos por correo (notificaciones)"
Cohesion: 0.07
Nodes (19): _avance_registrado(), programar(), avisar_mensaje(), aviso_avance(), aviso_cuenta(), aviso_mensaje(), aviso_peticion(), clave_avance() (+11 more)

### Community 2 - "Docker Compose"
Cohesion: 0.04
Nodes (44): build, command, depends_on, env_file, restart, volumes, build, command (+36 more)

### Community 3 - "Admin de proyectos, fases y mensajes"
Cohesion: 0.06
Nodes (19): DocumentoInline, FaseAdmin, FaseInline, MensajeInline, PeticionAdmin, ProyectoAdmin, RegistroActividadAdmin, SolicitudProyectoAdmin (+11 more)

### Community 4 - "Vistas web, seguridad y asistente"
Cohesion: 0.10
Nodes (3): ChatClienteAPI, cabeceras_seguridad(), NoticiasAPI

### Community 5 - "Suites de tests por app"
Cohesion: 0.14
Nodes (3): purgar_archivados(), Client, rss_wordpress()

### Community 6 - "Mi perfil (foto, 2FA, correo)"
Cohesion: 0.11
Nodes (8): FotoPerfilForm, _cuenta(), desactivar_2fa(), foto_perfil(), _guardar_foto(), perfil(), verificar_correo(), imagen()

### Community 7 - "Modelos y formularios de proyectos"
Cohesion: 0.11
Nodes (6): DocumentoClienteForm, Meta, DocumentoForm, Meta, validar_archivo(), Documento

### Community 8 - "Registro de actividad y gestión"
Cohesion: 0.17
Nodes (14): ProyectoForm, Meta, RegistroActividad, Meta, crear_proyecto(), editar_proyecto(), _volver_panel(), crear_usuario() (+6 more)

### Community 9 - "Modelo de usuarios, empresa y superadmin"
Cohesion: 0.10
Nodes (3): ClienteManager, Empresa, Meta

### Community 10 - "Noticias NFPA"
Cohesion: 0.17
Nodes (8): articulos_nfpa(), _campos_nfpa(), _clave(), _descargar(), _detalle_nfpa(), _tema_nfpa(), traducir(), pagina_nfpa()

### Community 11 - "Vistas de peticiones y mensajes"
Cohesion: 0.16
Nodes (12): borrar_peticion(), cargar_fases_estandar(), detalle_peticion(), editar_mensaje(), eliminar_mensaje(), estado_peticion(), _mensaje_visible(), nueva_peticion() (+4 more)

### Community 12 - "Plantillas del portal (cliente/empleado)"
Cohesion: 0.15
Nodes (14): #portal-menu-boton, abrir() menu lateral, Boton menu movil #portal-menu-boton, Selector de vistas SuperAdmin (cambiar_vista), armarAccesos() accesos rapidos desde menu, Menu lateral deslizable movil, Animacion de subida form[data-subida] (antivirus), switchAdminTab (+6 more)

### Community 13 - "Tests de noticias y fuentes"
Cohesion: 0.15
Nodes (4): descargar_falso(), descargar(), FuentesHvacSanitariaTests, NoticiasTests

### Community 14 - "Vistas de proyectos y control de obra"
Cohesion: 0.14
Nodes (9): accion_etapa(), control_proyecto(), descargar_documento(), diagrama_proyecto(), firmas_proyectos(), _proyectos_editables(), proyectos_visibles(), ClienteExistenteForm (+1 more)

### Community 15 - "Verificación en dos pasos (TOTP)"
Cohesion: 0.15
Nodes (7): clave_fallos(), nuevo_secreto(), paso_valido(), qr_svg(), usar_codigo(), activar_2fa(), _codigo_correcto()

### Community 16 - "Django Admin de usuarios"
Cohesion: 0.12
Nodes (6): CustomUserChangeForm, EmpresaAdmin, reiniciar_2fa(), ResumenHashWidget, EmpresaForm, Meta

### Community 17 - "Migraciones de datos (proyectos)"
Cohesion: 0.11
Nodes (8): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration

### Community 18 - "Tests de documentos y páginas por rol"
Cohesion: 0.11
Nodes (4): AutenticacionTests, DocumentosTests, empresa(), PaginasPorRolTests

### Community 19 - "Tabla Cliente y backend de login"
Cohesion: 0.13
Nodes (3): ClienteBackend, Cliente, Meta

### Community 20 - "Login y límite de intentos"
Cohesion: 0.19
Nodes (8): ip_cliente(), registrar(), superado(), enviar_verificacion(), _iniciar_sesion(), vista_2fa(), vista_login(), contacto()

### Community 21 - "Antivirus ClamAV"
Cohesion: 0.16
Nodes (5): AntivirusNoDisponible, escanear(), validar_sin_virus(), Migration, AntivirusTests

### Community 24 - "Tests de seguridad y antispam"
Cohesion: 0.18
Nodes (4): AntispamContactoTests, datos_contacto(), InyeccionYXSSTests, ts()

### Community 25 - "Dashboard y curaduría de noticias"
Cohesion: 0.15
Nodes (5): dashboard(), actualizado(), todas(), ActualizacionAutomaticaTests, curar_noticia()

### Community 26 - "SuperAdmin de demostración"
Cohesion: 0.19
Nodes (7): cambiar_vista(), contexto(), cuenta(), cuenta_principal(), _marcar_sesion(), nombres(), sesion_superadmin()

### Community 27 - "Migraciones iniciales"
Cohesion: 0.12
Nodes (7): Migration, Migration, Migration, Migration, Migration, Migration, Migration

### Community 28 - "Peticiones y borrado de chats"
Cohesion: 0.15
Nodes (4): Peticion, Meta, purgar_chats(), BorradoChatsTests

### Community 29 - "Dependencias (requirements)"
Cohesion: 0.13
Nodes (15): argon2-cffi 25.1.0 (password hashing), Celery 5.6.3, Django 5.2.17, django-environ 0.14.0, Django REST Framework 3.18.2, gunicorn 26.2.0, Pillow 13.0.0, psycopg2-binary 2.9.12 (PostgreSQL) (+7 more)

### Community 30 - "AppConfigs"
Cohesion: 0.13
Nodes (4): AsistenteConfig, ProyectosConfig, UsuariosConfig, WebConfig

### Community 31 - "Tests base (TestCase)"
Cohesion: 0.13
Nodes (6): LimpiarMarkdownTests, BitacoraTests, ClienteSinSubidaTests, TestCase, CabecerasTests, SeguridadApiYProxyTests

### Community 32 - "Formularios de cuentas"
Cohesion: 0.17
Nodes (6): ClienteEditarForm, Meta, EdicionCuentaMixin, NuevaPasswordMixin, PersonalEditarForm, Meta

### Community 36 - "Panel admin y tablas de cuentas"
Cohesion: 0.16
Nodes (10): Etiquetas data-label para .tabla-responsive, Asignar cliente a solicitud (nuevo o existente), Archivados, Auditoria Documental, Curaduria de Noticias, Empresas Mandantes, Gestion de Usuarios, Registro de Actividad (+2 more)

### Community 37 - "Migraciones de esquema"
Cohesion: 0.17
Nodes (5): Migration, Migration, Migration, Migration, Migration

### Community 38 - "Solicitudes de proyecto"
Cohesion: 0.17
Nodes (4): SolicitudPortalForm, Meta, SolicitudProyecto, Meta

### Community 39 - "Plantillas internas (base_usuarios)"
Cohesion: 0.22
Nodes (3): _campos_form.html (render generico de campos de form), Bloqueo temporal por intentos fallidos de login, Alternar vista Lista/Diagrama

### Community 40 - "Chat de petición (JS)"
Cohesion: 0.33
Nodes (10): abrirMenu, cargar, cerrarMenus, construir, editar, eliminarParaMi, eliminarParaTodos, enviar (+2 more)

### Community 41 - "Cliente LLM (Groq)"
Cohesion: 0.23
Nodes (4): completar(), limpiar_markdown(), LLMError, LLMNoConfigurado

### Community 42 - "Noticias Ley Chile y SEC"
Cohesion: 0.23
Nodes (6): actualizar(), leyes_relevantes(), noticias_rss(), noticias_sec(), _oracion(), _texto_html()

### Community 43 - "Bandeja de peticiones"
Cohesion: 0.18
Nodes (6): PeticionBorrada, Meta, _bandeja(), con_no_leidas(), peticiones_no_leidas(), sin_borradas()

### Community 44 - "Páginas públicas (inicio/servicios)"
Cohesion: 0.23
Nodes (11): Sinergi technical specialties (Eléctrica, Incendio/PCI, HVAC, Sanitaria, Seguridad electrónica), pagina_inicio.html (home page), Full-screen specialties carousel (ESPECIALIDADES, goTo, loop autoplay), Clients marquee (MARQUEE list), Animated hero counters (data-contar, total_proyectos), Rotating hero phrases slider (7s, verFrase), Hero with animated meshing Sinergi logo gears (SVG), Interactive SVG coordination plan (elec/pci/hvac/san/seg layers) (+3 more)

### Community 45 - "Contexto de plantillas y NoticiaOculta"
Cohesion: 0.20
Nodes (4): ajustes(), _version_css(), NoticiaOculta, Meta

### Community 46 - "Asistente IA y ayuda pública"
Cohesion: 0.20
Nodes (11): Groq LLM API, Alta de cuenta por enlace de activacion (sin registro abierto), _asistente_cliente.html (burbuja asistente IA), abrir(), burbuja(), iniciar(), preguntar(), url asistente:chat_cliente (/api/chat/cliente/) (+3 more)

### Community 47 - "Plantillas de proyecto y fases"
Cohesion: 0.24
Nodes (10): Fase / Subfase (estados PENDIENTE, EN_CURSO, COMPLETADA), Proyecto (modelo), Proyecto.actualizaciones (registro de avance), _archivados.html (tabla de archivados), url proyectos:archivo (restaurar/eliminar), _bitacora.html (bitacora de avance, ultimas 5), _diagrama_fases.html (diagrama de fases y subfases), _ficha_proyecto.html (ficha de la obra) (+2 more)

### Community 50 - "Ventana sobrepuesta (vistas)"
Cohesion: 0.27
Nodes (8): fase_form(), _siguiente_orden(), solicitar_proyecto(), subfase_form(), _volver_control(), _abre_en_ventana(), ventana_interna(), envoltura()

### Community 51 - "Layout público y contacto"
Cohesion: 0.22
Nodes (8): base_paginas.html (public site layout), Shared footer (contact data, site map), Mobile menu (positioned under shrinking header, closes on Esc/outside click), Portal login modal (#portal-dialog), Site header and main navigation (data-page active state), pagina_contacto.html (Contacto page), 3-step attention process (contact, technical evaluation, account activation), Scrollspy for header nav (data-spy)

### Community 52 - "Parciales de peticiones y modales"
Cohesion: 0.20
Nodes (6): _estado_peticion.html (selector estado de peticion, solo personal), url proyectos:estado_peticion, _modal_observar.html (modal solicitar correccion de documento), _modal_portafolio.html (publicar proyecto en portafolio web), url proyectos:portafolio, url proyectos:nueva_peticion

### Community 53 - "Formularios de fases"
Cohesion: 0.25
Nodes (5): EtapaForm, FaseForm, Meta, SubfaseForm, Meta

### Community 55 - "Ventana sobrepuesta (plantillas)"
Cohesion: 0.31
Nodes (5): postMessage sinergi:cerrar-ventana y campo _ventana=1, Polling badge peticiones no leidas (30 s), URL proyectos:peticiones_no_leidas, abrir() ventana iframe, refrescarBandeja()

### Community 57 - "Usuario único entre tablas"
Cohesion: 0.22
Nodes (4): DatosPerfilForm, Meta, UsuarioUnicoMixin, nombre_usuario_ocupado()

### Community 62 - "Formularios de alta de cuentas"
Cohesion: 0.25
Nodes (4): ClienteCrearForm, Meta, PersonalCrearForm, Meta

### Community 69 - "Respaldos automáticos"
Cohesion: 0.52
Nodes (6): generar(), log(), PGPASSWORD, respaldar(), semanal(), respaldo.sh script

### Community 70 - "Catálogo de proyectos y TDD"
Cohesion: 0.33
Nodes (7): Technical Due Diligence (TDD) service, Projects / TDD tabs (renderProjList), esc() HTML escaping of panel-written text (XSS guard), Historical PROYECTOS + TDD catalog data, portafolio json_script (finished projects published from panel), renderProjects(), TDD findings categorized by urgency (Inmediato, Mediano, Largo plazo/CAPEX)

### Community 71 - "Contexto del chatbot"
Cohesion: 0.60
Nodes (4): _bloque_proyecto(), construir_system_prompt(), _fecha(), proyectos_del_cliente()

### Community 73 - "Portafolio web"
Cohesion: 0.33
Nodes (3): PortafolioForm, Meta, portafolio_proyecto()

### Community 77 - "Revisión de solicitudes (admin)"
Cohesion: 0.40
Nodes (5): asignar_cliente_solicitud(), gestionar_archivo(), rechazar_solicitud(), _solo_admin(), _volver_solicitudes()

### Community 78 - "API de mensajes en vivo"
Cohesion: 0.40
Nodes (4): mensajes_peticion(), autor(), datos(), _mensajes_visibles()

### Community 80 - "Paneles en vivo (polling)"
Cohesion: 0.40
Nodes (3): URL proyectos:firmas, refrescar() reemplazo data-vivo, revisar() polling de firmas

### Community 90 - "Página Quiénes Somos"
Cohesion: 0.50
Nodes (4): pagina_nosotros.html (Quiénes Somos page), Company history (founded 2006, Sinergi Ingeniería Ltda.), Sinergi mission and vision, Institutional values (Respeto, Ética, Adaptabilidad, Sencillez)

### Community 95 - "Grupo menor 95"
Cohesion: 1.00
Nodes (3): Email notice context (titulo, parrafos, detalle, boton, sitio), aviso.html (HTML email notice template), aviso.txt (plain-text email notice template)

### Community 96 - "Grupo menor 96"
Cohesion: 1.00
Nodes (3): Sinergi Logo (sinergi-logo.png), Red/gray gear emblem (logo mark), SINERGI Engineering & Consultancy (brand)

## Knowledge Gaps
- **55 isolated node(s):** `url proyectos:archivo (restaurar/eliminar)`, `_boton_etapa.html (boton accion de etapa)`, `url proyectos:etapa`, `_campos_form.html (render generico de campos de form)`, `url proyectos:estado_peticion` (+50 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 566 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **57 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Proyecto` connect `Modelo Proyecto y avance` to `Tests de 2FA, perfil y separación`, `Avisos por correo (notificaciones)`, `Admin de proyectos, fases y mensajes`, `Vistas web, seguridad y asistente`, `Suites de tests por app`, `Modelos y formularios de proyectos`, `Registro de actividad y gestión`, `Modelo de usuarios, empresa y superadmin`, `Vistas de proyectos y control de obra`, `Tests de documentos y páginas por rol`, `Antivirus ClamAV`, `Tests editar/eliminar mensajes`, `Tests de seguridad y antispam`, `Dashboard y curaduría de noticias`, `Tests base (TestCase)`, `URLs y vistas de usuarios`, `Tests de peticiones`, `Tests de diagrama y perfiles`, `Tests del asistente IA`, `Archivado`, `Tests del estado en vivo`, `Tests de solicitudes`, `Tests SuperAdmin`, `Tests de archivado`, `Tests de control de obra`, `Contexto del chatbot`, `Comando crear_superadmin`, `Portafolio web`, `Tests ficha y bitácora`, `Tests de portafolio`, `Tests de ventana`, `Formulario de petición`, `Tests de solicitud portal`, `Portada y portafolio público`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Cliente` (e.g. with `AsistenteClienteTests` and `PeticionForm`) actually correct?**
  _`Cliente` has 40 INFERRED edges - model-reasoned connections that need verification._
- **What connects `url proyectos:archivo (restaurar/eliminar)`, `_boton_etapa.html (boton accion de etapa)`, `url proyectos:etapa` to the rest of the system?**
  _55 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Tests de 2FA, perfil y separación` be split into smaller, more focused modules?**
  _Cohesion score 0.05370101596516691 - nodes in this community are weakly interconnected._
- **Why does `Cliente` connect `Tabla Cliente y backend de login` to `Tests de 2FA, perfil y separación`, `Avisos por correo (notificaciones)`, `Suites de tests por app`, `Mi perfil (foto, 2FA, correo)`, `Modelos y formularios de proyectos`, `Registro de actividad y gestión`, `Modelo de usuarios, empresa y superadmin`, `Vistas de proyectos y control de obra`, `Django Admin de usuarios`, `Tests de documentos y páginas por rol`, `Antivirus ClamAV`, `Tests editar/eliminar mensajes`, `Tests de seguridad y antispam`, `Dashboard y curaduría de noticias`, `SuperAdmin de demostración`, `Peticiones y borrado de chats`, `Tests base (TestCase)`, `Formularios de cuentas`, `URLs y vistas de usuarios`, `Tests de peticiones`, `Tests de diagrama y perfiles`, `Tests del asistente IA`, `Tests de curaduría`, `Tests del estado en vivo`, `Tests de solicitudes`, `Formularios de alta de cuentas`, `Validación RUT`, `Tests SuperAdmin`, `Tests de archivado`, `Tests de control de obra`, `Comando crear_superadmin`, `Tests ficha y bitácora`, `Tests de portafolio`, `Tests de ventana`, `Revisión de solicitudes (admin)`, `Formulario de petición`, `Tests de solicitud portal`, `Modelo Perfil`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `Proyecto` (e.g. with `proyectos_del_cliente()` and `AsistenteClienteTests`) actually correct?**
  _`Proyecto` has 37 INFERRED edges - model-reasoned connections that need verification._
- **Should `Avisos por correo (notificaciones)` be split into smaller, more focused modules?**
  _Cohesion score 0.06693877551020408 - nodes in this community are weakly interconnected._