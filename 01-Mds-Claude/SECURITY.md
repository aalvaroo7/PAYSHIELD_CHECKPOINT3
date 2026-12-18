# SECURITY.md --- Requisitos de seguridad

## 1. Objetivo y límites

PayShield procesa datos relacionados con proveedores y solicitudes de
pago. Aunque el MVP no mueve dinero, una manipulación de datos o de
aprobaciones podría generar decisiones internas incorrectas.

Este documento define controles mínimos para el prototipo. No constituye
una certificación, auditoría formal ni garantía de cumplimiento
normativo.

## 2. Activos a proteger

-   Credenciales y sesiones de usuario.
-   Datos de organización y usuarios.
-   Datos de proveedores.
-   IBAN y nombre del beneficiario.
-   Importe y detalles de solicitudes.
-   Evaluaciones de riesgo.
-   Historial de auditoría.
-   Secretos de despliegue.

## 3. Amenazas principales

  -----------------------------------------------------------------------
  Amenaza                 Impacto                 Control
  ----------------------- ----------------------- -----------------------
  Robo de credenciales    Acceso no autorizado    Hash de contraseña,
                                                  expiración de token y
                                                  secretos protegidos

  Acceso entre            Exposición de datos     Filtro obligatorio por
  organizaciones                                  organización en backend

  Autoaprobación          Fraude interno o        Regla de dominio y
                          conflicto de funciones  prueba automatizada

  Manipulación del riesgo Aprobación indebida     Riesgo calculado
  desde frontend                                  exclusivamente en
                                                  backend

  Cambio fraudulento de   Desvío potencial de     Comparación con cuenta
  IBAN                    pagos                   de referencia,
                                                  verificación y
                                                  auditoría

  Inyección SQL           Lectura/modificación de ORM y consultas
                          datos                   parametrizadas

  Exposición de secretos  Compromiso del sistema  Variables de entorno y
                                                  `.gitignore`

  Fuga por logs           Exposición de           Enmascaramiento y
                          información             minimización

  Abuso de rol            Acciones no autorizadas RBAC en backend

  Alteración de auditoría Pérdida de trazabilidad API de auditoría solo
                                                  lectura y permisos de
                                                  BD restringidos
  -----------------------------------------------------------------------

## 4. Autenticación

-   Contraseñas con hash adaptativo reconocido, preferentemente
    Argon2id.
-   Nunca almacenar ni registrar contraseñas en claro.
-   Tokens firmados con secreto robusto desde entorno.
-   Definir expiración de tokens.
-   No incluir secretos ni datos bancarios en claims.
-   En producción, utilizar HTTPS.
-   El registro público de usuarios queda fuera del MVP; las cuentas se
    crean mediante administración o seed de demo.

## 5. Autorización

-   Aplicar RBAC en backend.
-   Verificar rol en cada operación sensible.
-   Verificar `organization_id` para cada recurso.
-   No aceptar `organization_id`, `created_by`, `reviewed_by` o rol
    enviados por el cliente como fuente de autoridad.
-   El actor se obtiene de la identidad autenticada.
-   Prohibir autoaprobación y autoverificación.
-   Los usuarios AUDITOR son de solo lectura.

## 6. Protección de datos

-   Usar datos sintéticos durante desarrollo y demostración.
-   Enmascarar IBAN en respuestas y pantallas de consulta.
-   No guardar IBAN completos en logs ni auditoría.
-   No almacenar documentos reales ni información personal innecesaria.
-   Mantener los datos de una organización separados de los de otras.
-   Limitar los campos de auditoría a la información necesaria para
    reconstruir una acción.

Para un despliegue real deberán evaluarse controles adicionales, como
cifrado gestionado de datos en reposo, gestión de claves, política de
conservación, copias de seguridad y obligaciones legales aplicables.

## 7. Validación y API

-   Validar entradas en backend con esquemas.
-   Validar importe positivo y moneda permitida.
-   Normalizar IBAN antes de comparar.
-   Validar el formato y checksum del IBAN mediante una biblioteca
    mantenida si se incorpora esa dependencia; no afirmar que esto
    verifica titularidad o existencia de la cuenta.
-   Usar SQLAlchemy/consultas parametrizadas.
-   Configurar CORS con orígenes permitidos.
-   Limitar errores públicos a mensajes controlados.
-   No exponer stack traces ni configuración.

## 8. Gestión de secretos

-   Mantener `.env` fuera de Git.
-   Incluir `.env.example` solo con valores ficticios.
-   Rotar cualquier secreto que se haya publicado accidentalmente.
-   No pegar tokens o claves en prompts públicos.
-   No incluir credenciales en capturas o presentación.
-   Restringir permisos de repositorio y entorno de despliegue.

## 9. Auditoría

Registrar: - Actor. - Acción. - Entidad afectada. - Fecha y hora. -
Resultado o transición de estado. - Nota de revisión cuando corresponda.

No registrar: - Contraseñas. - Tokens. - IBAN completos. - Claves de
API. - Contenido sensible de documentos.

La aplicación no debe ofrecer endpoints de edición o borrado de eventos
de auditoría.

## 10. Limitaciones del prototipo

-   No se conecta a bancos.
-   No confirma titularidad de cuentas.
-   No ejecuta pagos.
-   No sustituye controles de tesorería, ERP o procedimientos bancarios.
-   No detecta todos los tipos de fraude.
-   La puntuación es una priorización basada en reglas, no una
    probabilidad ni una decisión automatizada definitiva.
-   La verificación depende de que una persona siga un procedimiento
    independiente adecuado.

## 11. Checklist antes de la demo

-   [ ] No hay secretos en el repositorio.
-   [ ] Se utilizan datos sintéticos.
-   [ ] No se muestran IBAN completos innecesariamente.
-   [ ] No se puede aprobar una solicitud propia.
-   [ ] No se puede aprobar riesgo alto sin verificación.
-   [ ] No se puede acceder a otra organización.
-   [ ] Auditor no puede modificar recursos.
-   [ ] Las acciones sensibles generan auditoría.
-   [ ] Los errores no revelan detalles internos.
