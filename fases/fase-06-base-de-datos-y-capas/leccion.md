# Fase 6 · Bases de datos y arquitectura por capas

**Días 24–30 · Semanas 5–6**

Al terminar sabrás guardar datos en una base de datos real con **SQLModel**, organizar una
aplicación grande en módulos y capas, centralizar la configuración y añadir middleware, CORS y
tareas en segundo plano. Comprobarás el valor de la fase 4: **cambiar de memoria a SQL sin
tocar rutas ni servicios**.

Lecturas oficiales:
[Bases de datos SQL](https://fastapi.tiangolo.com/es/tutorial/sql-databases/) ·
[Aplicaciones más grandes](https://fastapi.tiangolo.com/es/tutorial/bigger-applications/) ·
[Configuraciones](https://fastapi.tiangolo.com/es/advanced/settings/) ·
[Lifespan](https://fastapi.tiangolo.com/es/advanced/lifespan/) ·
[Middleware](https://fastapi.tiangolo.com/es/tutorial/middleware/) ·
[CORS](https://fastapi.tiangolo.com/es/tutorial/cors/) ·
[Tareas en segundo plano](https://fastapi.tiangolo.com/es/tutorial/background-tasks/) ·
[Metadata](https://fastapi.tiangolo.com/es/tutorial/metadata/) ·
Complemento: [Alembic](https://alembic.sqlalchemy.org/)

```bash
uv add sqlmodel pydantic-settings alembic "psycopg[binary]"
```

---

## Días 24–25 · SQLModel: tablas y sesiones

**SQLModel** une SQLAlchemy (habla con la base de datos) y Pydantic (valida). Una misma clase
puede ser tabla y modelo.

### Modelos

```python
# practica/fase-06/app/models.py
from sqlmodel import Field, SQLModel


class LibroBase(SQLModel):
    titulo: str = Field(index=True, min_length=1, max_length=200)
    autor: str


class Libro(LibroBase, table=True):            # table=True → es una tabla real
    id: int | None = Field(default=None, primary_key=True)   # None hasta que la BD lo asigne


class LibroCrear(LibroBase):                   # esquema de entrada (no es tabla)
    pass


class LibroPublico(LibroBase):                 # esquema de salida
    id: int
```

Mismo principio de la fase 2: **un modelo por propósito**. Solo `Libro` es tabla.

### Motor y sesión

```python
# practica/fase-06/app/db.py
from collections.abc import Iterator

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import get_settings

settings = get_settings()

# check_same_thread=False solo aplica a SQLite: FastAPI puede usar varios hilos
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args)


def crear_tablas() -> None:
    SQLModel.metadata.create_all(engine)       # crea las tablas que no existan


def get_session() -> Iterator[Session]:
    with Session(engine) as session:           # una sesión por petición
        yield session                          # se cierra sola al salir del with
```

- El **engine** es único para toda la app (mantiene el pool de conexiones).
- La **sesión** es por petición: agrupa las operaciones y se cierra al terminar. Es la
  dependencia con `yield` que preparaste en la fase 4.

### Operaciones básicas

```python
from sqlmodel import select

libro = Libro(titulo="Rayuela", autor="Cortázar")
session.add(libro)          # lo marca para guardar
session.commit()            # lo escribe en la BD
session.refresh(libro)      # recarga datos generados por la BD (el id)

session.get(Libro, 1)                                         # por clave primaria (o None)
session.exec(select(Libro).where(Libro.autor == "Cortázar")).all()   # consulta
session.exec(select(Libro).offset(0).limit(10)).all()         # paginación

session.delete(libro); session.commit()
```

---

## Día 26 · El repositorio SQL (OCP y LSP en acción)

El mismo contrato de la fase 4, otra implementación:

```python
# practica/fase-06/app/repositories/libros.py
from typing import Protocol

from sqlmodel import Session, select

from app.models import Libro


class LibroRepositorio(Protocol):
    def listar(self, offset: int, limit: int) -> list[Libro]: ...
    def obtener(self, libro_id: int) -> Libro | None: ...
    def buscar_por_titulo(self, titulo: str) -> Libro | None: ...
    def agregar(self, titulo: str, autor: str) -> Libro: ...


class RepositorioLibrosSQL:
    def __init__(self, session: Session) -> None:
        self.session = session

    def listar(self, offset: int, limit: int) -> list[Libro]:
        return list(self.session.exec(select(Libro).offset(offset).limit(limit)).all())

    def obtener(self, libro_id: int) -> Libro | None:
        return self.session.get(Libro, libro_id)

    def buscar_por_titulo(self, titulo: str) -> Libro | None:
        return self.session.exec(select(Libro).where(Libro.titulo == titulo)).first()

    def agregar(self, titulo: str, autor: str) -> Libro:
        libro = Libro(titulo=titulo, autor=autor)
        self.session.add(libro)
        self.session.commit()
        self.session.refresh(libro)
        return libro
```

```python
# practica/fase-06/app/dependencies.py
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.core.config import get_settings
from app.db import get_session
from app.repositories.libros import LibroRepositorio, RepositorioLibrosSQL
from app.repositories.memoria import RepositorioLibrosMemoria
from app.services.libros import LibroService

SessionDep = Annotated[Session, Depends(get_session)]


@lru_cache
def _repo_memoria() -> RepositorioLibrosMemoria:
    return RepositorioLibrosMemoria()


def get_repo(session: SessionDep) -> LibroRepositorio:
    if get_settings().repositorio == "memoria":
        return _repo_memoria()
    return RepositorioLibrosSQL(session)


def get_service(repo: Annotated[LibroRepositorio, Depends(get_repo)]) -> LibroService:
    return LibroService(repo)


LibroServiceDep = Annotated[LibroService, Depends(get_service)]
```

`app/repositories/memoria.py` contiene el `RepositorioLibrosMemoria` de la fase 4, con
`listar(offset, limit)` para que cumpla el mismo contrato.

Las reglas de `LibroService` **no cambiaron** respecto a la fase 4 (solo se añadió paginación a
`listar`), y ningún método sabe que ahora hay SQL detrás: eso es **OCP** (añades una
implementación sin modificar el servicio) y **LSP** (las dos implementaciones son
intercambiables).

---

## Día 27 · Configuración centralizada y ciclo de vida

### Settings con `pydantic-settings`

```python
# practica/fase-06/app/core/config.py
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Biblioteca"
    debug: bool = False
    database_url: str = "sqlite:///./biblioteca.db"
    repositorio: str = "sql"                       # "sql" o "memoria"
    cors_origins: list[str] = ["http://localhost:5173"]
    secret_key: str = "cambiar-en-produccion"


@lru_cache          # se lee una sola vez
def get_settings() -> Settings:
    return Settings()
```

`.env`:

```env
APP_NAME=Biblioteca
DEBUG=true
DATABASE_URL=sqlite:///./biblioteca.db
# PostgreSQL: DATABASE_URL=postgresql+psycopg://usuario:clave@localhost:5432/biblioteca
CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

`BaseSettings` lee las variables de entorno (sin distinguir mayúsculas) y del archivo `.env`,
**convierte los tipos** (`"true"` → `True`, el JSON → `list[str]`) y falla al arrancar si algo
no cuadra. Adiós a los `os.getenv` sueltos.

### Lifespan: código al arrancar y al apagar

```python
# practica/fase-06/app/main.py
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import crear_tablas


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    crear_tablas()          # antes de atender peticiones
    yield
    # aquí iría la limpieza al apagar (cerrar clientes HTTP, etc.)
```

---

## Día 28 · Aplicaciones grandes: routers

```text
practica/fase-06/
├── app/
│   ├── __init__.py
│   ├── main.py              # crea la app y registra todo
│   ├── core/config.py       # Settings
│   ├── db.py                # engine y get_session
│   ├── models.py            # tablas y esquemas
│   ├── repositories/        # contratos e implementaciones
│   ├── services/            # reglas de negocio
│   ├── routers/libros.py    # solo HTTP
│   └── dependencies.py      # cableado con Depends
└── .env
```

```python
# practica/fase-06/app/routers/libros.py
from typing import Annotated

from fastapi import APIRouter, Query

from app.dependencies import LibroServiceDep
from app.models import LibroCrear, LibroPublico

router = APIRouter(prefix="/libros", tags=["libros"])


@router.get("", response_model=list[LibroPublico])
def listar(
    servicio: LibroServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return servicio.listar(offset, limit)


@router.post("", response_model=LibroPublico, status_code=201)
def crear(datos: LibroCrear, servicio: LibroServiceDep):
    return servicio.crear(datos.titulo, datos.autor)
```

```python
# practica/fase-06/app/main.py (continuación)
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import libros

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="API de la biblioteca · fase 6",
    lifespan=lifespan,
)
app.include_router(libros.router)
```

Ejecútalo desde `practica/fase-06/` con `uv run fastapi dev app/main.py`.

---

## Día 29 · Middleware, CORS y tareas en segundo plano

### Middleware: código alrededor de cada petición

```python
import time

from fastapi import Request


@app.middleware("http")
async def medir_tiempo(request: Request, call_next):
    inicio = time.perf_counter()
    respuesta = await call_next(request)          # deja pasar la petición a la ruta
    respuesta.headers["X-Process-Time"] = f"{time.perf_counter() - inicio:.4f}"
    return respuesta
```

Útil para cosas transversales: tiempos, ids de petición, logs. No pongas reglas de negocio aquí.

### CORS

Un navegador bloquea que una web en `http://localhost:5173` llame a tu API en
`http://localhost:8000` (otro "origen") salvo que la API lo permita:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,   # nunca ["*"] con credenciales en producción
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Tareas en segundo plano

```python
from fastapi import BackgroundTasks


def registrar_alta(titulo: str) -> None:
    with open("altas.log", "a", encoding="utf-8") as f:
        f.write(f"Nuevo libro: {titulo}\n")


@router.post("/con-aviso", response_model=LibroPublico, status_code=201)
def crear_con_aviso(datos: LibroCrear, servicio: LibroServiceDep, tareas: BackgroundTasks):
    libro = servicio.crear(datos.titulo, datos.autor)
    tareas.add_task(registrar_alta, libro.titulo)   # se ejecuta DESPUÉS de enviar la respuesta
    return libro
```

El cliente recibe su respuesta sin esperar. Para trabajos pesados o que deben reintentarse,
en el futuro se usan colas (Celery, RQ, ARQ).

---

## Día 30 · Migraciones con Alembic

`create_all` crea tablas, pero **no modifica** las existentes. Si añades una columna, necesitas
una **migración**: un script versionado que cambia el esquema de la BD.

```bash
uv run alembic init migrations
```

En `migrations/env.py`:

```python
from sqlmodel import SQLModel

from app import models  # noqa: F401  ← importa los modelos para que se registren
from app.core.config import get_settings

config.set_main_option("sqlalchemy.url", get_settings().database_url)
target_metadata = SQLModel.metadata
```

En `migrations/script.py.mako` añade `import sqlmodel` junto a los demás imports (los modelos
generados usan tipos de SQLModel).

```bash
uv run alembic revision --autogenerate -m "crear tabla libro"   # genera el script comparando modelos y BD
uv run alembic upgrade head                                     # aplica las migraciones pendientes
uv run alembic downgrade -1                                     # deshace la última
```

Revisa siempre el script generado antes de aplicarlo. A partir de aquí, quita `crear_tablas()`
del lifespan en entornos reales: el esquema lo gobierna Alembic.

---

## Buenas prácticas de la fase

- Una capa, una responsabilidad: routers (HTTP), services (negocio), repositories (datos).
- Configuración solo en `Settings`; nada de valores sensibles en el código (12-factor).
- Una sesión por petición vía dependencia con `yield`.
- Esquema de BD versionado con migraciones.
- CORS con orígenes explícitos.
- Middleware solo para asuntos transversales.

Siguiente paso: resuelve `ejercicios.md`.
