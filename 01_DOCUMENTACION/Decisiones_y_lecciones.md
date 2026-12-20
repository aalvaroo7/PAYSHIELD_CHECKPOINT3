# Decisiones y lecciones aprendidas

Al implementar el MVP encontramos situaciones que los documentos 02 (Requirements Specification) y 04 (Logical Architecture) no resolvían o resolvían de forma contradictoria. Este registro recoge qué detectamos, qué regla añadimos y qué aprendimos.

Los fallos descritos se detectaron durante el desarrollo, al contrastar la especificación con el código. No son incidentes ocurridos con usuarios ni datos reales.

## Resumen

| ID | Fecha | Regla añadida | Documento afectado |
|---|---|---|---|
| DL-01 | 20/12/2026 | Una factura rechazada puede volver a presentarse | 02: BR-07, FR-RISK-04, FR-PAY-04; 04: R03 |
| DL-02 | 20/12/2026 | Una solicitud bloqueada puede rechazarse | 02: FR-APR-04, tabla 9.2; 04: tabla 8.2 |
| DL-03 | 20/12/2026 | La solicitud se vuelve a evaluar antes de cada aprobación | 02: FR-APR-01, FR-PAY-06; 04: tabla 8.2 |
| DL-04 | 20/12/2026 | Las aprobaciones exigidas nunca disminuyen tras el envío | 02: BR-08, FR-CONF-01 |
| DL-05 | 20/12/2026 | El email de un usuario es único en toda la plataforma | 02: FR-AUTH-01, FR-USER-01; 05: modelo de datos |
| DL-06 | 20/12/2026 | La sesión viaja en una cookie `HttpOnly`, no en `localStorage` | 05: sección 8 |
| DL-07 | 20/12/2026 | Los IBAN se guardan cifrados y se comparan por su huella | 02: NFR-SEC-06; 05: sección 7 |

## DL-01 — Volver a presentar una factura rechazada

- **Problema:** FR-PAY-04 indica que una solicitud con errores se rechaza y se crea otra. R03 prohibía siempre repetir proveedor y número de factura, así que la solicitud corregida también se rechazaba por duplicada.
- **Regla:** R03 solo tiene en cuenta las solicitudes que no están rechazadas.
- **Implementación:** índice único parcial en PostgreSQL (`uq_payment_requests_live_invoice`), que también cubre dos altas simultáneas.
- **Prueba:** `test_rejected_invoice_can_be_presented_again`.
- **Lección:** una restricción de unicidad debe definirse junto con el ciclo de vida de la entidad.

## DL-02 — Rechazar una solicitud bloqueada

- **Problema:** una solicitud enviada con el IBAN mal escrito quedaba bloqueada sin salida: no podía editarse, aprobarse ni rechazarse, y además impedía presentar de nuevo la factura.
- **Regla:** un `APPROVER` distinto del creador puede rechazar, con motivo, una solicitud `BLOCKED`. Sigue sin poder aprobarla.
- **Implementación:** `reject_request` en `backend/app/services/approvals.py`.
- **Prueba:** `test_mistyped_iban_is_corrected_by_rejecting_and_presenting_again`.
- **Lección:** en una máquina de estados, cada estado no final necesita una salida también cuando el error es humano.

## DL-03 — Evaluar de nuevo antes de aprobar

- **Problema:** el riesgo solo se calculaba al enviar. Si la cuenta verificada del proveedor cambiaba mientras la solicitud esperaba, podía aprobarse un pago a una cuenta ya sustituida.
- **Regla:** cada intento de aprobación repite la evaluación con los datos actuales. Si aparece un bloqueo, la aprobación no se registra y la solicitud pasa a `BLOCKED`. Las aprobaciones anteriores se conservan, porque el contenido de la solicitud no cambia.
- **Implementación:** `approve_request`, con la solicitud y el proveedor bloqueados en la base de datos durante la operación.
- **Pruebas:** `test_account_change_while_waiting_blocks_the_approval` y `test_first_approval_survives_a_temporary_block`.
- **Lección:** un control de seguridad debe comprobarse en el momento de la decisión, no solo al principio del proceso.

## DL-04 — El umbral no relaja solicitudes en curso

- **Problema:** al repetir la evaluación (DL-03) se usa el umbral vigente. Subirlo con una solicitud pendiente habría reducido sus aprobaciones de dos a una y permitido eludir el doble control.
- **Regla:** tras el envío, las aprobaciones exigidas pueden aumentar, pero no disminuir.
- **Implementación:** parámetro `minimum_approvals` del motor de riesgo.
- **Prueba:** `test_changing_the_threshold_never_relaxes_a_pending_request`.
- **Lección:** al añadir una regla hay que revisar cómo interactúa con las que ya existen; esta se detectó al diseñar la anterior.

## DL-05 — Email único entre organizaciones

- **Problema:** el email solo era único dentro de cada organización, pero el inicio de sesión no pregunta a cuál pertenece el usuario. Con el mismo email en dos empresas, ninguna de las dos cuentas podía entrar.
- **Regla:** un email identifica a una sola cuenta en toda la plataforma. Si no está disponible, el mensaje no indica dónde se usa.
- **Implementación:** migración `0004_unique_user_email`. Se guarda en minúsculas.
- **Prueba:** `test_email_is_unique_across_organizations`.
- **Lección:** el aislamiento entre empresas también afecta a la identidad: conviene decidir qué es único por empresa y qué lo es en todo el sistema.

## DL-06 — Sesión en una cookie protegida

- **Problema:** el token se guardaba en `localStorage`, que cualquier script de la página puede leer. El documento 05 lo desaconseja y pide registrar la decisión entre cookie y JWT.
- **Decisión:** se mantiene el JWT firmado, con expiración, dentro de una cookie `HttpOnly` y `SameSite=Strict` (y `Secure` si el frontend usa HTTPS). Como el navegador envía la cookie por sí solo, el backend rechaza los cambios que llegan desde otro origen.
- **Limitación:** cerrar sesión borra la cookie, pero un token copiado antes seguiría siendo válido hasta caducar (60 minutos por defecto). Desactivar al usuario sí lo invalida al momento.
- **Pruebas:** `test_session_lives_in_a_protected_cookie_until_logout` y `test_changes_from_foreign_pages_are_rejected`.
- **Lección:** resolver un riesgo puede abrir otro: pasar a cookies obliga a pensar en las peticiones desde otras páginas.

## DL-07 — Cifrado de los IBAN

- **Problema:** el IBAN se mostraba enmascarado, pero se guardaba en claro: una copia de la base de datos lo revelaba.
- **Decisión:** cifrado AES-256-GCM en la aplicación y huella HMAC-SHA-256, con otra clave, para comparar cuentas sin descifrarlas. Sin claves el backend no arranca; no existe un valor por defecto, porque el repositorio es público.
- **Implementación:** `backend/app/core/crypto.py` y migración `0005_encrypt_ibans`, que cifra lo ya guardado y puede deshacerse.
- **Limitaciones:** no hay rotación automática de claves. Las copias de seguridad anteriores a esta migración contienen los IBAN en claro.
- **Pruebas:** `test_database_never_stores_a_readable_iban` y `test_migration_encrypts_existing_accounts_and_can_be_undone`.
- **Lección:** enmascarar protege la pantalla; cifrar protege los datos. Son controles distintos y hacen falta los dos.

## Pendiente

Los PDF 02, 04 y 05 deben incorporar estas reglas antes de la entrega final. El texto propuesto para cada uno está en `Cambios_en_codigo_y_documentacion.md`. También conviene citarlas en el Testing Report y en la presentación.
