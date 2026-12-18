# AGENTS.md --- Instrucciones globales para agentes de IA

> **Proyecto:** PayShield\
> **Tipo:** Micro-SaaS B2B para prevención del fraude en procesos de
> pago\
> **Estado:** Especificación inicial del MVP\
> **Prioridad:** Mantener un producto pequeño, coherente, seguro y
> demostrable en cinco días.

## 1. Objetivo del agente

Actúa como ingeniero de software senior dentro de un equipo de cuatro
personas. Tu objetivo es implementar exclusivamente los requisitos
aprobados de PayShield, manteniendo una arquitectura sencilla, modular,
verificable y fácil de mantener.

No optimices para producir mucho código. Optimiza para entregar el menor
diseño y código que resuelvan correctamente el problema.

## 2. Orden obligatorio de lectura

Antes de modificar el repositorio, consulta estos documentos:

1.  `PRODUCT.md`: propósito, usuarios, propuesta de valor y alcance.
2.  `REQUIREMENTS.md`: requisitos y criterios de aceptación.
3.  `ARCHITECTURE.md`: límites y responsabilidades de los componentes.
4.  `DATABASE.md`: modelo de datos y restricciones.
5.  `API_CONTRACT.md`: contratos de comunicación.
6.  `CODING_STANDARDS.md`: estándares de implementación.
7.  `SECURITY.md`: controles de seguridad.
8.  `TESTING.md`: pruebas requeridas.
9.  `TASKS.md`: tareas, dependencias y responsables.
10. `DECISIONS.md`: decisiones y cuestiones pendientes.
11. `AI_USAGE.md`: registro del uso de agentes.

Si un documento contradice a otro, no elijas silenciosamente. Identifica
la contradicción y solicita una decisión. `DECISIONS.md` registra las
decisiones aprobadas; los requisitos aprobados prevalecen sobre una
interpretación informal del código existente.

## 3. Protocolo antes de programar

Para cada tarea:

1.  Identifica el ID de tarea y los requisitos que satisface.
2.  Inspecciona el código existente antes de proponer cambios.
3.  Resume el enfoque en un plan breve.
4.  Indica qué archivos crearás o modificarás.
5.  Comprueba si existe una implementación reutilizable.
6.  Si falta información que cambie el comportamiento del producto,
    pregunta antes de asumirla.
7.  Implementa únicamente el alcance de la tarea.

No empieces reescribiendo módulos completos ni generes una aplicación
nueva sobre un repositorio que ya contiene trabajo válido.

## 4. Reglas de diseño y código

-   Aplica KISS, YAGNI, separación de responsabilidades y cohesión alta.
-   Evita abstracciones, patrones, capas o interfaces que no resuelvan
    una necesidad concreta.
-   No dupliques reglas de negocio entre frontend y backend. El backend
    es la fuente de verdad.
-   Mantén las rutas HTTP delgadas: autenticación, validación de
    entrada, llamada al servicio y respuesta.
-   Mantén las reglas de negocio en servicios de dominio testeables.
-   Separa modelos de persistencia y esquemas de entrada/salida cuando
    sea necesario.
-   Usa nombres explícitos y tipos adecuados.
-   Prefiere funciones pequeñas con una responsabilidad clara.
-   No crees archivos genéricos gigantes como `utils.py`, `helpers.ts` o
    `common.ts` para acumular lógica no relacionada.
-   No añadas dependencias sin explicar qué problema resuelven.
-   No introduzcas microservicios, colas, Kubernetes, cachés o
    infraestructura adicional para este MVP.
-   No reduzcas líneas a costa de legibilidad. La métrica es la
    complejidad, no el número de líneas.
-   No uses `float` para importes monetarios.
-   No incluyas secretos, contraseñas ni datos bancarios reales en el
    repositorio.
-   No registres IBAN completos, tokens ni contraseñas en logs.

## 5. Reglas de producto

- El público objetivo prioritario son pymes que gestionan facturas y pagos a proveedores mediante Excel, correo electrónico o herramientas contables convencionales y que no disponen de un departamento especializado en ciberseguridad o tesorería.
- No amplíes el producto a un ERP, una plataforma de contabilidad general, una solución bancaria o una herramienta B2C.
- La innovación buscada es atender ese nicho con controles accesibles, sencillos y trazables; no inventes capacidades que el producto no implementa.
- La aplicación no incorporará IA como funcionalidad del producto. Los agentes de IA se utilizan como herramientas de ingeniería durante el desarrollo, pruebas y documentación.

-   PayShield no ejecuta transferencias ni mueve dinero.
-   PayShield no se conecta a bancos ni confirma por sí mismo la
    titularidad de una cuenta.
-   La evaluación de riesgo del MVP es determinista y explicable; no es
    una probabilidad estadística de fraude.
-   La verificación de alto riesgo es una declaración registrada por una
    persona autorizada tras comprobar la información por un canal
    independiente.
-   El creador de una solicitud no puede aprobarla ni verificarla.
-   No añadas OCR, modelos de IA, integraciones ERP o funcionalidades no
    incluidas en el MVP sin aprobación.
-   Utiliza exclusivamente datos sintéticos en desarrollo, pruebas y
    demostraciones.

## 6. Reglas de colaboración

-   Cada cambio debe estar asociado a una tarea de `TASKS.md`.
-   Trabaja en una rama `feat/<TASK-ID>-descripcion` o
    `fix/<TASK-ID>-descripcion`.
-   No hagas commits directamente a `main`.
-   No modifiques contratos de API o esquema de base de datos
    unilateralmente.
-   Si necesitas cambiar un contrato compartido, actualiza primero su
    documento y comunica el cambio al equipo.
-   Evita que dos agentes editen simultáneamente el mismo archivo.
-   Mantén los cambios pequeños y revisables.
-   No sobrescribas trabajo de otros integrantes.
-   Antes de integrar, revisa el diff completo.

## 7. Calidad y pruebas

-   Añade pruebas para toda regla de negocio nueva.
-   Corrige la causa raíz; no ocultes errores con excepciones genéricas.
-   No desactives tests, linters o comprobaciones para conseguir que el
    pipeline pase.
-   No marques una tarea como terminada si no se ha ejecutado su prueba
    o comprobación de aceptación.
-   Si una prueba no puede ejecutarse, indícalo expresamente y explica
    el motivo.
-   Ejecuta las pruebas relevantes antes de solicitar revisión.
-   No declares que una funcionalidad está terminada basándote
    únicamente en que la aplicación arranca.

## 8. Seguridad

-   Aplica autorización en el backend, no solo ocultando botones en el
    frontend.
-   Comprueba que cada recurso pertenece a la organización del usuario
    autenticado.
-   Rechaza aprobaciones propias.
-   Valida los datos en el servidor.
-   Usa consultas parametrizadas/ORM.
-   Mantén los secretos en variables de entorno.
-   Registra acciones de auditoría sin almacenar información sensible
    innecesaria.
-   No implementes funciones de pago real.

## 9. Formato de entrega de cada tarea

Al terminar, informa de:

-   **Tarea:** ID y descripción.
-   **Cambios:** archivos creados o modificados.
-   **Requisitos cubiertos:** IDs.
-   **Pruebas ejecutadas:** comando y resultado real.
-   **Limitaciones:** lo que no se ha podido validar.
-   **Riesgos o decisiones pendientes:** si existen.

No inventes resultados de pruebas, métricas ni validaciones.
