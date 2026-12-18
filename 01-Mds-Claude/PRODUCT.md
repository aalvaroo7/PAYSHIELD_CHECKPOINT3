# PRODUCT.md --- Definición del producto PayShield

## 1. Resumen ejecutivo

**PayShield** es una aplicación web B2B orientada a pequeñas y medianas
empresas que ayuda a reducir el riesgo de fraude en sus procesos
internos de pago a proveedores.

La aplicación centraliza proveedores, datos bancarios de referencia y
solicitudes de pago. Antes de que una solicitud pueda considerarse
aprobada, PayShield compara los datos introducidos con los datos
registrados, aplica reglas de riesgo explicables y exige una revisión
independiente cuando corresponde.

**PayShield no realiza transferencias, no custodia fondos y no verifica
directamente con los bancos la titularidad de las cuentas.** Es una capa
de control interno, revisión y trazabilidad.

## 2. Problema

PayShield se dirige específicamente a pequeñas y medianas empresas (pymes) que gestionan facturas y pagos a proveedores mediante Excel, correo electrónico o herramientas contables convencionales, y que no disponen de un departamento especializado en ciberseguridad o tesorería.

En este contexto, la revisión de facturas y cambios de cuenta bancaria puede depender de comprobaciones manuales, correos dispersos y procedimientos poco formalizados. Esto dificulta detectar manipulaciones, duplicidades o solicitudes sospechosas, así como demostrar quién revisó y autorizó una operación.

El problema prioritario del MVP es el riesgo de que una factura manipulada o una solicitud con datos bancarios modificados avance hasta recibir una aprobación interna sin una revisión independiente.

### Hipótesis de problema que debemos validar

- Este segmento necesita controles de prevención del fraude más estructurados que los que puede ofrecer una hoja de cálculo o una cadena de correos.
- La doble revisión puede reducir el riesgo de que una persona cree y apruebe su propia solicitud.
- Un historial centralizado facilita reconstruir quién creó, revisó, verificó o aprobó una solicitud.
- Algunas pymes podrían pagar por una herramienta especializada, sencilla de implantar y que no requiera sustituir su programa de contabilidad.

Estas afirmaciones son hipótesis de producto, no resultados de entrevistas ni pruebas comerciales realizadas.

## 3. Público objetivo

### Segmento inicial confirmado por el equipo

Pymes que:

- Gestionan facturas y pagos a proveedores mediante Excel, correo electrónico o herramientas contables convencionales.
- No disponen de un departamento especializado en ciberseguridad o tesorería.
- Pagan facturas de varios proveedores y necesitan controlar cambios en sus datos bancarios.
- Tienen personal administrativo o financiero reducido.
- Necesitan separar la creación de una solicitud y su aprobación sin implantar un ERP completo.

### Fuera del segmento prioritario

- Grandes empresas con departamentos especializados y plataformas avanzadas de tesorería.
- Organizaciones que buscan sustituir su ERP o programa de contabilidad.
- Particulares y consumidores finales (B2C).
- Entidades que necesitan ejecutar transferencias o conectarse directamente con bancos.

## 4. Propuesta de valor

**“Controles de prevención del fraude en facturas y pagos a proveedores, sin necesidad de disponer de un departamento especializado ni sustituir las herramientas de gestión existentes.”**

PayShield aporta:

- Comparación de los datos bancarios de una solicitud con los datos de referencia del proveedor.
- Detección de señales de riesgo mediante reglas transparentes.
- Separación entre creación y aprobación.
- Verificación manual documentada de incidencias mediante un canal independiente.
- Historial de auditoría de las acciones relevantes.
- Panel sencillo para visualizar solicitudes y alertas.
- Un flujo de control complementario a Excel, correo electrónico o herramientas contables convencionales.

## 5. Flujo principal del producto

1.  Un administrador registra una organización y sus usuarios.
2.  Se registra un proveedor y su cuenta bancaria de referencia.
3.  Un operador crea una solicitud con los datos de una factura.
4.  El backend compara los datos de la solicitud con los datos del
    proveedor.
5.  El motor de reglas calcula un nivel de riesgo y explica los motivos.
6.  La solicitud pasa a revisión.
7.  Un aprobador distinto del creador revisa la solicitud.
8.  Si el riesgo es alto, el aprobador registra una verificación
    independiente y su resultado.
9.  El aprobador aprueba o rechaza la solicitud.
10. Las acciones quedan reflejadas en el historial de auditoría.

La aprobación de PayShield es una aprobación interna. No equivale a una
orden bancaria ni ejecuta un pago.

## 6. Alcance del MVP de cinco días

### Imprescindible (P0)

-   Inicio de sesión con usuarios de demostración o usuarios creados por
    un administrador.
-   Separación de datos por organización.
-   Roles: `ADMIN`, `OPERATOR`, `APPROVER` y `AUDITOR`.
-   Alta, consulta y edición básica de proveedores.
-   Registro de la cuenta bancaria de referencia del proveedor.
-   Creación y envío de solicitudes de pago.
-   Comparación del IBAN de la solicitud con el IBAN registrado.
-   Motor de riesgo determinista con motivos explicables.
-   Flujo de aprobación y rechazo.
-   Prohibición de autoaprobación.
-   Verificación manual documentada para solicitudes de alto riesgo.
-   Historial de auditoría.
-   Dashboard con contadores básicos.
-   Pruebas automatizadas de las reglas y del flujo crítico.

### Importante si el tiempo lo permite (P1)

-   Solicitudes de cambio de cuenta bancaria de proveedor con aprobación
    independiente.
-   Filtros avanzados y exportación CSV.
-   Búsqueda y paginación.
-   Mejoras de accesibilidad y experiencia de usuario.

### Fuera del MVP (P2)

-   OCR o extracción automática de facturas PDF.
-   Integraciones con bancos, ERP o programas de contabilidad.
-   Ejecución de transferencias.
-   Envío real de correos o SMS.
-   Modelos de machine learning o LLM para detectar fraude.
-   Aplicación móvil nativa.
-   Suscripciones y facturación SaaS reales.
-   Certificaciones o afirmaciones de cumplimiento normativo.

## 7. Diferenciación

PayShield no pretende competir con una plataforma bancaria ni sustituir un ERP o programa de contabilidad. Su nicho es más concreto: pymes que actualmente dependen de Excel, correo electrónico o herramientas convencionales y que carecen de un equipo especializado en ciberseguridad o tesorería.

Su foco es **convertir controles básicos de prevención del fraude en un procedimiento sencillo, centralizado y trazable**, especialmente ante cambios de datos bancarios, facturas duplicadas y solicitudes de pago sospechosas.

La innovación buscada es de especialización y accesibilidad: acercar controles de doble revisión, evaluación de señales de riesgo y auditoría a empresas que podrían no disponer de herramientas específicas para ello.

La diferenciación y la disposición a pagar deberán validarse mediante entrevistas a pymes y comparación con sus procedimientos actuales. No se afirma que el mercado carezca de competidores.

## 8. Modelo de negocio hipotético

Modelo propuesto: SaaS B2B mediante suscripción.

Posibles variables de precio a validar:

-   Número de usuarios.
-   Número mensual de solicitudes revisadas.
-   Número de organizaciones o sedes.
-   Funciones de auditoría y exportación.
-   Integraciones futuras.

No fijar precios ni afirmar disposición a pagar sin entrevistas o
pruebas comerciales.

## 9. Métricas de éxito del MVP

Métricas que el prototipo puede medir:

-   Número de solicitudes creadas.
-   Número y porcentaje de solicitudes clasificadas como riesgo bajo,
    medio o alto.
-   Número de solicitudes aprobadas y rechazadas.
-   Número de solicitudes pendientes.
-   Tiempo entre envío y resolución.
-   Número de verificaciones registradas.
-   Número de intentos de autoaprobación bloqueados en pruebas.

No presentar el número de alertas como número de fraudes reales
detectados. El sistema identifica señales de riesgo, no confirma
delitos.

## 10. Supuestos y cuestiones abiertas

| ID | Supuesto o cuestión | Estado |
|---|---|---|
| A-01 | El producto será B2B y se dirigirá a pymes que gestionan facturas y pagos mediante Excel, correo electrónico o herramientas contables convencionales, sin departamento especializado en ciberseguridad o tesorería. | Nicho confirmado por el equipo. |
| A-02 | El MVP será una aplicación web. | Propuesto. |
| A-03 | Se utilizarán datos sintéticos. | Obligatorio para el prototipo. |
| A-04 | El riesgo se calculará con reglas deterministas. | Propuesto para reducir complejidad. |
| A-05 | La aplicación no incorporará IA como funcionalidad del producto. | Confirmado por el equipo; la IA se utilizará durante el desarrollo y las pruebas. |
| A-06 | La aprobación será interna y no ejecutará pagos. | Límite del producto. |
| A-07 | La arquitectura propuesta será React, FastAPI y PostgreSQL. | Provisional; requiere ratificación del equipo. |

## 11. Restricciones

-   Equipo de cuatro integrantes.
-   Plazo de implementación disponible: cinco días.
-   La entrega exige MVP funcional, documentación técnica y de negocio,
    pruebas, presentación y evidencia del uso de agentes de IA.
-   No se conoce todavía la disponibilidad diaria exacta de todos los
    integrantes.
-   El alcance debe reducirse si amenaza la finalización y validación
    del flujo principal.
