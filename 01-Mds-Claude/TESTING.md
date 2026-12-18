# TESTING.md --- Estrategia y plan de pruebas

## 1. Objetivo

Demostrar que el MVP funciona y que los controles esenciales no pueden
saltarse mediante llamadas directas a la API.

## 2. Herramientas propuestas

-   Backend: Pytest.
-   Frontend: Vitest.
-   End-to-end: Playwright.
-   Lint y formato: Ruff, ESLint y Prettier.
-   CI: GitHub Actions.

Las herramientas definitivas dependen de la ratificación del stack.

## 3. Niveles de prueba

### Unitarias

Probar reglas aisladas: - Normalización de IBAN. - Validación de
importes. - Detección de discrepancia. - Detección de duplicados. -
Cálculo de puntuación y nivel. - Transiciones válidas de estado. -
Reglas de no autoaprobación.

### Integración

Probar API, base de datos, autenticación y permisos: - Crear
proveedor. - Crear solicitud. - Enviar solicitud y persistir
evaluación. - Verificar solicitud de alto riesgo. - Aprobar/rechazar. -
Registrar auditoría. - Aislar organizaciones.

### End-to-end

Probar el flujo desde la interfaz con usuarios sintéticos: 1. Login como
operador. 2. Crear solicitud. 3. Enviar a revisión. 4. Consultar alerta.
5. Intentar autoaprobar y recibir rechazo. 6. Login como aprobador. 7.
Verificar y aprobar una solicitud de alto riesgo. 8. Consultar
historial.

## 4. Casos de prueba mínimos

  -----------------------------------------------------------------------
  ID                      Escenario               Resultado esperado
  ----------------------- ----------------------- -----------------------
  TC-001                  Login correcto          Token y usuario
                                                  devueltos

  TC-002                  Login incorrecto        401, sin revelar si el
                                                  email existe

  TC-003                  Usuario accede a        Acceso denegado/no
                          recurso de otra         encontrado
                          organización            

  TC-004                  IBAN coincide y         No se activa
                          proveedor verificado    discrepancia

  TC-005                  IBAN no coincide        Hallazgo
                                                  `IBAN_MISMATCH` y
                                                  riesgo alto

  TC-006                  Proveedor no verificado Hallazgo de cuenta no
                                                  verificada

  TC-007                  Número de factura       Hallazgo de duplicidad
                          duplicado para mismo    
                          proveedor               

  TC-008                  Importe no positivo     Validación rechazada

  TC-009                  Moneda distinta de EUR  Validación rechazada en
                                                  MVP

  TC-010                  Operador envía          Estado
                          solicitud               `PENDING_APPROVAL` y
                                                  evaluación guardada

  TC-011                  Creador intenta aprobar Operación rechazada

  TC-012                  Riesgo alto sin         Aprobación bloqueada
                          verificación            

  TC-013                  Riesgo alto con         Aprobación permitida
                          verificación confirmada 
                          por otro usuario        

  TC-014                  Rechazo sin motivo      Validación rechazada

  TC-015                  Solicitud terminal      Conflicto de estado
                          recibe otra aprobación  

  TC-016                  Aprobación válida       Estado `APPROVED` y
                                                  auditoría creada

  TC-017                  Rechazo válido          Estado `REJECTED` y
                                                  auditoría creada

  TC-018                  Auditor intenta         403
                          modificar proveedor     

  TC-019                  Respuesta de proveedor  IBAN enmascarado

  TC-020                  Logs de operación       No contienen IBAN
                                                  completo, contraseña ni
                                                  token
  -----------------------------------------------------------------------

## 5. Pruebas del motor de riesgo

Puntuación propuesta y provisional:

  Regla                                         Puntos
  ------------------------------------------- --------
  IBAN de solicitud distinto del registrado        +70
  Cuenta del proveedor no verificada               +40
  Factura duplicada                                +60
  Solicitud marcada como urgente                   +10
  Importe igual o superior al umbral MVP           +10

-   Puntuación final limitada a 100.
-   `LOW`: 0--19.
-   `MEDIUM`: 20--49.
-   `HIGH`: 50--100.

El umbral de importe propuesto inicialmente es 10.000 EUR. Es un
parámetro de demostración, no un umbral universal de fraude. El equipo
debe poder cambiarlo desde configuración o constantes centralizadas sin
duplicar la regla.

Pruebas específicas: - Ninguna regla activada produce puntuación 0 y
nivel LOW. - IBAN distinto produce al menos 70 y nivel HIGH. - Factura
duplicada produce nivel HIGH. - La suma no supera 100. - Los hallazgos
explican cada incremento. - Recalcular una solicitud no la detecta a sí
misma como duplicada.

## 6. Datos de prueba

-   Utilizar datos sintéticos.
-   No usar IBAN reales de proveedores ni facturas reales.
-   Crear al menos una organización, cuatro roles, dos proveedores y
    varias solicitudes.
-   Incluir escenarios LOW, MEDIUM y HIGH.
-   Mantener datos de prueba reproducibles mediante fixtures o seed
    script.

## 7. Criterios de salida

El MVP no se considera listo si: - Falla alguna prueba de no
autoaprobación. - Falla el aislamiento entre organizaciones. - Una
solicitud de alto riesgo puede aprobarse sin verificación. - El motor de
riesgo no tiene pruebas unitarias. - La auditoría no registra aprobación
y rechazo. - El pipeline no ejecuta las pruebas principales. - La demo
depende de datos manuales no reproducibles.

## 8. Testing Report final

El informe de pruebas debe registrar: - Fecha y versión/commit
probado. - Entorno. - Herramientas y versiones relevantes. - Casos
ejecutados. - Resultado real: PASS, FAIL o NOT RUN. - Incidencias
detectadas. - Incidencias corregidas y pendientes. - Limitaciones de
cobertura.

No declarar porcentajes de cobertura ni pruebas superadas sin evidencia
de ejecución.
