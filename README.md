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

El seed debe ejecutarse tras la migración. Los paneles de cada rol son preliminares y sus cifras son ilustrativas; las APIs de proveedores y solicitudes todavía no implementan esos permisos.

Endpoints implementados:

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

La contraseña se almacena con Argon2id y el acceso devuelve un token JWT con expiración. Los permisos se validan en backend; el frontend solo refleja la identidad y el rol.

Para detener los servicios:

```powershell
docker compose down
```
