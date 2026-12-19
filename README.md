# PayShield

## Desarrollo local

Desde esta carpeta y con Docker Desktop iniciado:

```powershell
cd 02_SOURCE_CODE
docker compose up -d --build
docker compose run --rm backend alembic upgrade head
docker compose run --rm backend python -m scripts.seed_demo
```

Aplicación: `http://localhost:5173/`  
API: `http://localhost:8000/health`

## Autenticación demo

Todos los usuarios usan la contraseña local `DemoPassword-OnlyForLocal`:

| Email | Rol | Permisos previstos |
| --- | --- | --- |
| `admin@demo.local` | `ADMIN` | Gestionar usuarios y proveedores; consultar actividad y revisar solicitudes ajenas. |
| `operator@demo.local` | `OPERATOR` | Consultar proveedores y crear/enviar solicitudes; no aprobar ni verificar las propias. |
| `approver@demo.local` | `APPROVER` | Revisar, verificar, aprobar o rechazar solicitudes de otros usuarios. |
| `auditor@demo.local` | `AUDITOR` | Consultar proveedores, solicitudes e historial; sin modificaciones. |
| `admin@otra.local` | `ADMIN` | Administra una segunda organización; sirve para comprobar el aislamiento de datos. |

El seed debe ejecutarse tras la migración. También crea proveedores ficticios. Los paneles de cada rol son preliminares y sus cifras son ilustrativas, salvo el número de proveedores. La API de solicitudes todavía no está implementada.

Endpoints implementados:

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `GET /api/v1/suppliers` (`search`, `limit`, `offset`) y `GET /api/v1/suppliers/{id}`: todos los roles.
- `POST /api/v1/suppliers` y `PATCH /api/v1/suppliers/{id}`: `ADMIN`.
- `POST /api/v1/suppliers/{id}/verify-bank-account`: `ADMIN` o `APPROVER`, salvo quien registró o cambió la cuenta por última vez.

Cada usuario accede solo a los proveedores de su organización y el IBAN se devuelve enmascarado. Cambiar el titular o el IBAN retira la verificación. La verificación es una declaración interna: PayShield no consulta al banco.

La contraseña se almacena con Argon2id y el acceso devuelve un token JWT con expiración. Los permisos se validan en backend; el frontend solo refleja la identidad y el rol.

Pruebas del backend (usan una base de datos aparte, `payshield_test`, que se recrea en cada ejecución):

```powershell
docker compose run --rm backend pytest
```

Para detener los servicios:

```powershell
docker compose down
```
