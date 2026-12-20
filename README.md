# PayShield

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

Todos los usuarios usan la contraseña local `DemoPassword-OnlyForLocal`:

| Email | Rol | Permisos previstos |
| --- | --- | --- |
| `admin@demo.local` | `ADMIN` | Gestionar usuarios, configuración y proveedores; consultar solicitudes y actividad. No verifica ni aprueba. |
| `operator@demo.local` | `OPERATOR` | Gestionar proveedores y sus cuentas; crear y enviar solicitudes. No verifica ni aprueba. |
| `approver@demo.local` | `APPROVER` | Verificar cuentas y aprobar o rechazar solicitudes de otros usuarios. |
| `approver2@demo.local` | `APPROVER` | Segundo aprobador, para la doble aprobación. |
| `auditor@demo.local` | `AUDITOR` | Consultar proveedores, solicitudes e historial; sin modificaciones. |
| `admin@otra.local` | `ADMIN` | Administra una segunda organización; sirve para comprobar el aislamiento de datos. |

El backend aplica las migraciones al arrancar; el seed se ejecuta después y también crea proveedores ficticios. Los paneles de cada rol son preliminares y sus cifras son ilustrativas, salvo el número de proveedores. La API de solicitudes todavía no está implementada.

Endpoints implementados:

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `GET /api/v1/suppliers` (`search`, `limit`, `offset`) y `GET /api/v1/suppliers/{id}`: todos los roles.
- `POST /api/v1/suppliers` y `PATCH /api/v1/suppliers/{id}`: `ADMIN` u `OPERATOR`.
- `GET /api/v1/suppliers/{id}/bank-accounts`: historial de cuentas, todos los roles.
- `POST /api/v1/suppliers/{id}/bank-accounts`: registrar una cuenta o solicitar un cambio, `ADMIN` u `OPERATOR`.
- `POST /api/v1/suppliers/{id}/bank-accounts/{account_id}/verification`: verificar o rechazar, `APPROVER` distinto de quien la registró.

Cada usuario accede solo a los proveedores de su organización y el IBAN se devuelve enmascarado. Una cuenta nueva queda pendiente y no sustituye a la activa hasta que se verifica; si se rechaza, la anterior sigue activa. La verificación es una declaración interna: PayShield no consulta al banco.

La contraseña se almacena con Argon2id y el acceso devuelve un token JWT con expiración. Los permisos se validan en backend; el frontend solo refleja la identidad y el rol.

Pruebas del backend (usan una base de datos aparte, `payshield_test`, que se recrea en cada ejecución):

```powershell
docker compose run --rm backend pytest
```

Para detener los servicios:

```powershell
docker compose down
```
