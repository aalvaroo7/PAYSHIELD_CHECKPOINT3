# API_CONTRACT.md --- Contrato de API REST

## 1. Convenciones

-   Base path: `/api/v1`.
-   Formato: JSON.
-   IDs: UUID.
-   Autenticación: Bearer token.
-   Fechas: ISO 8601 en UTC.
-   Importes: cadenas decimales en JSON para evitar pérdida de
    precisión.
-   Moneda del MVP: EUR.
-   Los recursos siempre se limitan a la organización del usuario
    autenticado.
-   No devolver IBAN completo en respuestas de consulta; utilizar
    valores enmascarados.

Los contratos siguientes son la referencia inicial. Si se cambia un
endpoint o un campo, actualizar este archivo antes de integrar frontend
y backend.

## 2. Formato de error

``` json
{
  "error": {
    "code": "PAYMENT_NOT_APPROVABLE",
    "message": "La solicitud requiere una verificación independiente.",
    "details": {}
  }
}
```

Códigos HTTP esperados: - `200`: operación correcta. - `201`: recurso
creado. - `400`: transición o petición no válida. - `401`: no
autenticado. - `403`: rol o permiso insuficiente. - `404`: recurso
inexistente o no accesible dentro de la organización. - `409`: conflicto
de estado o duplicidad. - `422`: validación de entrada. - `500`: error
inesperado, sin detalles internos.

## 3. Autenticación

### POST `/auth/login`

Request:

``` json
{
  "email": "operator@demo.local",
  "password": "DemoPassword-OnlyForLocal"
}
```

Response:

``` json
{
  "access_token": "<token>",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "full_name": "Operador Demo",
    "email": "operator@demo.local",
    "role": "OPERATOR",
    "organization_id": "uuid"
  }
}
```

### GET `/auth/me`

Devuelve el usuario autenticado y su organización/rol.

## 4. Dashboard

### GET `/dashboard/summary`

Permisos: cualquier usuario autenticado de la organización.

Response:

``` json
{
  "pending_approval": 4,
  "approved": 12,
  "rejected": 2,
  "high_risk_pending": 1
}
```

Los valores son ilustrativos, no datos reales.

## 5. Proveedores

### GET `/suppliers`

Permisos: ADMIN, OPERATOR, APPROVER, AUDITOR.

Query opcional: `search`, `limit`, `offset`.

Response:

``` json
{
  "items": [
    {
      "id": "uuid",
      "supplier_code": "SUP-001",
      "legal_name": "Proveedor Demo S.L.",
      "bank_account_holder": "Proveedor Demo S.L.",
      "bank_iban_masked": "ES** **** **** **** **** 1234",
      "bank_verified": true,
      "is_active": true
    }
  ],
  "total": 1
}
```

### POST `/suppliers`

Permisos: ADMIN.

Request:

``` json
{
  "supplier_code": "SUP-001",
  "legal_name": "Proveedor Demo S.L.",
  "contact_email": "contacto@example.invalid",
  "bank_account_holder": "Proveedor Demo S.L.",
  "bank_iban": "ES0000000000000000000000"
}
```

La cuenta comienza sin verificación interna, salvo que el flujo aprobado
del equipo establezca una verificación inicial explícita. Los IBAN de
ejemplo deben ser sintéticos.

### GET `/suppliers/{supplier_id}`

Permisos: usuarios autenticados de la organización.

### PATCH `/suppliers/{supplier_id}`

Permisos: ADMIN. Cambios relevantes deben generar auditoría. El cambio
de cuenta bancaria en el MVP debe quedar identificado como cambio
sensible. Si se implementa el flujo P1 de cambio independiente, usar sus
endpoints específicos en lugar de modificar directamente el IBAN.

### POST `/suppliers/{supplier_id}/verify-bank-account`

Permisos: ADMIN o APPROVER; el actor no puede ser quien registró la
cuenta si se puede identificar ese dato.

Request:

``` json
{
  "verification_method": "KNOWN_CONTACT_CHANNEL",
  "note": "Comprobación simulada realizada con el contacto previamente registrado."
}
```

Response: proveedor con `bank_verified: true`, sin revelar IBAN
completo.

La aplicación registra la declaración del usuario; no contacta con el
banco.

## 6. Solicitudes de pago

### GET `/payment-requests`

Permisos: usuarios autenticados de la organización.

Query opcional: `status`, `risk_level`, `supplier_id`, `limit`,
`offset`.

Response:

``` json
{
  "items": [
    {
      "id": "uuid",
      "supplier_id": "uuid",
      "supplier_name": "Proveedor Demo S.L.",
      "invoice_number": "F-2026-001",
      "amount": "8500.00",
      "currency": "EUR",
      "status": "PENDING_APPROVAL",
      "risk_score": 70,
      "risk_level": "HIGH",
      "verification_status": "PENDING",
      "beneficiary_iban_masked": "ES** **** **** **** **** 1234",
      "created_at": "2026-12-17T10:00:00Z"
    }
  ],
  "total": 1
}
```

### POST `/payment-requests`

Permisos: ADMIN u OPERATOR.

Request:

``` json
{
  "supplier_id": "uuid",
  "invoice_number": "F-2026-001",
  "amount": "8500.00",
  "currency": "EUR",
  "due_date": "2026-12-31",
  "beneficiary_name": "Proveedor Demo S.L.",
  "beneficiary_iban": "ES0000000000000000000000",
  "description": "Factura de servicios",
  "is_urgent": false
}
```

Response: solicitud en estado `DRAFT`. El backend normaliza el IBAN y
valida la organización del proveedor.

### GET `/payment-requests/{request_id}`

Permisos: usuarios de la organización.

### POST `/payment-requests/{request_id}/submit`

Permisos: creador autorizado o ADMIN, según la política aprobada.

Efectos: - Comprueba que el estado es `DRAFT`. - Ejecuta el motor de
riesgo en backend. - Almacena puntuación, nivel y hallazgos. - Establece
`PENDING_APPROVAL`. - Si el riesgo es alto, establece
`verification_status: PENDING`. - Registra auditoría.

### POST `/payment-requests/{request_id}/verification`

Permisos: APPROVER o ADMIN. El actor no puede ser el creador.

Request:

``` json
{
  "result": "CONFIRMED",
  "verification_method": "KNOWN_CONTACT_CHANNEL",
  "note": "Se comprobó la información por un canal de contacto independiente."
}
```

Valores de `result`: `CONFIRMED` o `FAILED`.

La nota debe explicar qué se verificó. No adjuntar ni almacenar datos
sensibles innecesarios.

### POST `/payment-requests/{request_id}/approve`

Permisos: APPROVER o ADMIN.

Request:

``` json
{
  "note": "Revisada conforme al procedimiento interno."
}
```

Reglas: - Estado actual `PENDING_APPROVAL`. - El actor no es el
creador. - Si el riesgo es alto, `verification_status` debe ser
`CONFIRMED`. - Si se cumplen las reglas, cambia a `APPROVED` y registra
auditoría.

### POST `/payment-requests/{request_id}/reject`

Permisos: APPROVER o ADMIN.

Request:

``` json
{
  "reason": "La información del beneficiario no ha podido verificarse."
}
```

Reglas: - Estado actual `PENDING_APPROVAL`. - El actor no es el
creador. - Motivo obligatorio. - Cambia a `REJECTED` y registra
auditoría.

## 7. Auditoría

### GET `/audit-logs`

Permisos: ADMIN, APPROVER, AUDITOR.

Query opcional: `entity_type`, `entity_id`, `action`, `limit`, `offset`.

Response:

``` json
{
  "items": [
    {
      "id": "uuid",
      "actor": "Aprobador Demo",
      "action": "PAYMENT_APPROVED",
      "entity_type": "payment_request",
      "entity_id": "uuid",
      "created_at": "2026-12-17T11:00:00Z",
      "metadata": {
        "previous_status": "PENDING_APPROVAL",
        "new_status": "APPROVED"
      }
    }
  ],
  "total": 1
}
```

No devolver datos sensibles completos en `metadata`.

## 8. Salud

### GET `/health`

Sin autenticación. Devuelve estado básico de la aplicación. No debe
revelar configuración, secretos ni información interna.

## 9. Reglas comunes de API

-   Validar rol y organización en cada operación.
-   No confiar en `organization_id`, `created_by`, `risk_score` o `role`
    enviados por el cliente.
-   El backend obtiene identidad y organización del token autenticado.
-   El backend calcula `risk_score`, `risk_level` y `risk_findings`.
-   El backend determina quién es el creador y quién revisa.
-   Los errores deben seguir el formato común.
-   La respuesta nunca debe incluir hashes de contraseña ni tokens
    ajenos.
