# DECISIONS.md --- Registro de decisiones de arquitectura (ADR)

## Cómo utilizar este registro

Cada decisión debe tener: - ID. - Estado: `Proposed`, `Accepted`,
`Rejected` o `Superseded`. - Contexto. - Decisión. - Alternativas
consideradas. - Consecuencias.

Las decisiones marcadas como `Proposed` son una base de trabajo, no una
aprobación automática del equipo. Cambiar una decisión requiere
registrar el motivo y actualizar los documentos afectados.

------------------------------------------------------------------------

## ADR-001 --- Aplicación web B2B para un nicho concreto de pymes

**Estado:** Accepted.

**Contexto:** El producto debe ser demostrable en cinco días y resolver un problema empresarial concreto. El equipo ha elegido ciberseguridad y prevención del fraude, con una estrategia de innovación orientada a atender un nicho poco cubierto.

**Decisión:** Desarrollar PayShield como aplicación web B2B dirigida prioritariamente a pymes que gestionan facturas y pagos a proveedores mediante Excel, correo electrónico o herramientas contables convencionales y que no disponen de un departamento especializado en ciberseguridad o tesorería.

**Alternativas:** Aplicación B2C; plataforma financiera amplia; herramienta de contabilidad general; solución para grandes empresas con departamentos especializados.

**Consecuencias:** La experiencia debe ser sencilla y la aplicación debe complementar las herramientas existentes, no sustituir un ERP. El producto se centra en organizaciones, usuarios, roles, proveedores, aprobaciones y auditoría.

## ADR-002 --- Monolito modular

**Estado:** Proposed.

**Contexto:** El plazo es corto y el equipo consta de cuatro
integrantes.

**Decisión:** Utilizar un backend desplegable como una única aplicación,
separado internamente por módulos.

**Alternativas:** Microservicios y arquitectura distribuida.

**Consecuencias:** Menor complejidad de despliegue y operación. Se
mantienen límites internos claros para facilitar mantenimiento.

## ADR-003 --- Evaluación de riesgo determinista

**Estado:** Proposed.

**Contexto:** El equipo necesita explicar por qué una solicitud se marca
como sospechosa y probarlo en cinco días.

**Decisión:** Utilizar reglas deterministas en backend, con puntuación y
hallazgos explicables.

**Alternativas:** Machine learning, LLM o servicio externo de detección.

**Consecuencias:** No hay coste de inferencia ni dependencia de APIs
externas. Las reglas no representan una probabilidad estadística de
fraude y deberán calibrarse con datos reales antes de un uso comercial.

## ADR-004 --- Sin ejecución de pagos ni integración bancaria

**Estado:** Accepted for MVP.

**Contexto:** Integrar bancos o ejecutar transferencias aumentaría el
riesgo, complejidad y requisitos de seguridad.

**Decisión:** PayShield registra y controla aprobaciones internas; no
mueve dinero ni se conecta a entidades bancarias.

**Alternativas:** Integración bancaria o iniciación de pagos.

**Consecuencias:** La demo puede usar datos sintéticos. El producto no
debe presentarse como verificador bancario ni como sistema que evita por
sí solo todos los fraudes.

## ADR-005 --- Separación entre creador y aprobador

**Estado:** Proposed.

**Contexto:** El control de doble intervención es una parte central de
la propuesta de valor.

**Decisión:** Un usuario no puede aprobar ni verificar una solicitud
creada por él mismo.

**Alternativas:** Permitir autoaprobación para solicitudes de bajo
importe.

**Consecuencias:** La regla se implementa en backend y se cubre con
pruebas.

## ADR-006 --- Verificación manual documentada

**Estado:** Proposed.

**Contexto:** La aplicación no tiene conexión bancaria y no puede
confirmar la titularidad de una cuenta.

**Decisión:** Para solicitudes de alto riesgo, un aprobador distinto del
creador registra el método, resultado y nota de una comprobación
independiente.

**Alternativas:** Afirmar verificación automática o eliminar el control.

**Consecuencias:** El sistema registra una declaración interna. La
interfaz debe explicar que la verificación no procede del banco.

## ADR-007 --- Aislamiento por organización

**Estado:** Proposed.

**Contexto:** PayShield es un producto B2B y los datos de distintas
empresas no deben mezclarse.

**Decisión:** Las entidades de negocio incluyen `organization_id`; el
backend limita todas las consultas a la organización autenticada.

**Alternativas:** Una instalación aislada por empresa sin soporte
multi-organización.

**Consecuencias:** Requiere pruebas de acceso cruzado. No basta con
filtrar datos en frontend.

## ADR-008 --- Stack React, FastAPI y PostgreSQL

**Estado:** Proposed; ratificación del equipo pendiente.

**Contexto:** Se necesita un stack común, documentado y compatible con
desarrollo asistido por IA.

**Decisión propuesta:** React + TypeScript + Vite, FastAPI, SQLAlchemy,
Alembic y PostgreSQL.

**Alternativas:** Java/Spring, Node.js, Angular u otras tecnologías
conocidas por el equipo.

**Consecuencias:** Si el equipo domina claramente otro stack y reduce el
riesgo, puede cambiarse antes de implementar. Una vez iniciado el
desarrollo, evitar cambios de stack salvo bloqueo real.

## ADR-009 --- IA como herramienta de ingeniería, no como funcionalidad del producto

**Estado:** Accepted.

**Contexto:** La asignatura requiere utilizar agentes de IA durante el proceso de ingeniería. El equipo ha decidido no incorporar IA como funcionalidad de PayShield para mantener el MVP determinista, explicable y viable en cinco días.

**Decisión:** Utilizar agentes de IA para ideación, especificación, arquitectura, código, testing, revisión y documentación. El producto no dependerá de LLM, OCR basado en IA ni modelos de machine learning. El motor funcional del MVP utilizará reglas deterministas.

**Alternativas:** OCR inteligente, clasificación mediante LLM o detección de anomalías con ML dentro del producto.

**Consecuencias:** Menor coste, menos dependencias externas y resultados reproducibles. El uso de IA en el proceso deberá registrarse en `AI_USAGE.md`.

## ADR-010 --- Datos sintéticos en desarrollo y demo

**Estado:** Accepted.

**Contexto:** El prototipo no necesita datos bancarios ni facturas
reales.

**Decisión:** Utilizar organizaciones, proveedores, usuarios, IBAN y
facturas ficticios.

**Consecuencias:** Evita exponer información real y hace reproducibles
las pruebas.

------------------------------------------------------------------------

## Decisiones pendientes de ratificación

-   Confirmar stack tecnológico según experiencia real del equipo.
-   Confirmar si el MVP incorporará alguna función de IA visible para el
    usuario.
-   Confirmar si el cambio de cuenta bancaria con doble aprobación entra
    en P0 o P1.
-   Confirmar proveedor de despliegue, si se requiere demo pública.
-   Confirmar política de creación de usuarios para la demo.
-   Confirmar umbral de importe elevado y puntuaciones del motor de
    riesgo.

Toda decisión ratificada debe actualizar este archivo y los documentos
afectados.
