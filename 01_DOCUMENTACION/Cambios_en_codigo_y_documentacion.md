# PayShield: cambios en el código y en la documentación

**Fecha:** 20 de diciembre de 2026 · **Rama:** `feature/T-008-bank-accounts` · **Código descrito:** commit `9e60097`

Este documento sirve para dos cosas:

1. **Actualizar los PDF.** Las partes 2 a 4 indican qué hay que cambiar en cada uno, en qué página, qué texto poner y por qué.
2. **Saber qué se ha hecho en el código.** Las partes 1 y 5 a 7 resumen el estado, todos los cambios y lo que queda pendiente.

## Cómo usarlo

- Los PDF 01 a 05 están en inglés, así que el texto propuesto está en inglés y listo para pegar. El PDF de diagramas está en español.
- Las páginas son las **impresas en el pie** de cada PDF, no las del visor.
- Cada cambio tiene un código (`02-05` es el quinto cambio del documento 02) para poder repartirlo y marcarlo.
- Prioridad: **Alta**, el PDF contradice al producto. **Media**, falta información o está desfasada. **Baja**, es una mejora de redacción.
- Los motivos de las reglas nuevas están explicados en `Decisiones_y_lecciones.md`, con los códigos DL-01 a DL-07.

---

# 1. Resumen

## Qué funciona ya

El flujo principal está completo, con pantallas y con permisos validados en el backend: alta de proveedor, verificación de su cuenta por otra persona, solicitud de pago, evaluación de riesgo, aprobación simple o doble, rechazo y consulta del historial. También la gestión de usuarios, el umbral y los paneles con datos reales.

## Qué está hecho y qué falta

El backend y la aplicación están terminados para el alcance esencial del MVP. Lo que falta es revisión, documentación y presentación.

| Parte | Estado a 20/12/2026 | Qué falta |
|---|---|---|
| Backend, base de datos y seguridad | Hecho | Revisión de un compañero |
| Pantallas de los cuatro roles | Hecho | Revisión de un compañero |
| Pruebas y comprobaciones de GitHub | Hecho. [Pasan en el Pull Request](https://github.com/aalvaroo7/PAYSHIELD_CHECKPOINT3/actions/runs/50636043472) | Que pasen en `master` después de integrar |
| Integración en `master` | [Pull Request 2](https://github.com/aalvaroo7/PAYSHIELD_CHECKPOINT3/pull/2) abierto | Aprobarlo y fusionarlo |
| PDF 01 a 05 y diagramas | Cambios detallados en las partes 2 y 3 | Aplicarlos |
| 06 Testing Report | Resultados disponibles en la parte 4.1 | Redactarlo |
| 07 User Guide | Contenido propuesto en la parte 4.2 | Redactarla, con capturas |
| 08 AI Usage and Evaluation | Sin empezar | Que cada miembro aporte sus datos |
| Instrucciones del MVP | El README ya las contiene | Pasarlas a PDF |
| Presentación | Guion de la demo en la parte 4.5 | Prepararla y ensayarla |
| Decisiones del equipo | Listadas en la parte 6 | Tomarlas |

Lo que la aplicación no hace está en la parte 6.

## Qué hay que cambiar en los documentos

| Documento | Cambios | Lo más importante |
|---|---|---|
| Todos | 4 | Dejan de describir algo «propuesto» o «no implementado» |
| 01 Business Case | 4 | Herramientas de IA usadas de verdad y resultados de la validación |
| 02 Requirements Specification | 16 | Reglas nuevas sobre duplicados, rechazos, reevaluación y umbral |
| 03 Project Plan | 7 | Estado real de las tareas, fechas y herramientas |
| 04 Logical Architecture | 8 | Momento en que se detectan duplicados y transiciones de estado |
| 05 Physical Architecture | 13 | Tecnologías, modelo de datos, cifrado y sesión |
| Diagramas | 8 | Figuras 4A, 4B, 5, 6 y 8 |

**Faltan por hacer:** 06 Testing Report, 07 User Guide, 08 AI Usage and Evaluation, la presentación y las instrucciones del MVP. La parte 4 recoge la información disponible para cada uno.

---

# 2. Cambios comunes a todos los PDF

### G-01 · Estado del documento (Alta)

- **Dónde:** tablas «Document Control» de 01, 02 y 03 (p. 1); 04, sección 1 (p. 1); 05, sección 1 (p. 1).
- **Ahora:** se presentan como propuestas previas al desarrollo («before implementation», «No PayShield code has been implemented»).
- **Cambio:** subir la versión a 1.2, poner la fecha de la revisión y cambiar el estado.
- **Texto propuesto:**

> Version 1.2. Status: reviewed against the implemented MVP. Differences from version 1.1 are listed in the change log.

- **Por qué:** el MVP ya existe. No debe ponerse «ratified» hasta que los cuatro miembros lo hayan aprobado.

### G-02 · Registro de cambios (Media)

- **Dónde:** después de la tabla «Document Control»; en 04 y 05, al final.
- **Cambio:** añadir una tabla con versión, fecha, cambio y motivo, usando los códigos de este documento.
- **Por qué:** la sección 16 del Project Plan exige dejar constancia de los cambios.

### G-03 · Fecha de entrega (Media)

- **Dónde:** portadas de 01 a 05, «Due date: December 17, 2026».
- **Cambio:** confirmar con el equipo cuál es la fecha correcta.
- **Por qué:** `MaquetaEntregable.md` ya pedía revisarla y se ha seguido trabajando después de ese día.

### G-04 · Tiempo verbal (Baja)

- **Cambio:** donde una función ya existe, pasar de «will» o «shall be implemented» a presente. Los requisitos del documento 02 pueden conservar «shall», porque es la forma habitual de redactarlos.

---

# 3. Cambios documento por documento

## 3.1 — 01 Business Case

### 01-01 · Criterios de validación técnica (Media)

- **Dónde:** sección 11.1, tabla 11.1 (p. 7): «they are not results already obtained».
- **Texto propuesto:**

> The criteria below were checked on December 20, 2026 with synthetic data and automated tests. The detailed results are recorded in the Testing Report.

- **Por qué:** los seis criterios tienen ya pruebas (ver parte 4.1).

### 01-02 · Umbral de doble aprobación (Baja)

- **Dónde:** tabla 11.1 (p. 7), fila «Approval».
- **Ahora:** «Every request equal to or above EUR 5,000».
- **Texto propuesto:**

> Every request equal to or above the organization's threshold (EUR 5,000 by default)

- **Por qué:** el administrador puede cambiar el umbral desde la aplicación.

### 01-03 · Herramientas de IA (Alta)

- **Dónde:** sección 10 y tabla 10.1 (p. 6-7).
- **Ahora:** cita ChatGPT y OpenAI Codex como herramientas **previstas**.
- **Cambio:** sustituirlas por las que cada miembro haya usado de verdad, también en la implementación descrita aquí. Esa información debe darla cada persona: no está en el repositorio.
- **Por qué:** la sección 20 del Project Plan exige que lo que se afirme sobre el uso de IA tenga evidencia. Debe coincidir con 03-06 y con el documento 08.

### 01-04 · Cifrado de datos bancarios (Baja)

- **Dónde:** tabla 12.1 (p. 7), fila «Exposure of bank data».
- **Texto propuesto:**

> Minimize data, mask IBANs in the interface, encrypt them at rest (AES-256-GCM) and review access.

- **Por qué:** ya está implementado (DL-07).

## 3.2 — 02 Requirements Specification

### 02-01 · Permisos de ADMIN (Alta)

- **Dónde:** tabla 4.1 (p. 2); FR-SUP-01 y FR-SUP-03 (p. 4).
- **Ahora:** la tabla solo dice que ADMIN gestiona «master data» y consulta operaciones, mientras que FR-PAY-01 le permite crear solicitudes. FR-SUP-01 y FR-SUP-03 solo mencionan a OPERATOR.
- **Texto propuesto para la tabla:**

> ADMIN: manage users, the approval threshold, suppliers and their accounts; create payment requests; view transactions and the audit history. Cannot verify accounts or approve requests.

- **Texto propuesto para los requisitos:** cambiar «OPERATOR shall» por «ADMIN or OPERATOR shall».
- **Por qué:** el documento se contradecía. El producto sigue FR-PAY-01.

### 02-02 · Inicio de sesión (Media)

- **Dónde:** FR-AUTH-01 (p. 4).
- **Texto propuesto, al final:**

> The session shall be kept in an HttpOnly, SameSite=Strict cookie with an expiration time. Deactivating a user shall end their access immediately.

- **Por qué:** decisión DL-06, que el documento 05 pedía dejar registrada.

### 02-03 · Gestión de usuarios (Alta)

- **Dónde:** FR-USER-01 (p. 4) y AC-02.1 (p. 3).
- **Texto propuesto, al final de FR-USER-01:**

> ADMIN shall also be able to reactivate users, but shall not change the status of their own account. An email address identifies a single account across the whole platform. Initial passwords shall have at least 12 characters.

- **Por qué:** DL-05. El acceso no pregunta la empresa, así que un email repetido en dos organizaciones impedía entrar en ambas. Impedir que un administrador se desactive a sí mismo evita que se quede sin acceso por error.

### 02-04 · Umbral (Alta)

- **Dónde:** FR-CONF-01 (p. 4) y BR-08 (p. 6).
- **Texto propuesto, al final de ambos:**

> Changing the threshold shall never reduce the number of approvals already required for a submitted request.

- **Por qué:** DL-04. Sin esta regla, subir el umbral con una solicitud pendiente permitiría saltarse la doble aprobación.

### 02-05 · Código e inactividad del proveedor (Media)

- **Dónde:** FR-SUP-01 y FR-SUP-03 (p. 4).
- **Texto propuesto:**

> Each supplier shall have a mandatory code that is unique within its organization. A supplier may be deactivated: its requests can then no longer be created, submitted or approved, but pending ones can still be rejected.

- **Por qué:** el producto ya funciona así y el documento no lo menciona.

### 02-06 · Una sola cuenta pendiente (Media)

- **Dónde:** FR-BANK-02 (p. 4).
- **Texto propuesto, al final:**

> A supplier can have only one account pending verification at a time.

- **Por qué:** evita dos cambios simultáneos sobre el mismo proveedor. Lo garantiza un índice único de la base de datos.

### 02-07 · Métodos de verificación (Baja)

- **Dónde:** FR-BANK-03 (p. 5).
- **Texto propuesto, al final:**

> The method shall be one of: phone call to a known number, another known contact channel, or in person.

### 02-08 · Momento en que se detecta un duplicado (Alta)

- **Dónde:** FR-PAY-03 (p. 5); sección 3.1, paso 4 (p. 2); UC-04 (p. 8).
- **Ahora:** R01 a R03 se ejecutan al enviar el borrador.
- **Texto propuesto:**

> R03 shall be enforced when a draft is created or edited. When the draft is submitted, the backend shall execute rules R01, R02 and R04, persist the assessment and determine the next status.

- **Por qué:** un duplicado se rechaza al guardarlo, antes de llegar al envío. Así lo garantiza la base de datos incluso con dos altas simultáneas.

### 02-09 · Quién edita y envía (Media)

- **Dónde:** FR-PAY-04 (p. 5).
- **Texto propuesto, al principio:**

> Only its creator shall be able to edit or submit a draft.

### 02-10 · Corregir una factura rechazada (Alta)

- **Dónde:** FR-RISK-04 (p. 5), BR-07 (p. 6) y AC-07.3 (p. 4).
- **Ahora:** nunca puede repetirse la combinación de organización, proveedor y factura.
- **Texto propuesto:**

> Rejected requests are not considered duplicates: the same invoice may be presented again after its request has been rejected. Invoice numbers are compared ignoring case, spaces and punctuation.

- **Por qué:** DL-01. FR-PAY-04 pide rechazar y crear otra solicitud para corregir un error, pero R03 lo impedía.

### 02-11 · Reevaluación (Alta)

- **Dónde:** FR-PAY-06 (p. 5) y FR-APR-01 (p. 5).
- **Texto propuesto para FR-PAY-06:**

> ADMIN or OPERATOR may request the reassessment of a blocked request.

- **Texto propuesto para FR-APR-01:**

> The request shall be assessed again before each approval. If a blocking condition has appeared, the approval shall not be recorded and the request shall move to BLOCKED. Earlier approvals are kept.

- **Por qué:** DL-03. La cuenta del proveedor podía cambiar mientras la solicitud esperaba, y se habría aprobado un pago a una cuenta ya sustituida.

### 02-12 · Rechazar una solicitud bloqueada (Alta)

- **Dónde:** FR-APR-04 (p. 5); tabla 9.2, fila BLOCKED (p. 7); BR-09 (p. 6).
- **Ahora:** BLOCKED solo puede salir con una reevaluación correcta.
- **Texto propuesto para FR-APR-04:**

> An APPROVER other than the creator shall be able to reject a pending or blocked request and shall provide a reason.

- **Texto propuesto para la tabla 9.2:**

> Assessment with a blocking rule. It leaves this state after a successful reassessment or when an APPROVER rejects it.

- **Por qué:** DL-02. Una solicitud con el IBAN mal escrito se quedaba bloqueada para siempre.

### 02-13 · Estados pendientes (Alta)

- **Dónde:** tabla 9.2 (p. 7).
- **Texto propuesto para PENDING_APPROVAL:**

> Eligible request waiting for its first approval. One or two approvals are required, depending on the threshold.

- **Texto propuesto, en ambos estados pendientes:**

> It returns to BLOCKED if the assessment made before an approval detects a blocking condition.

- **Por qué:** el texto actual dice que necesita «one approval», pero también pasan por ese estado las solicitudes que necesitan dos.

### 02-14 · Requisitos no funcionales comprobados (Alta)

- **Dónde:** tabla 10.1 (p. 7).
- **Texto propuesto para NFR-SEC-06:**

> IBANs are encrypted at rest with AES-256-GCM and compared through an HMAC-SHA-256 fingerprint that uses a separate key. Keys are kept out of the repository and the database. Automatic key rotation is not implemented.

- **Texto propuesto para NFR-PERF-01, al final:**

> Measured on December 20, 2026: the slowest operation reached a 95th percentile of 0.18 s on a development computer. This does not represent a production environment.

- **Por qué:** ambos figuraban como pendientes de comprobar.

### 02-15 · Matriz de trazabilidad (Alta)

- **Dónde:** sección 12 y tabla 12.1 (p. 8-9).
- **Cambio:** añadir una columna con la prueba real de cada requisito, usando la tabla de la parte 4.1, y quitar la frase que dice que son solo casos planificados.
- **Aviso:** ningún PDF define TC-001 a TC-029 uno por uno; solo aparecen como números asignados a requisitos. Hay que escribir su definición en el Testing Report.

### 02-16 · Decisiones de partida y conclusión (Alta)

- **Dónde:** tabla 13.1, fila «Implementation status» (p. 9), y sección 14 (p. 9).
- **Texto propuesto para la tabla:**

> Implemented and verified with synthetic data. See the Testing Report.

- **Texto propuesto para la conclusión:** borrar la última frase («Until code exists…») y poner:

> The MVP implements these requirements. The test results and the known limitations are documented in the Testing Report.

- **Por qué:** `MaquetaEntregable.md` ya pedía borrar esa frase al terminar el código.

## 3.3 — 03 Project Plan

### 03-01 · Código no implementado (Alta)

- **Dónde:** Document Control (p. 1): «no PayShield code has been implemented».
- **Texto propuesto:**

> This plan was written before development. Section 11 shows the status of each task as of December 20, 2026.

### 03-02 · Criterios de éxito (Media)

- **Dónde:** tabla 2.1 (p. 2).
- **Cambio:** añadir una columna de estado.

| Criterio | Estado a 20/12/2026 |
|---|---|
| SC-01 Arranque con el README | Cumplido. Probado con una base de datos vacía |
| SC-02 Flujo completo | Cumplido. Prueba automática en navegador |
| SC-03 R01, R02 y R03 | Cumplido |
| SC-04 Sin autoaprobación y doble aprobación | Cumplido |
| SC-05 Aislamiento y auditoría | Cumplido |
| SC-06 Pipeline en la rama principal | **Pendiente:** pasa en el Pull Request; falta en `master` |
| SC-07 Resultados en el Testing Report | **Pendiente:** falta el informe |
| SC-08 Documentación al día y ensayo | **Pendiente** |

### 03-03 · Fechas (Media)

- **Dónde:** sección 7, tabla 7.1 (p. 4).
- **Cambio:** poner fechas reales. El historial de Git muestra trabajo entre el 17 y el 20 de diciembre de 2026, no cuatro semanas. El equipo debe decidir cómo explicarlo.
- **Por qué:** un profesor puede comparar el plan con el historial del repositorio.

### 03-04 · Estado de las tareas (Alta)

- **Dónde:** tabla 11.1 (p. 5-6).
- **Cambio:** añadir una columna de estado.

| Tareas | Estado a 20/12/2026 |
|---|---|
| T-001 Ratificar alcance y tecnologías | Pendiente de que el equipo lo confirme |
| T-002 Repositorio y reglas | Repositorio hecho. Confirmar si `master` está protegida |
| T-003 a T-016 | Implementadas. Falta la revisión por Pull Request |
| T-017 Integración y E2E | Implementada |
| T-018 CI | Implementada. Pasa en el Pull Request |
| T-019 Revisión de seguridad | Hecha una revisión funcional. Falta recogerla en el Testing Report |
| T-020 Documentación | Pendiente |
| T-021 Demo y presentación | Pendiente |
| T-022 CSV y filtros avanzados (P1) | No hecha. Hay filtros básicos por estado, proveedor y tipo de evento |

- **También:** revisar la columna «Owner» con el equipo, para que refleje quién ha hecho cada tarea.

### 03-05 · Pipeline (Alta)

- **Dónde:** sección 12.2 (p. 7): «will not be considered implemented until a workflow exists».
- **Texto propuesto:**

> The workflow is defined in .github/workflows/ci.yml. It runs on every Pull Request and on every update to master: Ruff, migration checks and Pytest for the backend; ESLint, Vitest, TypeScript, the production build and a dependency audit for the frontend; and an end-to-end workflow in a browser.

- **Evidencia:** [primera ejecución correcta](https://github.com/aalvaroo7/PAYSHIELD_CHECKPOINT3/actions/runs/50636043472), del 20 de diciembre de 2026.
- **Aviso:** No se usa comprobación de tipos en el backend, que el plan dejaba como opcional.

### 03-06 · Agentes de IA (Alta)

- **Dónde:** sección 14 (p. 7-8).
- **Cambio:** igual que 01-03. La lista es una propuesta; debe reflejar las herramientas usadas. El paso 8 exige registrar herramienta, modelo, fecha, tarea, archivos, pruebas y revisor.
- **Aviso:** se menciona `AGENTS.md`, que no existe en el repositorio. Quitar la referencia.

### 03-07 · Definition of Done (Media)

- **Dónde:** sección 18 (p. 9).
- **Cambio:** no cambiar el texto. Hay que **cumplirlo**: los cambios descritos aquí deben revisarse e integrarse mediante Pull Request antes de darlos por terminados.

## 3.4 — 04 Logical Architecture

### 04-01 · Propósito (Alta)

- **Dónde:** sección 1 (p. 1).
- **Texto propuesto**, en lugar de «defines the target logical architecture… before implementation»:

> This document describes the logical architecture of the implemented MVP.

### 04-02 · Nombres de la tabla BCE (Baja)

- **Dónde:** tabla 5.1 (p. 3).
- **Cambio:** los nombres de la columna «Control» no existen en el código. Sustituirlos por los módulos reales o aclarar que son nombres conceptuales.

| Dominio | En el código (`backend/app/`) |
|---|---|
| Authentication | `api/auth.py`, `core/security.py` |
| Suppliers | `services/suppliers.py` |
| Bank account | `services/bank_accounts.py` |
| Requests | `services/payment_requests.py` |
| Risk | `services/risk_engine.py` |
| Approval | `services/approvals.py` |
| Audit | `services/audit.py` |
| Users, settings and dashboard | `services/administration.py` |

- **También:** añadir la gestión de usuarios a la tabla 4.1 (p. 3), que no la menciona.

### 04-03 · Flujo de la solicitud (Alta)

- **Dónde:** sección 6.2 (p. 4).
- **Ahora:** el paso 3 dice «On submission, duplicate detection is performed».
- **Texto propuesto para los pasos 2 a 8:**

> 2. The backend validates the data, verifies that the supplier belongs to the organization and rejects duplicates (R03).
> 3. The creator submits the draft.
> 4. The risk engine checks the account status and compares IBAN fingerprints.
> 5. If a blocking condition exists, the request is set to BLOCKED.
> 6. If there is no block, it moves to PENDING_APPROVAL.
> 7. The number of required approvals is calculated according to threshold R04.
> 8. Different approvers record their decisions. The request is assessed again before each approval.

- **Cambio en la figura 6.1:** mover la detección de duplicados a la creación del borrador y añadir la reevaluación antes de aprobar.

### 04-04 · Reglas de riesgo (Alta)

- **Dónde:** tabla 7.1 y párrafo siguiente (p. 5).
- **Texto propuesto para R03:**

> Same organization, supplier and normalized invoice number as another request that has not been rejected.

- **Texto propuesto para R04:**

> Two independent approvals. The number required never decreases after submission.

- **Por qué:** DL-01 y DL-04.

### 04-05 · Transiciones de las solicitudes (Alta)

- **Dónde:** tabla 8.2 (p. 5-6).
- **Cambio:** añadir estas filas.

> BLOCKED → REJECTED | An approver other than the creator rejects it and provides the reason. | The request enters the final REJECTED state and the invoice may be presented again.
>
> PENDING_APPROVAL or PENDING_SECOND_APPROVAL → BLOCKED | The assessment made before an approval detects R01 or R02. | The approval is not recorded. Earlier approvals are kept.
>
> BLOCKED → PENDING_SECOND_APPROVAL | Reassessment is successful and the request already had one approval. | It remains pending a second approver.

- **Por qué:** DL-02 y DL-03.

### 04-06 · Seguridad (Media)

- **Dónde:** sección 9 (p. 6).
- **Texto propuesto, como puntos nuevos:**

> - IBANs are encrypted at rest and compared through fingerprints.
> - The session is kept in an HttpOnly cookie, and changes sent from other origins are rejected.
> - Audit events are written in the same transaction as the change they describe.

- **Aviso:** el tercer punto sustituye al que dice «whenever feasible».

### 04-07 · Contrato de la API (Alta)

- **Dónde:** sección 10 (p. 6). Cita `API_CONTRACT.md`, que no existe.
- **Texto propuesto:**

> The REST contract is the OpenAPI schema generated by the backend, available at /docs and /openapi.json while the application is running. The repository README summarizes the endpoints and the roles allowed to use them.

- **Alternativa:** crear el archivo. No se recomienda, porque habría que mantenerlo a mano.

### 04-08 · Limitaciones (Media)

- **Dónde:** sección 12 (p. 6).
- **Cambio:** añadir las limitaciones de la parte 6 y borrar «The architecture must be updated if the final code differs» cuando esté actualizada.

## 3.5 — 05 Physical Architecture

### 05-01 · Propuesta frente a realidad (Alta)

- **Dónde:** sección 1 (p. 1).
- **Texto propuesto:**

> This document describes the technologies and infrastructure used by the implemented MVP in its local development and demonstration environment.

### 05-02 · Tecnologías del frontend (Alta)

- **Dónde:** tabla 2.1 (p. 1).

| Fila | Ahora | Debe decir |
|---|---|---|
| Styles | Tailwind CSS | Plain CSS |
| UI components | shadcn/ui | Own React components |
| Navigation | React Router | Hash-based navigation, without a library |
| Python quality | Ruff: linting and formatting | Ruff: linting |

- **Texto propuesto, bajo la tabla:**

> Tailwind CSS, shadcn/ui and React Router were initially proposed but not adopted: the MVP has few screens, and the existing styles and navigation covered its needs without additional dependencies.

- **Cambio:** borrar «The selection is pending ratification» si el equipo la ratifica. La misma sección exige registrar los cambios de tecnología.

### 05-03 · Versiones (Baja)

- **Dónde:** tabla 2.1 (p. 1).
- **Cambio:** añadir las principales: Python 3.12, FastAPI 0.115, SQLAlchemy 2.0, PostgreSQL 16, Node 22, React 19, TypeScript 5.7, Vite 6.4, Vitest 5 y Playwright 1.66. Las versiones exactas están en `requirements.txt` y `package-lock.json`.

### 05-04 · Servicios (Alta)

- **Dónde:** tabla 5.1 (p. 2) y figura 3.1 (p. 2).
- **Cambio:** el servicio `api` se llama **`backend`**. El frontend se sirve con el **servidor de desarrollo de Vite**, no con una SPA compilada.
- **Texto propuesto para el frontend:**

> Node development server (Vite). A static production build can be generated but is not deployed in the MVP.

- **Puertos:** frontend 5173, API 8000 y PostgreSQL 5432, este último accesible solo desde el propio equipo. Todos se pueden cambiar en `.env`.

### 05-05 · Comandos (Alta)

- **Dónde:** «Reference Commands» (p. 3).
- **Ahora:** hay una errata (`up –build -d`, con un solo guion) y se da a entender que `.env` es obligatorio.
- **Texto propuesto:**

```
cd 02_SOURCE_CODE
docker compose up -d --build
docker compose run --rm backend python -m scripts.seed_demo
```

> A .env file is optional: copy .env.example only to change ports or keep sessions after a restart. Migrations are applied automatically when the backend starts.

### 05-06 · Modelo de datos (Alta)

- **Dónde:** figura 6.1 (p. 4) y lista de restricciones (p. 4).
- **Cambio:** actualizar la figura con las columnas reales, que son estas:

| Tabla | Columnas |
|---|---|
| `organizations` | id, name, approval_threshold_eur, created_at |
| `users` | id, organization_id, full_name, email (único en toda la plataforma), password_hash, role, is_active, created_at |
| `suppliers` | id, organization_id, supplier_code (único por organización), legal_name, tax_id, contact_email, contact_phone, is_active, created_at, updated_at |
| `supplier_bank_accounts` | id, supplier_id, account_holder, iban (cifrado), iban_fingerprint, status, requested_by, requested_at, verified_by, verified_at, verification_method, verification_note |
| `payment_requests` | id, organization_id, supplier_id, created_by, invoice_number, invoice_number_normalized, amount, currency, invoice_date, due_date, beneficiary_iban (cifrado), beneficiary_iban_fingerprint, description, status, submitted_at, created_at, updated_at |
| `risk_assessments` | id, payment_request_id, risk_level, decision, findings, required_approvals, engine_version, created_at |
| `approval_decisions` | id, payment_request_id, approver_id, decision, reason, decided_at |
| `audit_events` | id, organization_id, actor_user_id, event_type, entity_type, entity_id, metadata, created_at |

### 05-07 · Restricciones (Alta)

- **Dónde:** lista de restricciones (p. 4).
- **Texto propuesto** para la restricción de facturas:

> Partial unique index on organization + supplier + normalized invoice number, excluding rejected requests.

- **Texto propuesto, como puntos nuevos:**

> - At most one VERIFIED and one PENDING_VERIFICATION account per supplier, enforced by partial unique indexes.
> - One decision per approver and request; rejections require a reason.
> - Relationships across organizations are prevented by backend validations, not by composite constraints.

### 05-08 · Protección de datos bancarios (Alta)

- **Dónde:** sección 7 (p. 4-5). Contiene un aviso: no afirmar que el IBAN está cifrado hasta comprobarlo en el código.
- **Texto propuesto**, en lugar de las recomendaciones y del aviso:

> IBANs are normalized, validated and encrypted in the application with AES-256-GCM before being stored. An HMAC-SHA-256 fingerprint with a separate key is used to compare them. Only masked values are returned by the API or written to the audit history. The backend does not start without both keys. In local development they are generated once in a Docker volume separate from the database; they can also be provided through environment variables.
>
> Limitations: there is no automatic key rotation. If the keys are lost, the stored IBANs cannot be recovered. Backups made before migration 0005 contain unencrypted IBANs.

- **Comprobado con:** `test_database_never_stores_a_readable_iban` y otras cinco pruebas de `test_crypto.py`.

### 05-09 · Autenticación (Alta)

- **Dónde:** sección 8 (p. 5). Pide registrar la decisión entre cookies y JWT.
- **Texto propuesto:**

> Decision: a signed JWT with an expiration time (60 minutes by default) is stored in an HttpOnly, SameSite=Strict cookie. The Secure attribute is added when the frontend uses HTTPS. The backend rejects changes sent from other origins.
>
> Limitation: logging out deletes the cookie, but a token copied beforehand would remain valid until it expires. Deactivating the user invalidates it immediately.

- **Por qué:** DL-06.

### 05-10 · CI (Alta)

- **Dónde:** sección 10 (p. 5-6).
- **Cambio:** igual que 03-05. Quitar «E2E testing may run in a dedicated stage», porque ya es así.

### 05-11 · Rendimiento (Alta)

- **Dónde:** sección 11 (p. 6): «a target pending measurement».
- **Texto propuesto:**

> Measured on December 20, 2026 with 1,000 synthetic requests and 10 concurrent users: the slowest operation (login) reached a 95th percentile of 0.18 s, and all operations together 0.07 s. Environment: Apple M5 with 10 cores, Docker, development server, and the client running on the same computer. Tool: backend/scripts/measure_performance.py. The result does not represent a production environment.

- **Aviso:** la sección menciona «request-size limits». Hay límites de longitud en cada campo y un máximo de 100 elementos por página, pero no un límite global del tamaño de la petición.

### 05-12 · Observabilidad y copias (Media)

- **Dónde:** sección 12 (p. 6).
- **Texto propuesto:**

> Implemented: /health endpoint, server logs and error logging without sensitive data. Not implemented: structured logs and request identifiers. A restoration rehearsal has not been performed.

### 05-13 · Limitaciones (Media)

- **Dónde:** sección 14 (p. 6).
- **Cambio:** borrar las frases que dicen que el cifrado debe comprobarse y el rendimiento medirse, y añadir las limitaciones de la parte 6.

## 3.6 — Diagramas de arquitectura

Documento `03_ARCHITECTURE_DIAGRAMS/PayShield_Diagramas_Arquitectura_Checkpoint3.pdf`, en español.

### D-01 · Carácter del documento (Alta)

- **Dónde:** índice, p. 1 («predesarrollo»), p. 4, p. 12 y p. 13.
- **Cambio:** indicar que los diagramas describen el MVP implementado. Sustituir «Recomendaciones antes de implementar» (p. 13) por lo que sigue pendiente (parte 6).

### D-02 · Regla R03 (Alta)

- **Dónde:** tabla de reglas (p. 2).
- **Texto propuesto:** «Misma organización, proveedor y número de factura normalizado que otra solicitud no rechazada».

### D-03 · HTTPS (Baja)

- **Dónde:** figuras 1 y 2 (p. 3-4).
- **Cambio:** en local se usa HTTP. Añadir la nota «HTTPS en despliegues no locales».

### D-04 · Figura 4A, envío y evaluación (Alta)

- **Dónde:** p. 6.
- **Cambio:** mover el paso 06 («Comprobar unicidad R03») junto al paso 03, al guardar el borrador. En el paso 07 la comparación usa huellas del IBAN.

### D-05 · Figura 4B, aprobaciones (Alta)

- **Dónde:** p. 6.
- **Cambio:** entre los pasos 03 y 04, añadir «Reevaluar R01, R02 y R04», con una salida a `BLOCKED` si aparece un bloqueo.

### D-06 · Tecnologías y figura 5 (Alta)

- **Dónde:** p. 7.
- **Cambio:** los mismos que 05-02 y 05-04: quitar Tailwind CSS, shadcn/ui y React Router; renombrar `api` a `backend`; y sustituir «SPA compilada + servidor estático» por «Servidor de desarrollo Vite». Añadir el volumen `payshield-keys`, separado del de datos.

### D-07 · Figura 6, modelo relacional (Alta)

- **Dónde:** p. 8.
- **Cambio:** usar las columnas de 05-06. Diferencias principales: `iban_protected` son ahora dos columnas, `iban` e `iban_fingerprint`; `suppliers` tiene `supplier_code` y `legal_name`; y las cuentas tienen `requested_by` y `verified_by`, que el documento dejaba por cerrar.

### D-08 · Figura 8, estados de las solicitudes (Alta)

- **Dónde:** p. 10.
- **Cambio:** añadir cuatro flechas:
    - `BLOCKED` → `REJECTED`: rechazo con motivo.
    - `PENDING_APPROVAL` → `BLOCKED`: la reevaluación detecta un bloqueo.
    - `PENDING_SECOND_APPROVAL` → `BLOCKED`: igual que la anterior.
    - `BLOCKED` → `PENDING_SECOND_APPROVAL`: reevaluación correcta cuando ya había una aprobación.

Las figuras 3, 7, 9A y 9B siguen siendo correctas.

---

# 4. Documentos que faltan

## 4.1 — 06 Testing Report

La sección 13 del Project Plan pide registrar, para cada prueba: identificador, entorno, commit, pasos, resultado esperado, resultado real, estado y evidencia.

**Resultados del 20/12/2026, commit `9e60097`, en un entorno Docker aislado:**

| Comprobación | Comando | Resultado |
|---|---|---|
| Backend | `pytest` | 114 pasan |
| Estilo del backend | `ruff check` | Sin avisos |
| Modelos y migraciones | `alembic check` | Sin diferencias |
| Componentes del frontend | `npm test` | 6 pasan |
| Estilo y compilación del frontend | `npm run lint`, `npm run build` | Correctos |
| Recorrido en navegador | `npm run e2e` | 3 pasan |
| Pipeline de GitHub Actions | — | [Pasan los tres trabajos](https://github.com/aalvaroo7/PAYSHIELD_CHECKPOINT3/actions/runs/50636043472), en el commit `94e2328` |

**También se comprobó, sin dejar una prueba automática en el repositorio:**

- Permisos: 20 operaciones con cada rol, con otra organización y sin sesión. Correctos.
- 429 peticiones con datos inesperados. Al principio 21 daban un error interno; tras corregirlo, ninguna.
- Acciones simultáneas: sin facturas duplicadas ni aprobaciones de más.
- Pantallas a 390 y 820 píxeles de ancho. Se corrigió el menú en móvil.

**Rendimiento** (`python -m scripts.measure_performance`, 1.000 solicitudes y 10 usuarios simultáneos, 1.360 llamadas):

| Operación | Mediana (ms) | p95 (ms) | Máximo (ms) |
|---|---|---|---|
| Iniciar sesión | 176 | 180 | 182 |
| Panel | 23 | 38 | 57 |
| Listar solicitudes | 29 | 41 | 50 |
| Ver solicitud | 26 | 38 | 64 |
| Crear solicitud | 41 | 61 | 77 |
| Enviar solicitud | 53 | 81 | 93 |
| Aprobar solicitud | 62 | 80 | 104 |
| Consultar auditoría | 24 | 43 | 48 |

**Qué prueba cubre cada requisito** (archivos en `02_SOURCE_CODE/backend/tests/`):

| Requisitos | Casos previstos | Archivo | Pruebas representativas |
|---|---|---|---|
| FR-AUTH-01, 02 | TC-001, 002 | `test_auth_api.py` | `test_login_and_generic_failure`, `test_session_lives_in_a_protected_cookie_until_logout` |
| FR-ORG-01 | TC-003, 006 | varios | `test_other_organization_has_no_access`, `test_administration_is_isolated_by_organization` |
| FR-USER-01 | TC-027 | `test_administration_api.py` | `test_admin_creates_a_user_who_can_log_in`, `test_deactivation_takes_effect_immediately_and_is_reversible` |
| FR-CONF-01 | TC-028 | `test_administration_api.py` | `test_threshold_change_is_audited_and_applied` |
| FR-SUP-01 a 03 | TC-005, 006 | `test_suppliers_api.py` | `test_every_role_reads_but_only_admin_and_operator_write`, `test_search_and_pagination` |
| FR-BANK-01 a 04 | TC-007 a 009 | `test_suppliers_api.py` | `test_new_account_replaces_the_active_one_only_after_verification`, `test_requester_cannot_verify_even_after_becoming_approver` |
| FR-PAY-01 a 06 | TC-010, 013, 014 | `test_payment_requests_api.py` | `test_submitted_request_is_immutable`, `test_blocked_request_advances_only_after_the_cause_is_resolved` |
| FR-RISK-01 a 05 | TC-011 a 014 | `test_risk_engine.py`, `test_payment_requests_api.py` | `test_account_problems_block`, `test_duplicate_invoice_conflicts_and_the_attempt_is_audited` |
| FR-APR-01 a 05 | TC-015 a 021 | `test_approvals_api.py` | `test_threshold_requires_two_different_approvers`, `test_simultaneous_approvals_are_not_lost` |
| FR-AUD-01, 02 | TC-004, 022 a 024 | `test_administration_api.py` | `test_history_can_be_reconstructed`, `test_events_cannot_be_modified_through_the_api` |
| FR-DASH-01 | TC-029 | `test_administration_api.py` | `test_summary_counts_only_the_data_of_the_organization` |
| NFR-SEC | TC-023 a 026 | `test_crypto.py`, `test_errors.py`, `test_security.py` | `test_database_never_stores_a_readable_iban` |

La columna «Casos previstos» copia la tabla 12.1 del documento 02.

## 4.2 — 07 User Guide

Contenido propuesto, con capturas de la aplicación:

1. **Entrar y salir.** El logo lleva a la página inicial sin cerrar la sesión.
2. **Operador:** registrar un proveedor y su cuenta, crear un borrador, enviarlo y entender un bloqueo.
3. **Aprobador:** verificar una cuenta por un canal conocido, aprobar o rechazar.
4. **Administrador:** crear y desactivar usuarios, cambiar el umbral.
5. **Auditor:** consultar y filtrar el historial.
6. **Significado de cada estado y cada regla.**
7. **Qué no hace PayShield:** no ejecuta pagos ni consulta al banco.

Usuarios de demo (la contraseña de todos es `DemoPassword-OnlyForLocal`): `admin@demo.local`, `operator@demo.local`, `approver@demo.local`, `approver2@demo.local`, `auditor@demo.local` y `admin@otra.local`, de otra empresa.

## 4.3 — 08 AI Usage and Evaluation

Necesita información que no está en el repositorio. Cada miembro debe indicar: herramienta y modelo, fechas, tareas, archivos, qué se aceptó o rechazó, pruebas realizadas y quién lo revisó. **Incluye la implementación descrita en este documento.** No debe copiarse la lista de herramientas previstas sin comprobarla.

También puede explicarse que el producto no usa IA: sus reglas son deterministas.

## 4.4 — Instrucciones del MVP

Convertir en PDF el `README.md` y guardarlo en `05_MVP/`, en lugar de `FaltaInstruccionesEjecución.txt`.

## 4.5 — Presentación

Diez minutos: problema, planificación, arquitecturas, demo, uso de IA, lecciones y próximos pasos. Guion sugerido para la demo:

1. El operador envía una factura de 8.500 € con el IBAN correcto.
2. Un aprobador la aprueba y queda pendiente de otra persona.
3. El segundo aprobador la aprueba.
4. El operador envía otra con un IBAN distinto: se bloquea y explica el motivo.
5. El auditor muestra el historial.

Todas las pestañas de un navegador comparten la sesión: hay que usar **una ventana de incógnito u otro navegador para cada rol**. Las lecciones están en `Decisiones_y_lecciones.md`.

---

# 5. Todos los cambios del código

Punto de partida: `master` en el commit `9376cd3`, que tenía el acceso, los roles y una primera versión de proveedores. Desde ahí hay 12 commits de código, que modifican 89 archivos. Los posteriores solo cambian documentación.

## 5.1 — Problemas que había y se han corregido

| Problema | Solución |
|---|---|
| La clave que firma las sesiones tenía un valor por defecto publicado en el repositorio: cualquiera podía falsificar una sesión | Ya no hay valor por defecto. Si no se define, se genera una aleatoria |
| Las variables de `.env` no llegaban al backend | `docker-compose.yml` las transmite |
| Las migraciones se lanzaban a mano y, sin ellas, el acceso daba error 500 | Se aplican al arrancar |
| PostgreSQL era accesible desde la red | Solo escucha en el propio equipo |
| Los modelos y las migraciones no coincidían | `alembic check` no encuentra diferencias |
| La cuenta bancaria era un dato del proveedor: cambiarla borraba la anterior | Tabla propia, con historial y verificación |
| Los paneles de administrador y auditor mostraban cifras inventadas y botones sin función | Datos reales y botones que funcionan |
| Con el mismo email en dos empresas nadie podía entrar | Email único (DL-05) |
| El token se guardaba en `localStorage` | Cookie protegida (DL-06) |
| Los IBAN se guardaban en claro | Cifrados (DL-07) |
| ESLint no revisaba los archivos `.tsx` | Los revisa |
| Vite tenía un aviso de seguridad crítico | Actualizado; `npm audit` no encuentra vulnerabilidades |

## 5.2 — Commits

| Commit | Contenido | Tareas |
|---|---|---|
| `44683da` | Configuración de Docker y clave JWT | T-004, T-006 |
| `68ad1bc` | Cuentas bancarias con historial y verificación independiente | T-005, T-008 a T-010 |
| `de831d9` | API de solicitudes y motor de riesgo R01 a R04 | T-011 a T-013 |
| `2d2c778` | Pantallas de solicitudes y datos de demo | T-011, T-013, T-016 |
| `6b36514` | Aprobación simple y doble, y rechazo | T-014 |
| `ef2ac23` | Pantallas de aprobación y registro de decisiones | T-014, T-016, T-020 |
| `c3c04dc` | API de auditoría, panel, usuarios y umbral | T-006, T-015, T-016 |
| `ce6cb38` | Pantallas de auditoría y organización, paneles reales | T-015, T-016 |
| `904a433` | Logo, ver contraseña y sesión en cookie | T-004, T-016 |
| `169fc2d` | Cifrado de los IBAN | T-008, T-011 |
| `07dab6c` | CI, pruebas del frontend, E2E y rendimiento | T-017, T-018 |
| `9e60097` | Datos no admitidos, menú en móvil y varias pestañas | T-016, T-019 |

Para ver el detalle de uno: `git show <commit>`. Para verlo todo: `git diff 9376cd3 9e60097`.

## 5.3 — Base de datos

| Migración | Qué hace |
|---|---|
| `0002` | Umbral por organización, historial de cuentas, evaluaciones y decisiones. Conserva las cuentas que ya existían |
| `0003` | Permite volver a presentar una factura rechazada |
| `0004` | Email único en toda la plataforma |
| `0005` | Cifra los IBAN guardados y añade sus huellas |

Las migraciones ya aplicadas no deben editarse: cualquier cambio necesita una nueva.

## 5.4 — API

Operaciones nuevas, todas bajo `/api/v1`:

| Operación | Quién |
|---|---|
| `POST /auth/logout` | Cualquiera |
| `GET` y `POST /suppliers/{id}/bank-accounts` | Leer, todos; registrar, ADMIN y OPERATOR |
| `POST /suppliers/{id}/bank-accounts/{id}/verification` | APPROVER distinto de quien la registró |
| `GET /payment-requests` y `GET /payment-requests/{id}` | Todos |
| `POST /payment-requests` | ADMIN y OPERATOR |
| `PATCH /payment-requests/{id}` y `POST …/submit` | Quien creó el borrador |
| `POST /payment-requests/{id}/reassess` | ADMIN y OPERATOR |
| `POST /payment-requests/{id}/approve` y `…/reject` | APPROVER distinto del creador |
| `GET /dashboard/summary` | Todos |
| `GET /audit-events` | ADMIN y AUDITOR |
| `GET`, `POST /users` y `PATCH /users/{id}` | ADMIN |
| `GET` y `PATCH /organization` | ADMIN |

**Cambios incompatibles con la versión anterior:**

- `POST /auth/login` ya no devuelve el token; la sesión va en una cookie. Quien llame a la API desde otro código debe conservar las cookies en lugar de enviar la cabecera `Authorization`.
- `POST /suppliers/{id}/verify-bank-account` ya no existe. La sustituye la verificación de cada cuenta.

## 5.5 — Frontend

- Pantallas nuevas: Solicitudes, Auditoría y Organización. Proveedores incluye ahora el cambio y la verificación de cuentas.
- `main.tsx` se ha dividido: la aplicación está en `App.tsx`.
- Componentes compartidos en `components/` y una carpeta por función en `features/`.
- Al volver a una pestaña se comprueba quién tiene la sesión.

## 5.6 — Pruebas y automatización

- El backend pasa de 32 a 114 pruebas. El frontend no tenía ninguna y ahora tiene 6, más 3 recorridos en navegador.
- `.github/workflows/ci.yml` ejecuta todo en cada Pull Request.
- `scripts/measure_performance.py` repite la medición de rendimiento.

---

# 6. Limitaciones y decisiones pendientes

**Limitaciones que los documentos deben reconocer:**

- No ejecuta pagos, no consulta a los bancos y no se conecta a programas de contabilidad.
- Solo está preparado para uso local: sin HTTPS, alta disponibilidad ni despliegue público.
- No se puede cambiar ni recuperar la contraseña, ni cambiar el rol de un usuario.
- No hay límite de intentos de acceso.
- No hay rotación automática de las claves de cifrado.
- No hay exportación a CSV, registros estructurados ni ensayo de restauración de copias.
- Un token copiado antes de cerrar sesión sigue siendo válido hasta que caduca.

**Decisiones del equipo:**

| Decisión | Situación |
|---|---|
| Credenciales de demo rellenas en el acceso | Se mantienen a propósito para la presentación. El README lo explica. Deben quitarse en un uso real |
| «Pago protegido 98%» en la portada | Es un adorno con una cifra inventada. FR-RISK-05 prohíbe mostrar probabilidades de fraude. Se recomienda cambiarlo por «Cuenta verificada», sin porcentaje |
| Ratificar el umbral de 5.000 €, los permisos y las tecnologías | Los documentos 02 y 05 lo piden y no consta |
| Aprobar las reglas DL-01 a DL-07 | Están implementadas, pero deben conocerlas los cuatro miembros |

---

# 7. Para empezar a trabajar

```
git fetch
git switch feature/T-008-bank-accounts
cd 02_SOURCE_CODE
docker compose up -d --build
docker compose run --rm backend python -m scripts.seed_demo
```

Después, abre `http://localhost:5173`.

**Si ya tenías el proyecto en tu equipo:**

- Los datos se conservan: las migraciones se aplican solas.
- Si tu `.env` contiene `JWT_SECRET_KEY=change-this-local-secret`, déjalo vacío o genera otra clave. Ese valor estaba publicado en el repositorio.
- Tendrás que volver a identificarte.
- `docker compose down -v` borra los datos **y las claves de cifrado**. Sin `-v` se conservan.

**Para hacer cambios:** crea una rama desde `feature/T-008-bank-accounts` mientras no esté integrada en `master`, y abre un Pull Request.

## Lista de comprobación para quien actualice los PDF

- [ ] G-01 a G-04 aplicados en todos los documentos
- [ ] 01 Business Case: 01-01 a 01-04
- [ ] 02 Requirements Specification: 02-01 a 02-16
- [ ] 03 Project Plan: 03-01 a 03-07
- [ ] 04 Logical Architecture: 04-01 a 04-08, y figura 6.1
- [ ] 05 Physical Architecture: 05-01 a 05-13, y figuras 3.1 y 6.1
- [ ] Diagramas: D-01 a D-08
- [ ] 06 Testing Report, 07 User Guide y 08 AI Usage and Evaluation
- [ ] Instrucciones del MVP y presentación
- [ ] Índices y números de página regenerados
- [ ] Las mismas reglas aparecen igual en 02, 04, 05 y los diagramas
- [ ] Revisado por otro miembro del equipo
