# REQUIREMENTS.md --- Especificación de requisitos

## 1. Convenciones

-   `FR`: requisito funcional.
-   `NFR`: requisito no funcional.
-   `P0`: imprescindible para el MVP.
-   `P1`: importante si queda tiempo.
-   `P2`: fuera del MVP actual.
-   Los requisitos son verificables y deben vincularse a pruebas.

## 2. Contexto de uso y alcance

El sistema se diseña para pymes que gestionan facturas y pagos a proveedores mediante Excel, correo electrónico o herramientas contables convencionales y que no disponen de un departamento especializado en ciberseguridad o tesorería.

PayShield será una capa complementaria de control interno. No sustituirá el programa de contabilidad, no ejecutará transferencias, no se conectará a bancos y no incorporará IA como funcionalidad del producto.

Los requisitos deben mantener la sencillez de uso propia de este segmento. No añadir funciones de ERP, contabilidad general o tesorería avanzada.

## 3. Actores y permisos

  -----------------------------------------------------------------------
  Rol                                 Descripción
  ----------------------------------- -----------------------------------
  `ADMIN`                             Gestiona usuarios y proveedores;
                                      consulta la actividad; puede
                                      revisar solicitudes, respetando la
                                      regla de no autoaprobación.

  `OPERATOR`                          Consulta proveedores y crea/envía
                                      solicitudes; no aprueba ni verifica
                                      sus propias solicitudes.

  `APPROVER`                          Revisa, verifica, aprueba o rechaza
                                      solicitudes de otros usuarios.

  `AUDITOR`                           Consulta datos, solicitudes e
                                      historial; no modifica información.
  -----------------------------------------------------------------------

Toda autorización se comprobará en backend. Ocultar un botón en frontend
no constituye un control de seguridad.

## 4. Requisitos funcionales P0

### Autenticación y organización

**FR-AUTH-01 --- Inicio de sesión**\
El sistema permitirá iniciar sesión con email y contraseña.

Criterios de aceptación: - Credenciales válidas producen una
sesión/token válido. - Credenciales incorrectas producen un error
controlado. - La contraseña nunca se devuelve en una respuesta. - Las
contraseñas se almacenan mediante hash seguro, nunca en texto plano.

**FR-AUTH-02 --- Identidad y rol**\
El sistema devolverá al usuario autenticado su identificador,
organización y rol.

**FR-ORG-01 --- Aislamiento por organización**\
Un usuario solo podrá consultar y modificar recursos pertenecientes a su
organización.

Criterio de aceptación: una petición que intente acceder al ID de un
recurso de otra organización no devuelve sus datos ni permite
modificarlo.

### Proveedores

**FR-SUP-01 --- Alta de proveedor**\
Un usuario autorizado podrá registrar un proveedor con nombre legal,
código interno y cuenta bancaria de referencia.

**FR-SUP-02 --- Consulta y listado**\
Los usuarios autorizados podrán consultar proveedores de su
organización.

**FR-SUP-03 --- Edición de proveedor**\
Los usuarios autorizados podrán modificar los campos permitidos. Los
cambios relevantes deberán generar auditoría.

**FR-SUP-04 --- Estado de verificación bancaria**\
El sistema distinguirá una cuenta bancaria pendiente de verificación de
una cuenta verificada internamente. La verificación deberá registrar
quién la realizó, cuándo y una nota/método de comprobación.

La aplicación no comprobará la titularidad con el banco.

### Solicitudes de pago

**FR-PAY-01 --- Crear borrador**\
Un operador autorizado podrá crear una solicitud con proveedor, número
de factura, importe, moneda, fecha de vencimiento, beneficiario e IBAN
introducido.

**FR-PAY-02 --- Validación de datos**\
El backend validará campos obligatorios, formato del IBAN, importe
positivo y moneda admitida (`EUR` para el MVP).

**FR-PAY-03 --- Enviar a revisión**\
El creador podrá enviar un borrador a revisión. Al enviarlo, el sistema
calculará el riesgo en backend y cambiará el estado a
`PENDING_APPROVAL`.

**FR-PAY-04 --- Inmutabilidad tras el envío**\
Una solicitud enviada no podrá editarse libremente. Si contiene errores,
deberá rechazarse y crearse una nueva solicitud, salvo que una decisión
posterior defina un flujo de corrección.

**FR-PAY-05 --- Consulta y filtros básicos**\
Los usuarios autorizados podrán listar solicitudes de su organización y
consultar su detalle.

### Evaluación de riesgo

**FR-RISK-01 --- Evaluación automática**\
Al enviar una solicitud, el backend ejecutará el motor de reglas y
almacenará puntuación, nivel y motivos.

**FR-RISK-02 --- Discrepancia de IBAN**\
Si el IBAN de la solicitud no coincide con el IBAN de referencia del
proveedor, el sistema añadirá una señal de riesgo alta.

**FR-RISK-03 --- Cuenta no verificada**\
Si la cuenta de referencia del proveedor no está verificada
internamente, el sistema añadirá una señal de riesgo.

**FR-RISK-04 --- Factura duplicada**\
Si existe otra solicitud con la misma organización, proveedor y número
de factura, el sistema añadirá una señal de riesgo.

**FR-RISK-05 --- Importe elevado y urgencia**\
El motor podrá añadir señales por superar el umbral de importe
configurado o por marcar la solicitud como urgente.

**FR-RISK-06 --- Explicabilidad**\
Cada evaluación mostrará los códigos y descripciones de las reglas
activadas. La puntuación no se presentará como probabilidad real de
fraude.

### Revisión y aprobación

**FR-APR-01 --- Aprobar**\
Un usuario con permiso de aprobación podrá aprobar una solicitud
pendiente si cumple las condiciones de revisión.

**FR-APR-02 --- Rechazar**\
Un usuario con permiso podrá rechazar una solicitud pendiente e indicar
un motivo.

**FR-APR-03 --- No autoaprobación**\
El creador de una solicitud no podrá aprobarla, rechazarla ni registrar
su verificación independiente.

**FR-APR-04 --- Alto riesgo**\
Una solicitud clasificada como riesgo alto no podrá aprobarse hasta que
un aprobador distinto del creador registre una verificación
independiente con resultado confirmado y una nota.

**FR-APR-05 --- Trazabilidad de revisión**\
El sistema registrará quién revisó la solicitud, cuándo y cuál fue la
resolución.

### Auditoría y dashboard

**FR-AUD-01 --- Registro de auditoría**\
El sistema registrará las acciones relevantes: creación y modificación
de proveedores, creación y envío de solicitudes, evaluación de riesgo,
verificación, aprobación y rechazo.

**FR-AUD-02 --- Consulta de auditoría**\
Los usuarios autorizados podrán consultar el historial de su
organización. El historial será de solo lectura desde la aplicación.

**FR-DASH-01 --- Resumen**\
El dashboard mostrará, como mínimo, solicitudes pendientes, aprobadas,
rechazadas y alertas de riesgo alto.

## 5. Requisitos P1

**FR-BANK-01 --- Solicitud de cambio bancario**\
Un usuario autorizado podrá solicitar un cambio de cuenta de un
proveedor. La cuenta actual seguirá siendo la referencia hasta que otro
usuario autorizado apruebe el cambio.

**FR-BANK-02 --- Aprobación independiente del cambio**\
El solicitante no podrá aprobar su propio cambio. La aprobación
requerirá una nota de verificación.

**FR-EXP-01 --- Exportación CSV**\
Los usuarios autorizados podrán exportar listados filtrados sin incluir
secretos ni datos sensibles innecesarios.

## 6. Requisitos no funcionales

**NFR-SEC-01 --- Autorización en servidor**\
Todas las operaciones protegidas comprobarán autenticación, rol y
pertenencia a organización.

**NFR-SEC-02 --- Protección de contraseñas**\
Las contraseñas se almacenarán con un algoritmo de hash adaptativo
reconocido.

**NFR-SEC-03 --- Gestión de secretos**\
Claves y credenciales se obtendrán de variables de entorno; no se
incluirán en Git.

**NFR-SEC-04 --- Validación**\
Las entradas se validarán en backend. No se confiará en validaciones
exclusivas de frontend.

**NFR-SEC-05 --- Minimización de logs**\
No se registrarán contraseñas, tokens ni IBAN completos.

**NFR-DATA-01 --- Integridad monetaria**\
Los importes usarán un tipo decimal exacto, no coma flotante binaria.

**NFR-DATA-02 --- Fechas**\
Los timestamps se almacenarán en UTC y se mostrarán en la zona horaria
del usuario o del navegador.

**NFR-MAINT-01 --- Modularidad**\
Frontend, API, lógica de negocio y persistencia tendrán
responsabilidades separadas.

**NFR-MAINT-02 --- Tipado y estilo**\
El código usará type hints en Python y TypeScript en frontend, además de
linters/formateadores configurados.

**NFR-TEST-01 --- Pruebas del flujo crítico**\
Las reglas de riesgo, la no autoaprobación, la aprobación de alto riesgo
y el aislamiento por organización tendrán pruebas automatizadas.

**NFR-PERF-01 --- Rendimiento de demostración**\
Con datos sintéticos y una carga de demostración pequeña, las
operaciones habituales deberán responder de forma fluida. El equipo
fijará y medirá un umbral concreto tras disponer del entorno.

**NFR-UX-01 --- Mensajes comprensibles**\
Los errores de validación y las alertas explicarán qué debe revisar el
usuario, sin revelar detalles internos sensibles.

## 7. Reglas de negocio

**BR-01 --- Moneda**\
El MVP trabaja únicamente con EUR.

**BR-02 --- Estados de solicitud**\
`DRAFT`, `PENDING_APPROVAL`, `APPROVED`, `REJECTED`.

**BR-03 --- Estados terminales**\
Una solicitud aprobada o rechazada no puede volver a enviarse ni
modificarse en el MVP.

**BR-04 --- Separación de funciones**\
Ningún usuario puede aprobar o verificar una solicitud creada por él
mismo.

**BR-05 --- Riesgo alto**\
Una solicitud de riesgo alto exige verificación independiente confirmada
antes de la aprobación.

**BR-06 --- Riesgo explicable**\
El sistema almacena los motivos que han contribuido a la evaluación.

**BR-07 --- Alcance financiero**\
El estado `APPROVED` significa aprobación interna, no pago ejecutado.

## 8. Criterios de aceptación de extremo a extremo

1.  Un operador inicia sesión y crea una solicitud con el IBAN correcto
    de un proveedor verificado.
2.  Al enviarla, el sistema la clasifica conforme a las reglas y la deja
    pendiente de aprobación.
3.  El mismo operador intenta aprobarla y el backend rechaza la
    operación.
4.  Un aprobador diferente la revisa y puede aprobarla si cumple las
    reglas.
5.  Se crea otra solicitud con un IBAN distinto; el sistema activa la
    señal de discrepancia y la clasifica como alto riesgo.
6.  El aprobador registra una verificación independiente confirmada y
    una nota.
7.  El aprobador puede aprobarla; sin esa verificación, el backend debe
    bloquear la aprobación.
8.  Todas las acciones aparecen en el historial de auditoría.
9.  Un usuario de otra organización no puede acceder a la solicitud ni a
    sus datos.
