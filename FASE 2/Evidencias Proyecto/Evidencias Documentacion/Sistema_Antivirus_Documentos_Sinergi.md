# Pipeline de Validación y Antivirus de Documentos — Plataforma Sinergi

> **Documento:** Especificación Técnica de Seguridad Documental  
> **Proyecto:** Plataforma Web Integral Sinergi  
> **Componente:** Validación de Archivos y Antivirus  
> **Estado:** Línea base técnica cerrada — implementado  

## 1. Alcance y Contexto

El personal de Sinergi (empleados y administradores) sube a cada proyecto los archivos técnicos de la obra: planos DWG, documentos Word, hojas de cálculo Excel, imágenes y archivos PDF. El cliente los **descarga** desde su portal; en esta versión el cliente no sube documentos.

Para prevenir la suplantación de extensiones, el almacenamiento de scripts maliciosos y la distribución de malware hacia los clientes, cada archivo pasa por una validación en **4 capas antes de guardarse**: tres controles rápidos en Django y un análisis con el antivirus **ClamAV**. Un archivo que no supera las cuatro capas nunca se guarda ni llega al cliente. El análisis es rápido (0,74 s para un archivo de 10 MB) y, mientras se sube, la interfaz muestra una animación de carga ("Analizando…") y bloquea el botón para evitar envíos dobles.

## 2. Proceso de Validación en 4 Capas

```text
[Archivo subido por el personal]
               │
               ▼
   [Capa 1: Tamaño máximo 10 MB] ───(Supera límite)──────▶ [Rechazo con mensaje]
               │ (Válido)
               ▼
   [Capa 2: Formato permitido] ─────(Extensión no admitida)▶ [Rechazo con mensaje]
               │ (Válido)
               ▼
   [Capa 3: Contenido real] ────────(No coincide)──────────▶ [Rechazo con mensaje]
               │ (Válido)
               ▼
   [Capa 4: Antivirus ClamAV] ──────(Amenaza)──────────────▶ [Rechazo + log de seguridad]
               │                ──(ClamAV no responde)────▶ [Rechazo: "intenta en unos minutos"]
               │ (Limpio)
               ▼
   [Guardado en /media/ con nombre UUID → disponible para descarga protegida]
```

### Capa 1: Límite de Tamaño de Archivo

- **Ejecución:** síncrona, en el formulario de Django.
- **Regla:** máximo **10 MB** por archivo.
- **Objetivo:** evitar agotamiento de memoria y denegación de servicio (DoS) por subida de ficheros desproporcionados.

### Capa 2: Formatos Permitidos (lista blanca)

- **Ejecución:** síncrona en backend.
- **Regla:** solo se aceptan las extensiones autorizadas; cualquier otra (ejecutables, scripts, HTML, etc.) se rechaza.
- **Formatos autorizados:** PDF (`.pdf`), Word (`.doc`, `.docx`), Excel (`.xls`, `.xlsx`), planos CAD (`.dwg`) e imágenes (`.png`, `.jpg`, `.jpeg`).

### Capa 3: Inspección del Contenido Real ("magic bytes")

- **Ejecución:** síncrona, en memoria, antes de guardar.
- **Regla:** se leen los primeros bytes de la cabecera binaria del archivo y se comparan con la firma esperada para su extensión, impidiendo que un script o ejecutable renombrado (ejemplo: `script.sh` o `programa.exe` a `plano.pdf`) sea aceptado.

### Capa 4: Análisis Antivirus (ClamAV)

- **Ejecución:** síncrona, **antes de guardar** el archivo, como validador del campo `Documento.archivo` (cubre tanto la subida desde los paneles como Django Admin).
- **Regla:** el archivo se envía por red al demonio `clamd` del contenedor `clamav` mediante el protocolo **INSTREAM** (sin librerías adicionales).
- **Resultado Limpio:** el archivo se guarda en `/media/` con nombre aleatorio (UUID) y queda disponible para descarga.
- **Resultado con Amenaza:** la subida se rechaza ("El archivo fue bloqueado por el antivirus") y queda un aviso en el log de seguridad (`sinergi.seguridad`) con el nombre del archivo y la amenaza.
- **ClamAV no responde** (por ejemplo, recién arrancando): la subida se **rechaza** ("Intenta nuevamente en unos minutos") y se registra el error. Un documento sin analizar nunca llega al cliente.
- Al editar un documento, los archivos ya guardados no se vuelven a analizar.

## 3. Componentes de Infraestructura

- **Contenedor `web` (Django):** ejecuta las cuatro capas de validación y guarda el archivo.
- **Contenedor `clamav`:** imagen oficial `clamav/clamav:1.4`, con el demonio `clamd` escuchando en el puerto interno 3310 (solo alcanzable dentro de la red de Docker). Tarda unos 45 segundos en quedar listo al arrancar y usa cerca de 1 GB de RAM.
- **Volumen `clamav_firmas`:** guarda las firmas de virus, que se actualizan solas.
- **Volumen `/media/`:** directorio persistente donde se guardan los documentos aprobados, con permisos `0640`. No se sirve públicamente: toda descarga pasa por la vista `descargar_documento`, que exige sesión y permiso por rol y dueño. La descarga de varios documentos y la descarga en ZIP aplican el mismo permiso; el ZIP solo lo puede bajar quien lo pidió y se elimina después de una hora.
- **Configuración:** `CLAMAV_HOST` (por defecto `clamav`), `CLAMAV_PORT` (3310) y `CLAMAV_TIMEOUT` (30 s) en `.env`.

## 4. Diagrama de Flujo (PlantUML)

```plantuml
@startuml
autonumber
skinparam shadowing false
skinparam defaultFontName "Segoe UI", Arial, sans-serif

actor "Empleado / Admin" as user
participant "Django Web" as web
participant "Contenedor ClamAV\n(clamd :3310)" as clam
database "Volumen /media/\ny PostgreSQL" as storage

user -> web : Sube documento al proyecto
web -> web : 1. Valida tamaño (10 MB)
web -> web : 2. Valida formato permitido
web -> web : 3. Valida contenido real (magic bytes)

alt Falla una validación
    web -> user : Rechazo con el motivo
else Validaciones correctas
    web -> clam : Envía el archivo (INSTREAM)
    alt Limpio
        clam --> web : OK
        web -> storage : Guarda archivo (nombre UUID)\n+ referencia en PostgreSQL
        web -> user : Documento subido
    else Amenaza detectada
        clam --> web : FOUND (nombre de la amenaza)
        web -> web : Registra en log de seguridad
        web -> user : Rechazo: bloqueado por el antivirus
    else ClamAV no responde
        web -> web : Registra error
        web -> user : Rechazo: intentar en unos minutos
    end
end

@enduml
```

## 5. Criterios de Aceptación (QA)

- **CA-01 (Formatos no permitidos):** subir un archivo `.exe`, `.sh` o `.html` resulta en un rechazo con mensaje, sin crear registros en la base de datos ni escribir en `/media/`.
- **CA-02 (Contenido real):** un ejecutable, script o HTML renombrado como `.pdf` es detectado por la validación de cabecera y rechazado ("El contenido del archivo no corresponde a su extensión").
- **CA-03 (Tamaño):** un archivo de más de 10 MB se rechaza antes de llegar al antivirus.
- **CA-04 (Detección de malware):** la subida del archivo de prueba estándar EICAR es detectada por ClamAV (`Eicar-Test-Signature`), rechazada y registrada en el log de seguridad, sin guardarse.
- **CA-05 (Antivirus caído):** si ClamAV no responde, la subida se rechaza; ningún archivo sin analizar queda disponible.
- **CA-06 (Tiempo de respuesta):** el análisis de un archivo válido de 10 MB toma menos de 1 segundo (medido: 0,74 s).
- **CA-07 (Descarga protegida):** solo usuarios con sesión y permiso sobre el proyecto descargan sus documentos; cualquier otro recibe 404.
