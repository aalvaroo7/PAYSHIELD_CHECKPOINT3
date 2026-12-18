# TASKS.md --- Plan de trabajo y reparto

## 1. Objetivo

Coordinar cuatro integrantes durante cinco días. El orden prioriza un
flujo vertical funcional antes de añadir mejoras.

Los nombres se sustituyen por los nombres reales del equipo. La
disponibilidad diaria no está confirmada; por tanto, el plan se organiza
por resultados y dependencias, no por horas estimadas.

## 2. Responsabilidades iniciales

  -----------------------------------------------------------------------
  Responsable             Foco principal          Responsabilidad
                                                  compartida
  ----------------------- ----------------------- -----------------------
  Integrante A            Frontend y UX           Integración y revisión
                                                  de API

  Integrante B            Backend y reglas de     Revisión de requisitos
                          negocio                 

  Integrante C            Base de datos,          Seguridad y despliegue
                          autenticación y DevOps  

  Integrante D            Testing, integración y  Revisión funcional y
                          documentación           demo
  -----------------------------------------------------------------------

Todos deben revisar el producto y probar el flujo completo. Los
responsables no trabajan en silos.

## 3. Plan de cinco días

### Día 1 --- Alineación y esqueleto

Objetivo: repositorio ejecutable y contratos acordados.

-   Ratificar producto, requisitos, stack y roles.
-   Crear repositorio y ramas.
-   Preparar estructura frontend/backend.
-   Configurar PostgreSQL y Docker Compose.
-   Crear primera migración.
-   Acordar contratos API.
-   Preparar GitHub Actions mínimo.
-   Crear datos sintéticos y cuentas demo.

**Hito D1:** frontend, backend y base de datos arrancan de forma
reproducible.

### Día 2 --- Identidad, proveedores y primera integración

-   Implementar login y roles.
-   Implementar aislamiento por organización.
-   Implementar alta/listado/detalle de proveedores.
-   Crear navegación y layout frontend.
-   Integrar frontend con API.
-   Añadir pruebas de autenticación y permisos.

**Hito D2:** un usuario autenticado puede consultar y registrar
proveedores.

### Día 3 --- Solicitudes y motor de riesgo

-   Crear borrador de solicitud.
-   Implementar validaciones de negocio.
-   Implementar reglas de riesgo.
-   Mostrar puntuación y motivos.
-   Enviar solicitud a revisión.
-   Añadir pruebas unitarias del motor.

**Hito D3:** una solicitud puede crearse, enviarse y evaluarse
correctamente.

### Día 4 --- Aprobación, auditoría y pruebas integradas

-   Implementar aprobación y rechazo.
-   Bloquear autoaprobación.
-   Implementar verificación independiente para riesgo alto.
-   Registrar eventos de auditoría.
-   Implementar dashboard básico.
-   Ejecutar pruebas de integración y E2E.
-   Corregir fallos críticos.

**Hito D4:** flujo completo de extremo a extremo operativo.

### Día 5 --- Estabilización y entrega

-   Congelar nuevas funcionalidades.
-   Corregir errores P0.
-   Ejecutar pipeline completo.
-   Preparar entorno de demo y datos sintéticos.
-   Completar manual y documentación.
-   Preparar arquitectura lógica y física.
-   Preparar Testing Report y evidencia de IA.
-   Ensayar presentación de 10 minutos.

**Hito D5:** MVP reproducible, probado y demostrable.

## 4. Backlog con responsables y dependencias

Estados: `TODO`, `IN_PROGRESS`, `BLOCKED`, `DONE`. Todo comienza en
`TODO`.

  ----------------------------------------------------------------------------------------
  ID          Prioridad   Tarea              Responsable   Dependencias   Criterio de
                                                                          salida
  ----------- ----------- ------------------ ------------- -------------- ----------------
  T-001       P0          Ratificar          Todos         Ninguna        Decisiones
                          requisitos y stack                              registradas

  T-002       P0          Crear repositorio, C             T-001          Equipo puede
                          ramas y reglas Git                              trabajar en
                                                                          ramas

  T-003       P0          Crear estructura   A, B          T-002          Aplicaciones
                          frontend/backend                                arrancan

  T-004       P0          Docker Compose y   C             T-002          DB accesible
                          PostgreSQL                                      desde backend

  T-005       P0          Modelos y          C, B          T-004          Migración desde
                          migración inicial                               DB vacía

  T-006       P0          Login, JWT y roles C, B          T-005          Login y permisos
                                                                          probados

  T-007       P0          Aislamiento por    B, C          T-006          Test de acceso
                          organización                                    cruzado falla
                                                                          correctamente

  T-008       P0          API de proveedores B             T-005, T-006   CRUD mínimo y
                                                                          tests

  T-009       P0          Pantallas de login A             T-003, T-008   Flujo integrado
                          y proveedores                                   

  T-010       P0          Crear solicitud de B             T-008          Borrador
                          pago                                            persistido

  T-011       P0          Motor de riesgo    B             T-010          Reglas
                                                                          unitariamente
                                                                          probadas

  T-012       P0          Enviar solicitud a B             T-011          Estado y riesgo
                          revisión                                        persistidos

  T-013       P0          Pantallas de       A             T-010, T-012   Lista y detalle
                          solicitudes y                                   funcionales
                          detalle                                         

  T-014       P0          Verificación de    B, C          T-012          Verificación
                          riesgo alto                                     independiente

  T-015       P0          Aprobar y rechazar B             T-014          No
                                                                          autoaprobación
                                                                          probada

  T-016       P0          Auditoría          B, C          T-008, T-012,  Eventos
                                                           T-015          persistidos

  T-017       P0          Dashboard          A, B          T-015, T-016   Contadores
                                                                          coherentes

  T-018       P0          Pruebas de         D             T-009, T-013,  Flujo crítico
                          integración y E2E                T-015          pasa

  T-019       P0          CI: lint, tests y  C, D          T-003          Pipeline verde
                          build                                           

  T-020       P0          Documentación y    D, todos      T-001 a T-018  Documentos
                          manual                                          completos y
                                                                          fieles

  T-021       P0          Preparar demo y    Todos         T-018 a T-020  Ensayo de 10
                          presentación                                    minutos

  T-022       P1          Cambio bancario    B, C          T-016          Cambio trazable
                          con doble                                       
                          aprobación                                      

  T-023       P1          Filtros y          A, B          T-013          Exportación
                          exportación CSV                                 validada
  ----------------------------------------------------------------------------------------

## 5. Estrategia de integración

-   Mantener `main` siempre ejecutable.
-   Integrar cambios pequeños varias veces al día.
-   Cada PR debe indicar tareas y requisitos relacionados.
-   No integrar si falla el pipeline.
-   Una persona distinta del autor revisa el cambio cuando sea posible.
-   Los cambios de esquema y API deben comunicarse antes de
    implementarse.
-   Si una tarea se retrasa, eliminar primero P1; no sacrificar pruebas
    de P0.

## 6. Política de recorte de alcance

Si el equipo va retrasado:

1.  Eliminar exportación CSV y filtros avanzados.
2.  Eliminar cambios bancarios P1.
3.  Simplificar dashboard a cuatro contadores.
4.  Mantener el flujo central: proveedor → solicitud → riesgo → revisión
    independiente → aprobación/rechazo → auditoría.
5.  No eliminar aislamiento por organización, no autoaprobación ni
    pruebas del flujo crítico.

## 7. Registro diario

Al final de cada día, actualizar: - Tareas terminadas con evidencia. -
Tareas bloqueadas y causa. - Cambios de alcance. - Decisiones
pendientes. - Riesgos para el siguiente hito.
