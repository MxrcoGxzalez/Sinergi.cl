# Especificación Técnica: Sistema de Autenticación de Doble Factor (2FA) — Sinergi

> **Documento de Definición Técnica**  
> **Proyecto:** Plataforma Web Integral Sinergi  
> **Área:** Seguridad, Autenticación y Control de Acceso  
> **Estado:** Cerrado (Línea Base) — implementado  

---

## 1. Propósito y Contexto

El objetivo de esta implementación es proteger el acceso a datos sensibles y a la gestión operativa de los proyectos de ingeniería de Sinergi.  

El doble factor de autenticación actúa como una capa de defensa en profundidad contra la suplantación de identidad y los ataques de fuerza bruta: aunque alguien obtenga la contraseña, no puede entrar sin el código temporal que genera la app del usuario. Es especialmente importante para el personal interno, que tiene visibilidad de múltiples empresas, documentación técnica confidencial y administración del sistema.

---

## 2. Reglas de Negocio y Alcance por Rol

El 2FA es **opcional para todos los roles**: cada usuario lo activa desde **"Mi perfil"**. Para el personal se presenta como **muy recomendable**, por su nivel de acceso.

| Rol | ¿2FA? | Justificación Técnica y de Negocio |
| :--- | :---: | :--- |
| **Administrador** | **Opcional — muy recomendable** | Acceso a todos los proyectos, gestión de usuarios y empresas, archivado y registro de actividad. |
| **Empleado (empresa)** | **Opcional — muy recomendable** | Registro de proyectos, gestión de fases, revisión documental y comunicación con clientes. Accede a información privada de terceros. |
| **Cliente** | **Opcional** | Solo accede a sus propios proyectos, aislados. Puede activarlo para proteger su cuenta; la protección base es la contraseña con Argon2id y el bloqueo por fuerza bruta. |
| **Superusuario Django** | Se aplica el del login del sitio | Django Admin no tiene login propio: se entra por el login del sitio, por lo que el 2FA (si está activo) no se puede saltar. |

---

## 3. Arquitectura y Stack Tecnológico

La solución es **100% gratuita, local (self-hosted) y sin dependencia de pasarelas de SMS o APIs de pago**:

- **Motor Backend:** módulo propio `usuarios/dos_factores.py`, construido sobre **`pyotp`** (generación y validación TOTP).
- **Estándar:** **TOTP (Time-Based One-Time Password)** según RFC 6238: códigos de 6 dígitos que rotan cada 30 segundos.
- **Base de Datos:** PostgreSQL, en ambas tablas de usuarios (personal y clientes): `totp_secreto` (secreto base32; vacío = 2FA desactivado) y `totp_ultimo_paso` (último bloque de tiempo usado, para impedir la reutilización de un código).
- **Generador de QR:** **`qrcode`**, que renderiza la URI `otpauth://` como SVG dentro de la página (sin imágenes externas).
- **Compatibilidad Cliente:** cualquier aplicación móvil de autenticación gratuita estándar de la industria:
  - Google Authenticator
  - Microsoft Authenticator
  - Twilio Authy
  - Bitwarden / 1Password (TOTP)
- **Defensa contra fuerza bruta:** implementación propia (`sinergi/seguridad.py`) con contadores en Redis: 5 códigos incorrectos por cuenta bloquean el ingreso durante 15 minutos, igual que el bloqueo de contraseñas (5 fallos por IP + usuario o 20 por IP).
- **Tolerancia de reloj:** se acepta un bloque de 30 segundos de desfase hacia cada lado; un código ya aceptado no vale de nuevo aunque siga dentro de su ventana (anti *replay*).

---

## 4. Flujo de Funcionamiento Detallado

### 4.1. Activación (desde "Mi perfil")
Ocurre una vez por usuario, cuando decide activarlo:

1. El usuario inicia sesión y entra a **"Mi perfil" → Verificación en dos pasos**.
2. El backend genera un secreto aleatorio y lo guarda **solo en la sesión** mientras no se confirme.
3. La vista muestra un **código QR** con la URI de aprovisionamiento (`otpauth://totp/Sinergi:usuario?secret=...&issuer=Sinergi`).
4. El usuario escanea el QR con su app (Google Authenticator, Microsoft Authenticator, etc.).
5. La app comienza a generar códigos de 6 dígitos que rotan cada 30 segundos.
6. El usuario ingresa el código actual para confirmar la vinculación.
7. Si el código es válido, el secreto se guarda en su cuenta y el 2FA queda **activo**. La acción queda en el Registro de Actividad.

### 4.2. Inicio de Sesión Cotidiano (Doble Paso)

1. **Paso 1 (Credenciales):** el usuario ingresa su nombre de usuario y contraseña en el login único.
2. El sistema valida las credenciales contra el hash Argon2id (buscando primero en la tabla del personal y luego en la de clientes).
3. **Paso 2 (según el 2FA):**
   - **Sin 2FA activo:** la sesión se abre y el usuario va a su panel.
   - **Con 2FA activo:** la sesión **no se abre**; el sistema guarda un paso pendiente con vencimiento y redirige a `/usuarios/login/2fa/`.
4. El usuario abre su app y escribe el código de 6 dígitos.
5. El sistema valida el código contra el secreto de la cuenta y la ventana de tiempo, y lo marca como usado.
6. Si es válido, se abre la sesión y se redirige al panel del rol. Si falla 5 veces, la cuenta queda bloqueada 15 minutos.

### 4.3. Desactivación y pérdida del celular

- El propio usuario puede **desactivar** el 2FA desde "Mi perfil", confirmando con un código válido.
- Si el usuario **pierde su celular**, el **administrador** marca "Reiniciar 2FA" al editar la cuenta (o el superusuario usa la acción "Reiniciar 2FA" en Django Admin). El usuario vuelve a entrar con su contraseña y puede activarlo de nuevo desde su perfil.

---

## 5. Diagrama de Secuencia

```plantuml
@startuml
autonumber
skinparam shadowing false
skinparam defaultFontName "Segoe UI", Arial, sans-serif

actor "Usuario" as user
actor "App Móvil\n(Authenticator)" as app
participant "Django Web" as web
participant "dos_factores\n(pyotp)" as otp

== 1. Activación (opcional, desde Mi perfil) ==

user -> web : Mi perfil > Activar verificación en dos pasos
web -> otp : Genera secreto TOTP (en sesión)
otp --> web : URI otpauth:// → QR (SVG)
web -> user : Muestra código QR en pantalla

user -> app : Escanea el QR con la cámara
app -> user : Entrega código de 6 dígitos
user -> web : Ingresa código para confirmar
web -> otp : Valida código
otp --> web : OK (secreto guardado, 2FA activo)

== 2. Login Diario ==

user -> web : Ingresa usuario y contraseña
alt Sin 2FA activo
    web -> user : Acceso concedido a su panel
else Con 2FA activo
    web -> user : Pide código de 6 dígitos (/login/2fa/)
    user -> app : Revisa el código actual
    app -> user : Muestra código de 6 dígitos
    user -> web : Ingresa el código
    web -> otp : Valida código (anti reutilización)
    otp --> web : Válido
    web -> user : Acceso concedido a su panel
end

@enduml
```

---

## 6. Criterios de Aceptación (QA)

- **CA-01 (Opcional por rol):** un usuario de cualquier rol sin 2FA activo inicia sesión solo con usuario y contraseña.
- **CA-02 (Activación con confirmación):** el secreto solo queda guardado si el usuario confirma con un código válido; un código incorrecto no activa el 2FA.
- **CA-03 (Login en dos pasos):** con 2FA activo, la sesión no se abre hasta ingresar un código válido.
- **CA-04 (Anti reutilización):** un código ya aceptado no permite un segundo ingreso.
- **CA-05 (Bloqueo):** 5 códigos incorrectos bloquean el ingreso de esa cuenta durante 15 minutos.
- **CA-06 (Reinicio por pérdida):** tras "Reiniciar 2FA" por el administrador, el usuario entra solo con su contraseña y puede volver a activarlo.
