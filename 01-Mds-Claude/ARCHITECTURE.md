# ARCHITECTURE.md --- Arquitectura lógica y física

## 1. Estado

Arquitectura de referencia propuesta para el MVP. El equipo debe
ratificar el stack y los detalles de despliegue antes de implementarlos.

## 2. Estilo arquitectónico

**Monolito modular con API REST.**

Se elige para reducir complejidad operativa en un proyecto de cinco
días. El backend se despliega como una aplicación, pero sus módulos
mantienen responsabilidades separadas.

No se utilizarán microservicios, Kubernetes, colas ni infraestructura
distribuida en el MVP.

## 3. Stack propuesto

  Capa             Tecnología                  Uso
  ---------------- --------------------------- ---------------------------------
  Frontend         React + TypeScript + Vite   Aplicación web
  Estilos          Tailwind CSS                Interfaz
  Backend          Python + FastAPI            API REST
  Validación       Pydantic                    Validación de entrada/salida
  ORM              SQLAlchemy                  Acceso a datos
  Migraciones      Alembic                     Evolución del esquema
  Base de datos    PostgreSQL                  Persistencia
  Tests backend    Pytest                      Pruebas unitarias e integración
  Tests frontend   Vitest                      Pruebas de componentes/lógica
  E2E              Playwright                  Flujos completos
  Contenedores     Docker Compose              Entorno reproducible
  CI               GitHub Actions              Lint, tests y build

No se añadirá una tecnología por defecto si el equipo demuestra que otra
opción ya dominada reduce el riesgo sin comprometer los requisitos.

## 4. Diagrama de contexto

``` mermaid
flowchart LR
    U[Usuarios de la pyme] --> WEB[PayShield Web]
    WEB --> API[API REST]
    API --> DB[(PostgreSQL)]
    API --> AUD[Auditoría]
    API --> RISK[Motor de reglas]
    RISK --> API
```

## 5. Componentes lógicos

### Frontend

Responsabilidades: - Mostrar dashboard, proveedores, solicitudes y
auditoría. - Gestionar formularios y validación de experiencia de
usuario. - Enviar peticiones a la API. - Mostrar motivos de riesgo
devueltos por backend. - Ocultar acciones que el rol no puede realizar,
como mejora de UX.

No es responsable de: - Calcular la puntuación oficial de riesgo. -
Decidir si una aprobación es válida. - Aplicar el aislamiento entre
organizaciones.

### Backend API

Responsabilidades: - Autenticación y autorización. - Validación de
datos. - Aplicación de reglas de negocio. - Gestión de estados. -
Persistencia. - Registro de auditoría. - Respuestas consistentes y
control de errores.

### Módulo de proveedores

-   Alta, consulta y edición de proveedores.
-   Almacenamiento del IBAN de referencia.
-   Estado y evidencia textual de verificación interna.
-   Los cambios de cuenta deben quedar auditados.

### Módulo de solicitudes

-   Creación de borradores.
-   Envío a revisión.
-   Consulta de estado.
-   Aprobación y rechazo.
-   Bloqueo de autoaprobación.

### Motor de riesgo

Servicio determinista, sin llamadas a modelos de IA ni APIs externas.

Entrada: - Solicitud. - Proveedor. - Historial mínimo necesario para
detectar duplicados.

Salida: - Puntuación entre 0 y 100. - Nivel `LOW`, `MEDIUM` o `HIGH`. -
Lista de reglas activadas con código, severidad y explicación.

El motor debe ser una función/servicio testeable de forma aislada.

### Auditoría

-   Registra actor, organización, acción, tipo e ID de entidad y
    timestamp.
-   Guarda metadatos mínimos no sensibles.
-   No ofrece operaciones de edición o borrado desde la API normal.

## 6. Flujo de datos: creación y aprobación

``` mermaid
sequenceDiagram
    actor Operador
    participant UI as Frontend
    participant API as FastAPI
    participant Risk as Motor de riesgo
    participant DB as PostgreSQL
    actor Aprobador

    Operador->>UI: Completa solicitud
    UI->>API: POST /payment-requests
    API->>DB: Guarda borrador
    API-->>UI: Solicitud DRAFT
    Operador->>UI: Enviar a revisión
    UI->>API: POST /payment-requests/{id}/submit
    API->>DB: Lee proveedor y datos
    API->>Risk: Evalúa reglas
    Risk-->>API: Puntuación, nivel y motivos
    API->>DB: Guarda evaluación y estado pendiente
    API-->>UI: PENDING_APPROVAL
    Aprobador->>UI: Revisa solicitud
    UI->>API: POST /payment-requests/{id}/approve
    API->>API: Comprueba rol, creador y verificación
    API->>DB: Guarda aprobación y auditoría
    API-->>UI: APPROVED
```

## 7. Organización de carpetas propuesta

``` text
payshield/
├── AGENTS.md
├── PRODUCT.md
├── REQUIREMENTS.md
├── ARCHITECTURE.md
├── CODING_STANDARDS.md
├── DATABASE.md
├── API_CONTRACT.md
├── TASKS.md
├── TESTING.md
├── SECURITY.md
├── AI_USAGE.md
├── DECISIONS.md
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── dashboard/
│   │   │   ├── suppliers/
│   │   │   ├── payment-requests/
│   │   │   └── audit/
│   │   ├── components/
│   │   └── lib/
│   └── tests/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   └── tests/
├── infra/
│   └── docker/
└── .github/
    └── workflows/
```

No crear todos los directorios vacíos por anticipado. Crear solo los
necesarios para las tareas aprobadas.

## 8. Arquitectura física y despliegue

Para desarrollo y demostración:

-   Contenedor frontend o servidor de desarrollo/build estático.
-   Contenedor backend.
-   Contenedor PostgreSQL.
-   Red privada de Docker Compose entre servicios.
-   Volumen persistente para PostgreSQL en entorno local.
-   Variables de entorno para configuración.

El despliegue público, si se realiza, utilizará un proveedor elegido por
el equipo. No es requisito contratar servicios de pago. No publicar
secretos ni exponer PostgreSQL directamente a Internet.

## 9. Seguridad por capas

-   HTTPS en cualquier despliegue público.
-   Autenticación en API.
-   Autorización por rol y organización.
-   Validación backend.
-   ORM/consultas parametrizadas.
-   Secretos externos al repositorio.
-   Auditoría de acciones relevantes.
-   Datos sintéticos en la demo.

## 10. Observabilidad mínima

-   Logs estructurados de errores y eventos técnicos.
-   Identificador de petición cuando sea viable.
-   Endpoint de salud `/health`.
-   No registrar contraseñas, tokens ni IBAN completos.
-   No añadir una plataforma externa de observabilidad para el MVP.

## 11. Riesgos arquitectónicos

  -----------------------------------------------------------------------
  Riesgo                              Mitigación
  ----------------------------------- -----------------------------------
  Conflictos entre frontend y backend Mantener `API_CONTRACT.md`
                                      actualizado y acordar contratos
                                      antes de integrar.

  Complejidad excesiva                Monolito modular; sin
                                      microservicios.

  Fugas entre organizaciones          Filtrar por `organization_id` en
                                      backend y probar aislamiento.

  Reglas de riesgo duplicadas         Implementar el motor únicamente en
                                      backend.

  Migraciones incompatibles           Alembic y cambios de esquema
                                      revisados.

  Integración tardía                  Integrar una ruta vertical mínima
                                      desde el segundo día.
  -----------------------------------------------------------------------
