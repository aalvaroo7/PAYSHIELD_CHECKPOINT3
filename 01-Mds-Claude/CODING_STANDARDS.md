# CODING_STANDARDS.md --- Estándares de desarrollo

## 1. Objetivo

Mantener código legible, cohesionado, testeable y pequeño. Los agentes
no deben generar arquitectura innecesaria ni duplicar lógica.

## 2. Principios

-   **KISS:** elegir la solución más sencilla que satisfaga el
    requisito.
-   **YAGNI:** no implementar necesidades hipotéticas.
-   **DRY:** reutilizar lógica cuando exista duplicación real, sin crear
    abstracciones prematuras.
-   **Separation of Concerns:** separar interfaz, API, dominio y
    persistencia.
-   **Single Source of Truth:** las reglas de negocio residen en
    backend.
-   **Fail explicitly:** los errores deben ser visibles y controlados.
-   **Least privilege:** cada rol y componente recibe solo los permisos
    necesarios.

SOLID se aplicará cuando mejore la mantenibilidad; no se crearán
interfaces o clases por cumplir formalmente un patrón.

## 3. Backend Python

-   Usar type hints en funciones públicas y servicios.
-   Usar modelos Pydantic para validar entradas y salidas.
-   Mantener las rutas FastAPI delgadas.
-   Colocar las reglas de negocio en servicios.
-   Usar SQLAlchemy para persistencia.
-   Gestionar cambios de esquema mediante Alembic.
-   Usar `Decimal` para importes.
-   Usar UUID para identificadores.
-   Usar timestamps UTC.
-   No capturar `Exception` de forma genérica salvo en el límite global
    de la aplicación.
-   No devolver trazas internas al cliente.
-   No usar `print()` como sistema de logging.
-   Evitar consultas N+1 evidentes.
-   No añadir un patrón Repository si no existe una necesidad
    demostrable.

### Estructura sugerida

``` text
backend/app/
├── api/v1/
│   ├── endpoints/
│   └── router.py
├── core/
│   ├── config.py
│   ├── security.py
│   └── permissions.py
├── db/
│   ├── session.py
│   └── base.py
├── models/
├── schemas/
└── services/
```

No es obligatorio crear un archivo por cada función. Agrupar por dominio
y mantener cohesión.

## 4. Frontend TypeScript

-   Usar TypeScript; evitar `any`.
-   Separar páginas, componentes reutilizables y llamadas API.
-   Mantener los componentes pequeños y centrados en una
    responsabilidad.
-   No implementar reglas de autorización únicamente en la interfaz.
-   No duplicar el motor de riesgo en el cliente.
-   Centralizar la configuración de la API.
-   Gestionar estados de carga, error y vacío.
-   Validar formularios para mejorar UX, manteniendo siempre la
    validación del servidor.
-   Evitar componentes genéricos con demasiadas propiedades y
    condicionales.
-   No introducir una librería de estado global salvo necesidad real.

### Estructura sugerida

``` text
frontend/src/
├── app/
├── features/
│   ├── auth/
│   ├── dashboard/
│   ├── suppliers/
│   ├── payment-requests/
│   └── audit/
├── components/
└── lib/
    └── api/
```

## 5. Nombres y formato

-   Nombres descriptivos y consistentes.
-   Python: `snake_case` para funciones y variables; `PascalCase` para
    clases.
-   TypeScript: `camelCase` para variables y funciones; `PascalCase`
    para componentes y tipos.
-   Constantes de reglas con nombres explícitos.
-   Evitar abreviaturas ambiguas.
-   Formatear automáticamente con Ruff y Prettier.
-   Aplicar ESLint al frontend.

## 6. Funciones y complejidad

-   Una función debe tener una responsabilidad reconocible.
-   Evitar anidar condicionales profundamente.
-   Extraer una función cuando aporte nombre, reutilización o claridad.
-   No fragmentar código en decenas de funciones triviales.
-   No medir calidad solo por líneas de código.
-   No duplicar validaciones complejas en varios lugares.
-   Mantener las reglas de riesgo declarativas y fáciles de probar.

## 7. Errores y respuestas

-   Utilizar errores de dominio identificables.
-   Traducir errores de dominio a códigos HTTP en la capa API.
-   No exponer SQL, stack traces ni detalles internos.
-   Mantener un formato de error común según `API_CONTRACT.md`.
-   Los errores esperados deben tener mensajes comprensibles.

## 8. Dependencias

Antes de añadir una dependencia, el agente debe explicar: 1. Qué
requisito satisface. 2. Por qué la biblioteca estándar o las
dependencias actuales no bastan. 3. Su impacto en mantenimiento y
despliegue.

No instalar paquetes duplicados ni librerías de gran tamaño para
resolver tareas triviales.

## 9. Git

-   Ramas: `feat/<id>-descripcion`, `fix/<id>-descripcion`,
    `docs/<id>-descripcion`.
-   Commits pequeños y descriptivos.
-   No commits directamente a `main`.
-   No subir `.env`, secretos, datos reales o artefactos generados.
-   Revisar `git diff` antes de commit.
-   Cada PR debe indicar tarea, requisitos cubiertos, pruebas y riesgos.

## 10. Definition of Done

Una tarea solo está terminada cuando: - Cumple sus criterios de
aceptación. - Está implementada en la capa correcta. - Tiene pruebas
apropiadas. - Pasa lint/typecheck/test relevantes. - No introduce
secretos ni datos reales. - La documentación afectada está
actualizada. - El diff ha sido revisado. - Se han comunicado
limitaciones conocidas.
