# AI_USAGE.md --- Uso de agentes de IA y evaluación

## 1. Objetivo

**Decisión del equipo:** PayShield no incorporará IA como funcionalidad del producto. La IA se utilizará como herramienta de ingeniería durante el desarrollo, las pruebas, la revisión y la documentación.

Documentar de forma verificable cómo se utilizan agentes de IA en
planificación, diseño, implementación, revisión y pruebas de PayShield.

La asignatura exige utilizar herramientas agénticas y demostrar su
contribución. Este archivo debe registrar el uso real; no debe
rellenarse con actividades que no hayan ocurrido.

## 2. Usos previstos

  -----------------------------------------------------------------------
  Fase                    Uso del agente          Validación humana
  ----------------------- ----------------------- -----------------------
  Ideación                Comparar problemas,     Contrastar fuentes y
                          usuarios y propuestas   decidir alcance
                          de valor                

  Requisitos              Proponer historias,     Revisar ambigüedades y
                          reglas y criterios de   aprobar requisitos
                          aceptación              

  Arquitectura            Proponer componentes,   Evaluar complejidad,
                          flujos y modelo de      seguridad y viabilidad
                          datos                   

  Desarrollo backend      Generar implementación  Revisar lógica,
                          acotada a tareas        contratos y pruebas

  Desarrollo frontend     Generar componentes y   Revisar UX, integración
                          formularios             y accesibilidad

  Testing                 Proponer casos y        Ejecutar pruebas y
                          generar pruebas         comprobar resultados

  Seguridad               Revisar amenazas y      Verificar controles
                          posibles fallos         reales

  Documentación           Redactar borradores     Contrastar con el
                          técnicos                producto implementado

  Revisión                Analizar diffs y        El equipo decide si
                          detectar problemas      acepta los cambios
  -----------------------------------------------------------------------

## 3. Herramientas

Registrar las herramientas realmente utilizadas:

  -----------------------------------------------------------------------
  Herramienta       Uso real          Integrante        Fecha
  ----------------- ----------------- ----------------- -----------------
  Pendiente de      No declarar uso   Pendiente         Pendiente
  completar         hasta que ocurra                    

  -----------------------------------------------------------------------

Ejemplos posibles: Codex, Claude Code, GitHub Copilot u otros agentes
aprobados por el equipo.

## 4. Flujo de trabajo con agentes

1.  El integrante selecciona una tarea de `TASKS.md`.
2.  Proporciona al agente los documentos relevantes y el ID de
    requisito.
3.  Solicita primero un plan y los archivos que pretende modificar.
4.  Revisa el plan antes de autorizar cambios relevantes.
5.  El agente implementa una parte acotada.
6.  El agente propone o ejecuta pruebas.
7.  El integrante revisa el diff y ejecuta las comprobaciones.
8.  Otro integrante revisa el cambio cuando sea posible.
9.  Se integra mediante Pull Request.
10. Se registra el uso y la validación en este documento.

## 5. Reglas para evitar código generado de baja calidad

-   No pedir "construye toda la aplicación" en un único prompt.
-   Proporcionar contexto, requisitos y límites de archivos.
-   Solicitar cambios pequeños y verificables.
-   Exigir explicación de decisiones y dependencias.
-   No aceptar código que no se pueda explicar.
-   No aceptar pruebas inventadas o no ejecutadas.
-   Revisar autorización en backend.
-   Comprobar que no se duplica lógica.
-   Ejecutar lint, tests y build.
-   Mantener al equipo responsable del resultado final.

## 6. Plantilla de registro de uso

Copiar una entrada por actividad significativa:

### Registro AI-\[número\]

-   **Fecha y hora:**
-   **Integrante:**
-   **Herramienta/modelo:**
-   **Fase:** ideación / requisitos / arquitectura / código / testing /
    revisión / documentación.
-   **Tarea relacionada:**
-   **Contexto/documentos proporcionados:**
-   **Objetivo del prompt:**
-   **Resumen del prompt (sin secretos):**
-   **Archivos afectados:**
-   **Resultado propuesto por el agente:**
-   **Cambios aceptados/rechazados:**
-   **Validación humana realizada:**
-   **Comandos/tests ejecutados y resultado:**
-   **Errores detectados:**
-   **Correcciones realizadas:**
-   **Beneficio observado:**
-   **Limitaciones o riesgos:**

## 7. Evaluación de beneficios

Evaluar al final del proyecto con evidencia:

  -----------------------------------------------------------------------
  Dimensión               Qué medir/observar      Evidencia
  ----------------------- ----------------------- -----------------------
  Velocidad               Tiempo aproximado de    Registro de tareas
                          una tarea con IA frente 
                          a estimación del equipo 

  Calidad                 Defectos encontrados en PR, issues, tests
                          revisión y pruebas      

  Mantenibilidad          Claridad del código y   Revisión de código
                          facilidad para          
                          modificarlo             

  Cobertura               Casos de prueba         Testing Report
                          propuestos y realmente  
                          ejecutados              

  Documentación           Tiempo y calidad de los Historial de documentos
                          borradores              

  Riesgos                 Errores, dependencias   Registro de incidencias
                          innecesarias o código   
                          incorrecto generado     
  -----------------------------------------------------------------------

No atribuir una mejora porcentual a la IA sin una medición comparable.

## 8. Riesgos del uso de IA

-   Alucinación de APIs, bibliotecas o comportamientos.
-   Generación de código redundante o innecesariamente complejo.
-   Inconsistencias entre módulos desarrollados por agentes distintos.
-   Pruebas que reflejan la implementación y no el requisito.
-   Exposición accidental de secretos o datos personales.
-   Cambios amplios que sobrescriben trabajo válido.

Mitigación: especificaciones versionadas, tareas pequeñas, contratos
compartidos, revisión humana, pruebas automatizadas y uso de datos
sintéticos.

## 9. Evidencias para la presentación

Conservar: - Prompts representativos sin credenciales. - Historial de
commits y Pull Requests. - Capturas del pipeline. - Resultados de
pruebas. - Ejemplos de una sugerencia de IA corregida por revisión
humana. - Registro de decisiones y beneficios reales.

La presentación debe explicar qué aportó la IA, qué errores produjo y
cómo se verificó el resultado.
