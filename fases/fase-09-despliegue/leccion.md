# Fase 9 · Despliegue y producción

**Días 39–40 · Semana 8**

Al terminar, TaskFlow estará empaquetado en Docker, configurado por entorno y publicado en
internet por HTTPS.

Lecturas oficiales:
[Despliegue](https://fastapi.tiangolo.com/es/deployment/) ·
[Versiones de FastAPI](https://fastapi.tiangolo.com/es/deployment/versions/) ·
[HTTPS](https://fastapi.tiangolo.com/es/deployment/https/) ·
[Conceptos](https://fastapi.tiangolo.com/es/deployment/concepts/) ·
[Servidor manual](https://fastapi.tiangolo.com/es/deployment/manually/) ·
[Workers](https://fastapi.tiangolo.com/es/deployment/server-workers/) ·
[Docker](https://fastapi.tiangolo.com/es/deployment/docker/) ·
[Nube](https://fastapi.tiangolo.com/es/deployment/cloud/) ·
[FastAPI Cloud](https://fastapi.tiangolo.com/es/deployment/fastapicloud/) ·
[OpenAPI condicional](https://fastapi.tiangolo.com/es/how-to/conditional-openapi/)

---

## Día 39 · Conceptos y Docker

### 39.1 Lo que cambia en producción

| Concepto | Desarrollo | Producción |
| --- | --- | --- |
| Servidor | `uv run fastapi dev` (recarga automática) | `fastapi run` (sin recarga) |
| Procesos | 1 | varios workers o varios contenedores |
| HTTPS | no | sí, normalmente lo pone el proveedor o un proxy (Traefik, Nginx, Caddy) |
| Reinicio ante fallos | manual | automático (Docker, el proveedor) |
| Configuración | `.env` local | variables de entorno del servidor |
| Documentación `/docs` | visible | según el caso, desactivada |
| Base de datos | SQLite | PostgreSQL gestionado |

### 39.2 Fija las versiones

FastAPI aún está en versiones `0.x`: una versión menor puede traer cambios. `uv.lock` ya fija las
versiones exactas; actualiza a propósito y con las pruebas en verde:

```bash
uv lock --upgrade-package fastapi   # actualiza solo FastAPI (y lo que necesite)
uv run pytest                       # comprueba que nada se rompió
```

### 39.3 Dockerfile

El Dockerfile de la documentación oficial instala con `pip` desde un `requirements.txt`. Como tus
dependencias las gestiona uv, genera ese archivo **exportándolo** desde `uv.lock`:

```bash
uv export --format requirements-txt --no-dev --no-emit-project --output-file requirements.txt
```

Ese `requirements.txt` es solo una exportación para construir la imagen: sigue usando `uv add`
y vuelve a exportarlo cada vez que cambie `uv.lock` (si quieres, añade este paso al CI).
Alternativa: usar uv dentro de la imagen siguiendo su
[guía de Docker](https://docs.astral.sh/uv/guides/integration/docker/).

```dockerfile
# taskflow/Dockerfile
# La misma versión de Python que usas en desarrollo
FROM python:3.15-slim

WORKDIR /code

# 1. Primero solo las dependencias: Docker reutiliza esta capa si no cambian
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# 2. Después el código (cambia más a menudo)
COPY ./app /code/app
COPY ./migrations /code/migrations
COPY ./alembic.ini /code/alembic.ini

# 3. Migraciones y arranque. --proxy-headers: confía en los headers del proxy HTTPS
CMD ["sh", "-c", "alembic upgrade head && fastapi run app/main.py --port 80 --proxy-headers"]
```

`.dockerignore` (lo que no debe entrar en la imagen):

```text
.venv
__pycache__
.pytest_cache
.env
*.db
.git
tests
```

```bash
docker build -t taskflow .
docker run -p 8000:80 --env-file .env taskflow
```

### 39.4 Docker Compose: API + PostgreSQL

```yaml
# taskflow/compose.yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: taskflow
      POSTGRES_PASSWORD: ${DB_PASSWORD}      # se lee de .env, nunca escrita aquí
      POSTGRES_DB: taskflow
    volumes:
      - datos_db:/var/lib/postgresql/data    # los datos sobreviven al reiniciar
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U taskflow"]
      interval: 5s
      retries: 10

  api:
    build: .
    ports:
      - "8000:80"
    environment:
      DATABASE_URL: postgresql+psycopg://taskflow:${DB_PASSWORD}@db:5432/taskflow
      SECRET_KEY: ${SECRET_KEY}
      REPOSITORIO: sql
      DOCS_HABILITADAS: "false"
    depends_on:
      db:
        condition: service_healthy           # espera a que PostgreSQL acepte conexiones

volumes:
  datos_db:
```

```bash
docker compose up --build
```

Dentro de Compose, el host de la base de datos es el **nombre del servicio** (`db`), no
`localhost`.

---

## Día 40 · Configuración de producción y despliegue

### 40.1 Documentación condicional y salud

```python
# app/core/config.py (añadir)
class Settings(BaseSettings):
    ...
    entorno: str = "desarrollo"          # desarrollo | pruebas | produccion
    docs_habilitadas: bool = True
    nivel_log: str = "INFO"
```

```python
# app/main.py
from sqlalchemy import text

from app.db import engine

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
    openapi_url="/openapi.json" if settings.docs_habilitadas else None,  # None apaga /docs y /redoc
)


@app.get("/salud", tags=["sistema"])
def salud() -> dict[str, str]:
    try:
        with engine.connect() as conexion:
            conexion.execute(text("SELECT 1"))     # comprueba que la BD responde
        bd = "ok"
    except Exception:
        bd = "error"
    return {"estado": "ok" if bd == "ok" else "degradado", "base_de_datos": bd}
```

Ocultar `/docs` no es seguridad (la API sigue expuesta); solo reduce lo que se publica. La
seguridad real son la autenticación y los permisos.

### 40.2 Workers

```bash
fastapi run app/main.py --workers 4
```

(Dentro del contenedor se usa `fastapi run` directamente; en tu equipo sería
`uv run fastapi run app/main.py --workers 4`).

Cada worker es un proceso independiente que atiende peticiones. Regla orientativa: tantos
workers como núcleos de CPU. Si despliegas en Kubernetes o en un servicio que replica
contenedores, usa **un proceso por contenedor** y deja que la plataforma escale.

**Consecuencia importante:** con varios procesos, cualquier dato en memoria (repositorio en
memoria, gestor de WebSockets) **no se comparte**. Por eso producción usa `REPOSITORIO=sql`.

### 40.3 Elegir dónde desplegar

| Opción | Cómo | Ideal para |
| --- | --- | --- |
| [FastAPI Cloud](https://fastapi.tiangolo.com/es/deployment/fastapicloud/) | CLI de FastAPI; revisa la página oficial para los pasos actuales | lo más directo |
| Render / Railway / Fly.io | conectas el repositorio de GitHub o subes el `Dockerfile`; añaden HTTPS y PostgreSQL gestionado | aprender con planes gratuitos o baratos |
| Un servidor propio (VPS) | Docker Compose + un proxy con HTTPS automático (Caddy o Traefik) | entender cada pieza |

Pasos comunes:

1. Crear la base de datos PostgreSQL del proveedor y copiar su URL.
2. Configurar las variables de entorno (`DATABASE_URL`, `SECRET_KEY`, `DOCS_HABILITADAS`,
   `CORS_ORIGINS`…) en el panel del proveedor.
3. Desplegar desde el repositorio (idealmente solo si el CI pasa).
4. Comprobar `GET /salud` en la URL pública con `https://`.

### 40.4 Checklist de producción

- [ ] `SECRET_KEY` larga y aleatoria, solo en variables de entorno.
- [ ] `DEBUG=false`, documentación según la decisión del equipo.
- [ ] PostgreSQL gestionado, con copias de seguridad.
- [ ] Migraciones aplicadas al arrancar.
- [ ] CORS limitado a los orígenes reales del frontend.
- [ ] HTTPS activo.
- [ ] `/salud` monitoreado.
- [ ] Logs accesibles.
- [ ] El CI es requisito para desplegar.

¡Con esto terminas la ruta! TaskFlow queda como proyecto de portafolio: API por capas, SOLID,
seguridad, pruebas, CI y desplegada.
