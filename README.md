# PayShield

Resumen de todos los cambios, estado del proyecto y correcciones pendientes en los PDF: `01_DOCUMENTACION/Cambios_en_codigo_y_documentacion.md` (también en PDF).

## Desarrollo local

Desde esta carpeta y con Docker Desktop iniciado:

```powershell
cd 02_SOURCE_CODE
docker compose up -d --build
docker compose run --rm backend python -m scripts.seed_demo
```

Aplicación: `http://localhost:5173/`  
API: `http://localhost:8000/health`

Para cambiar puertos o conservar las sesiones al reiniciar, copia `.env.example` a `.env` y edítalo. Por ejemplo, si el 8000 está ocupado, usa `API_PORT=8001`. Si no defines `JWT_SECRET_KEY`, el backend genera una clave aleatoria en cada arranque.

## Autenticación demo

El formulario de acceso aparece relleno con el operador y su contraseña. Es intencionado, para agilizar la presentación: son cuentas ficticias y la contraseña ya es pública en este repositorio. Debe retirarse antes de cualquier uso real.

Todas las pestañas de un navegador comparten la sesión. Para enseñar varios roles a la vez, usa una ventana de incógnito u otro navegador para cada uno.

Todos los usuarios usan la contraseña local `DemoPassword-OnlyForLocal`:

| Email | Rol | Permisos previstos |
| --- | --- | --- |
| `admin@demo.local` | `ADMIN` | Gestionar usuarios, configuración y proveedores; consultar solicitudes y actividad. No verifica ni aprueba. |
| `operator@demo.local` | `OPERATOR` | Gestionar proveedores y sus cuentas; crear y enviar solicitudes. No verifica ni aprueba. |
| `approver@demo.local` | `APPROVER` | Verificar cuentas y aprobar o rechazar solicitudes de otros usuarios. |
| `approver2@demo.local` | `APPROVER` | Segundo aprobador, para la doble aprobación. |
| `auditor@demo.local` | `AUDITOR` | Consultar proveedores, solicitudes e historial; sin modificaciones. |
| `admin@otra.local` | `ADMIN` | Administra una segunda organización; sirve para comprobar el aislamiento de datos. |

El backend aplica las migraciones al arrancar; el seed se ejecuta después y también crea proveedores y solicitudes ficticias, una por cada situación: borrador, pendiente, doble aprobación, bloqueadas, aprobada y rechazada. Las cifras de los paneles se calculan con los datos guardados.

Endpoints implementados:

- `POST /api/v1/auth/login`, `POST /api/v1/auth/logout` y `GET /api/v1/auth/me`: la sesión viaja en una cookie.
- `GET /api/v1/suppliers` (`search`, `limit`, `offset`) y `GET /api/v1/suppliers/{id}`: todos los roles.
- `POST /api/v1/suppliers` y `PATCH /api/v1/suppliers/{id}`: `ADMIN` u `OPERATOR`.
- `GET /api/v1/suppliers/{id}/bank-accounts`: historial de cuentas, todos los roles.
- `POST /api/v1/suppliers/{id}/bank-accounts`: registrar una cuenta o solicitar un cambio, `ADMIN` u `OPERATOR`.
- `POST /api/v1/suppliers/{id}/bank-accounts/{account_id}/verification`: verificar o rechazar, `APPROVER` distinto de quien la registró.
- `GET /api/v1/payment-requests` (`status`, `supplier_id`, `limit`, `offset`) y `GET /api/v1/payment-requests/{id}`: todos los roles.
- `POST /api/v1/payment-requests`: crear un borrador, `ADMIN` u `OPERATOR`.
- `PATCH /api/v1/payment-requests/{id}` y `POST /api/v1/payment-requests/{id}/submit`: editar o enviar un borrador, solo quien lo creó.
- `POST /api/v1/payment-requests/{id}/reassess`: reevaluar una solicitud bloqueada, `ADMIN` u `OPERATOR`.
- `POST /api/v1/payment-requests/{id}/approve` (`note` opcional) y `POST /api/v1/payment-requests/{id}/reject` (`reason` obligatorio): `APPROVER` distinto de quien la creó y que no haya decidido ya.
- `GET /api/v1/dashboard/summary`: contadores de la organización, todos los roles.
- `GET /api/v1/audit-events` (`entity_type`, `entity_id`, `limit`, `offset`): historial de solo lectura, `ADMIN` o `AUDITOR`.
- `GET /api/v1/users`, `POST /api/v1/users` y `PATCH /api/v1/users/{id}` (`is_active`): gestión de usuarios, `ADMIN`.
- `GET /api/v1/organization` y `PATCH /api/v1/organization` (`approval_threshold_eur`): umbral de doble aprobación, `ADMIN`.

Al enviar una solicitud se aplican las reglas: R01 (proveedor sin cuenta verificada) y R02 (IBAN distinto del verificado) la bloquean; R04 exige dos aprobaciones si el importe alcanza el umbral, 5.000 € por defecto. R03 impide registrar dos veces la misma factura de un proveedor (HTTP 409), sin distinguir mayúsculas, espacios ni signos; si la anterior fue rechazada, se puede volver a presentar.

Antes de cada aprobación la solicitud se evalúa de nuevo: si la cuenta del proveedor ha cambiado, queda bloqueada. Una solicitud bloqueada puede rechazarse. El motivo de estas reglas está en `01_DOCUMENTACION/Decisiones_y_lecciones.md`.

Cada usuario accede solo a los datos de su organización y el IBAN se devuelve enmascarado. Una cuenta nueva queda pendiente y no sustituye a la activa hasta que se verifica; si se rechaza, la anterior sigue activa. La verificación es una declaración interna: PayShield no consulta al banco.

Los IBAN se guardan cifrados con AES-256-GCM y se comparan mediante una huella HMAC-SHA-256 con otra clave. En local, las claves se generan solas la primera vez en el volumen `payshield-keys`, separado de los datos; también pueden definirse en `.env`. Una copia de la base de datos no sirve sin ellas, y `docker compose down -v` borra ambas cosas. No hay rotación automática de claves.

La contraseña se almacena con Argon2id. La sesión es un JWT con expiración dentro de una cookie `HttpOnly` y `SameSite=Strict`, que el código de la página no puede leer. Los permisos se validan en backend; el frontend solo refleja la identidad y el rol.

Pruebas del backend (usan una base de datos aparte, `payshield_test`, que se recrea en cada ejecución):

```powershell
docker compose run --rm backend pytest
docker compose run --rm backend ruff check --no-cache .
```

Pruebas del frontend, con la aplicación iniciada:

```powershell
docker compose exec frontend npm run lint
docker compose exec frontend npm test
```

Recorrido completo en el navegador. Necesita Node 22, la aplicación iniciada y los datos de demo, a los que añade dos facturas `E2E-…`. Si cambiaste el puerto del frontend, indícalo en la variable `E2E_URL`:

```powershell
cd frontend
npm ci
npx playwright install chromium
npm run e2e
```

GitHub Actions repite todas estas comprobaciones en cada Pull Request (`.github/workflows/ci.yml`).

Rendimiento (NFR-PERF-01), en una organización aparte de la de demo:

```powershell
docker compose exec backend python -m scripts.measure_performance
```

Resultado del 20/12/2026: p95 de 0,18 s en la operación más lenta (iniciar sesión) y de 0,07 s en el conjunto, con 1.000 solicitudes y 10 usuarios simultáneos; el objetivo es menos de 2 s. Medido en un Apple M5 con 10 núcleos, con Docker y el servidor de desarrollo, y con el cliente en el mismo equipo. No representa un entorno de producción.

Para detener los servicios:

```powershell
docker compose down
```
