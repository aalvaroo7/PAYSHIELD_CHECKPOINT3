# DATABASE.md --- Modelo de datos

## 1. Objetivo

Definir un esquema relacional pequeño para el MVP de PayShield.
PostgreSQL será la fuente persistente de verdad.

## 2. Convenciones

-   PK: UUID.
-   Fechas: `TIMESTAMPTZ`, almacenadas en UTC.
-   Importes: `NUMERIC(12,2)`.
-   IBAN: normalizado a mayúsculas y sin espacios antes de comparar.
-   Las entidades de negocio pertenecen a una organización.
-   Las claves foráneas deben proteger la integridad referencial.
-   No almacenar contraseñas en texto plano.
-   No almacenar datos bancarios reales en entornos de prueba.

## 3. Entidades

### organizations

  Campo        Tipo           Restricción
  ------------ -------------- -------------
  id           UUID           PK
  name         VARCHAR(120)   NOT NULL
  created_at   TIMESTAMPTZ    NOT NULL

### users

  Campo             Tipo           Restricción
  ----------------- -------------- ------------------------------------
  id                UUID           PK
  organization_id   UUID           FK organizations, NOT NULL
  full_name         VARCHAR(120)   NOT NULL
  email             VARCHAR(255)   NOT NULL
  password_hash     TEXT           NOT NULL
  role              ENUM/VARCHAR   ADMIN, OPERATOR, APPROVER, AUDITOR
  is_active         BOOLEAN        NOT NULL, default true
  created_at        TIMESTAMPTZ    NOT NULL

Restricción: `UNIQUE (organization_id, email)`.

### suppliers

  Campo                    Tipo           Restricción
  ------------------------ -------------- ----------------------------
  id                       UUID           PK
  organization_id          UUID           FK organizations, NOT NULL
  supplier_code            VARCHAR(40)    NOT NULL
  legal_name               VARCHAR(180)   NOT NULL
  contact_email            VARCHAR(255)   NULL
  bank_account_holder      VARCHAR(180)   NOT NULL
  bank_iban                VARCHAR(34)    NOT NULL, normalizado
  bank_verified_at         TIMESTAMPTZ    NULL
  bank_verified_by         UUID           FK users, NULL
  bank_verification_note   TEXT           NULL
  is_active                BOOLEAN        NOT NULL, default true
  created_at               TIMESTAMPTZ    NOT NULL
  updated_at               TIMESTAMPTZ    NOT NULL

Restricción: `UNIQUE (organization_id, supplier_code)`.

`bank_verified_at IS NULL` significa que la cuenta no está verificada
internamente. La verificación es una declaración documentada por un
usuario autorizado, no una confirmación bancaria.

### payment_requests

  Campo                 Tipo            Restricción
  --------------------- --------------- --------------------------------
  id                    UUID            PK
  organization_id       UUID            FK organizations, NOT NULL
  supplier_id           UUID            FK suppliers, NOT NULL
  invoice_number        VARCHAR(80)     NOT NULL
  amount                NUMERIC(12,2)   NOT NULL, \> 0
  currency              CHAR(3)         NOT NULL, MVP EUR
  due_date              DATE            NOT NULL
  beneficiary_name      VARCHAR(180)    NOT NULL
  beneficiary_iban      VARCHAR(34)     NOT NULL, normalizado
  description           TEXT            NULL
  is_urgent             BOOLEAN         NOT NULL, default false
  status                VARCHAR(30)     NOT NULL
  risk_score            SMALLINT        NULL, 0..100
  risk_level            VARCHAR(10)     NULL: LOW/MEDIUM/HIGH
  risk_findings         JSONB           NOT NULL, default \[\]
  verification_status   VARCHAR(20)     NOT NULL, default NOT_REQUIRED
  verification_note     TEXT            NULL
  verified_by           UUID            FK users, NULL
  verified_at           TIMESTAMPTZ     NULL
  created_by            UUID            FK users, NOT NULL
  submitted_at          TIMESTAMPTZ     NULL
  reviewed_by           UUID            FK users, NULL
  reviewed_at           TIMESTAMPTZ     NULL
  rejection_reason      TEXT            NULL
  created_at            TIMESTAMPTZ     NOT NULL
  updated_at            TIMESTAMPTZ     NOT NULL

Estados: - `DRAFT` - `PENDING_APPROVAL` - `APPROVED` - `REJECTED`

Estados de verificación: - `NOT_REQUIRED` - `PENDING` - `CONFIRMED` -
`FAILED`

Índices recomendados: - `(organization_id, status)` -
`(organization_id, created_at)` -
`(organization_id, supplier_id, invoice_number)`

La detección de duplicados debe excluir la propia solicitud cuando se
reevalúe.

### audit_logs

  Campo             Tipo          Restricción
  ----------------- ------------- ----------------------------------------
  id                UUID          PK
  organization_id   UUID          FK organizations, NOT NULL
  actor_user_id     UUID          FK users, NULL para eventos de sistema
  action            VARCHAR(60)   NOT NULL
  entity_type       VARCHAR(60)   NOT NULL
  entity_id         UUID          NOT NULL
  metadata          JSONB         NOT NULL, default {}
  created_at        TIMESTAMPTZ   NOT NULL

El `metadata` no debe incluir contraseñas, tokens ni IBAN completos. La
aplicación no ofrecerá endpoints de actualización o borrado de
auditoría.

## 4. Relaciones

``` mermaid
erDiagram
    ORGANIZATIONS ||--o{ USERS : contains
    ORGANIZATIONS ||--o{ SUPPLIERS : owns
    ORGANIZATIONS ||--o{ PAYMENT_REQUESTS : owns
    ORGANIZATIONS ||--o{ AUDIT_LOGS : records
    SUPPLIERS ||--o{ PAYMENT_REQUESTS : receives
    USERS ||--o{ PAYMENT_REQUESTS : creates
    USERS ||--o{ PAYMENT_REQUESTS : reviews
    USERS ||--o{ AUDIT_LOGS : performs
```

## 5. Integridad y reglas

-   Un usuario solo puede operar sobre recursos de su organización.
-   `payment_requests.organization_id` debe coincidir con la
    organización del proveedor asociado.
-   El backend debe validar esa coincidencia antes de guardar.
-   El importe debe ser positivo.
-   La moneda del MVP es EUR.
-   `risk_score` debe estar entre 0 y 100.
-   Una solicitud en estado terminal no puede aprobarse o rechazarse
    otra vez.
-   El creador no puede ser `reviewed_by` ni `verified_by`.
-   Las actualizaciones de estado deben generar un registro de auditoría
    en la misma transacción cuando sea posible.

## 6. Migraciones

-   Crear y modificar el esquema mediante Alembic.
-   No modificar manualmente una base compartida sin migración.
-   Las migraciones deben poder ejecutarse desde una base vacía.
-   Probar el proceso de migración antes de la entrega.
-   No borrar datos para resolver un conflicto de migración sin
    autorización del equipo.

## 7. Datos de demostración

Usar empresas, personas e IBAN ficticios claramente identificados como
datos de prueba. No copiar facturas ni datos bancarios reales.
