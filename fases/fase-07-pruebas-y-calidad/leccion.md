# Fase 7 · Pruebas y calidad de código

**Días 31–34 · Semana 7**

Al terminar sabrás escribir pruebas unitarias y de integración, aislar la base de datos en las
pruebas, medir cobertura y automatizar todo con pre-commit y CI. Aquí se cobra el diseño de las
fases 4 y 6: **los servicios se prueban sin HTTP y las rutas con piezas reemplazadas**.

Lecturas oficiales:
[Pruebas](https://fastapi.tiangolo.com/es/tutorial/testing/) ·
[Depuración](https://fastapi.tiangolo.com/es/tutorial/debugging/) ·
[Overrides de dependencias](https://fastapi.tiangolo.com/es/advanced/testing-dependencies/) ·
[Tests asíncronos](https://fastapi.tiangolo.com/es/advanced/async-tests/) ·
[Pruebas de lifespan](https://fastapi.tiangolo.com/es/advanced/testing-lifespan/) ·
[Pruebas con base de datos](https://fastapi.tiangolo.com/es/how-to/testing-database/)

```bash
uv add --dev pytest-cov mypy pre-commit     # pytest ya lo instalaste en la fase 0
```

Usamos la app de la **biblioteca** de la fase 6 (`practica/fase-06/`).

---

## Día 31 · pytest y pruebas unitarias

### 31.1 Lo básico

```python
# tests/test_basico.py
import pytest


def sumar(a: int, b: int) -> int:
    return a + b


def test_sumar_dos_positivos():          # el nombre empieza por test_ y describe el caso
    # Arrange (preparar)
    a, b = 2, 3
    # Act (ejecutar)
    resultado = sumar(a, b)
    # Assert (comprobar)
    assert resultado == 5


@pytest.mark.parametrize(("a", "b", "esperado"), [(0, 0, 0), (-1, 1, 0), (10, -3, 7)])
def test_sumar_varios_casos(a: int, b: int, esperado: int):
    assert sumar(a, b) == esperado


def test_division_por_cero_lanza_error():
    with pytest.raises(ZeroDivisionError):
        1 / 0
```

```bash
uv run pytest -v          # -v muestra cada prueba
uv run pytest -k sumar    # solo las que contienen "sumar"
uv run pytest -x          # se detiene en el primer fallo
```

### 31.2 Probar el servicio sin HTTP ni base de datos

```python
# tests/unit/test_libro_service.py
import pytest

from app.models import Libro
from app.services.libros import LibroDuplicado, LibroNoEncontrado, LibroService


class RepositorioEnMemoria:
    """Fake: implementación simple del contrato, solo para pruebas."""

    def __init__(self, libros: list[Libro] | None = None) -> None:
        self.libros = {libro.id: libro for libro in (libros or [])}

    def listar(self, offset: int, limit: int) -> list[Libro]:
        return list(self.libros.values())[offset : offset + limit]

    def obtener(self, libro_id: int) -> Libro | None:
        return self.libros.get(libro_id)

    def buscar_por_titulo(self, titulo: str) -> Libro | None:
        return next((libro for libro in self.libros.values() if libro.titulo == titulo), None)

    def agregar(self, titulo: str, autor: str) -> Libro:
        libro = Libro(id=len(self.libros) + 1, titulo=titulo, autor=autor)
        self.libros[libro.id] = libro
        return libro


@pytest.fixture
def servicio() -> LibroService:
    # Una fixture prepara algo que varias pruebas necesitan; pytest la inyecta por nombre
    return LibroService(RepositorioEnMemoria([Libro(id=1, titulo="Rayuela", autor="Cortázar")]))


def test_crear_libro_nuevo(servicio: LibroService):
    libro = servicio.crear("Ficciones", "Borges")
    assert libro.id == 2
    assert libro.titulo == "Ficciones"


def test_crear_libro_duplicado_lanza_error(servicio: LibroService):
    with pytest.raises(LibroDuplicado):
        servicio.crear("Rayuela", "Otro")


def test_obtener_inexistente_lanza_error(servicio: LibroService):
    with pytest.raises(LibroNoEncontrado):
        servicio.obtener(999)
```

Estas pruebas tardan milisegundos y prueban **reglas de negocio**. Si la fase 4 se hizo bien,
no necesitan ni FastAPI ni base de datos.

---

## Día 32 · Pruebas de integración con `TestClient`

### 32.1 Base de datos de prueba aislada

```python
# tests/conftest.py  ← pytest carga este archivo automáticamente; sus fixtures son globales
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import get_session
from app.main import app


@pytest.fixture
def session() -> Iterator[Session]:
    # SQLite en memoria: una BD nueva y vacía por prueba. StaticPool mantiene una única
    # conexión para que todas las operaciones vean la misma BD en memoria.
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session   # reemplaza la sesión real
    with TestClient(app) as client:     # "with" ejecuta también el lifespan
        yield client
    app.dependency_overrides.clear()    # limpia para no contaminar otras pruebas
```

### 32.2 Probar las rutas

```python
# tests/integration/test_rutas_libros.py
from fastapi.testclient import TestClient


def test_crear_y_obtener_libro(client: TestClient):
    respuesta = client.post("/libros", json={"titulo": "Rayuela", "autor": "Cortázar"})
    assert respuesta.status_code == 201
    libro = respuesta.json()

    respuesta = client.get(f"/libros/{libro['id']}")
    assert respuesta.status_code == 200
    assert respuesta.json()["titulo"] == "Rayuela"


def test_crear_duplicado_responde_409(client: TestClient):
    client.post("/libros", json={"titulo": "Rayuela", "autor": "Cortázar"})
    respuesta = client.post("/libros", json={"titulo": "Rayuela", "autor": "Otro"})
    assert respuesta.status_code == 409


def test_titulo_vacio_responde_422(client: TestClient):
    respuesta = client.post("/libros", json={"titulo": "", "autor": "X"})
    assert respuesta.status_code == 422
```

`TestClient` simula peticiones HTTP contra la app sin levantar un servidor.

### 32.3 Rutas protegidas

```python
# tests/conftest.py (añadir)
@pytest.fixture
def token(client: TestClient) -> str:
    client.post("/usuarios", json={"email": "ana@ejemplo.com", "nombre": "Ana",
                                   "password": "clave-segura-123"})
    r = client.post("/token", data={"username": "ana@ejemplo.com",     # data= → formulario
                                    "password": "clave-segura-123"})
    return r.json()["access_token"]


@pytest.fixture
def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


# en una prueba:
def test_sin_token_responde_401(client):
    assert client.get("/tareas").status_code == 401


def test_con_token_responde_200(client, auth):
    assert client.get("/tareas", headers=auth).status_code == 200
```

También puedes saltarte el login reemplazando la dependencia:
`app.dependency_overrides[get_current_user] = lambda: Usuario(id=1, ...)`.

---

## Día 33 · Pruebas asíncronas y depuración

### Pruebas async

Cuando la prueba misma necesita `await` (por ejemplo, para llamar a otra función async):

```python
# tests/test_async.py
import pytest
from httpx import ASGITransport, AsyncClient

from sqlmodel import Session

from app.db import get_session
from app.main import app


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_listar_async(session: Session):        # reutiliza la fixture de conftest.py
    app.dependency_overrides[get_session] = lambda: session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        respuesta = await ac.get("/libros")
    app.dependency_overrides.clear()
    assert respuesta.status_code == 200
```

### Depurar

- En VS Code: pon un punto de interrupción y usa **Run and Debug → Python Debugger: FastAPI**.
- O añade al final de `main.py`:

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

y depura `main.py` como un script normal.
- En pytest: `uv run pytest --pdb` abre el depurador en el primer fallo.

---

## Día 34 · Cobertura, calidad automática y CI

### Cobertura

```bash
uv run pytest --cov=app --cov-report=term-missing   # muestra qué líneas no se ejecutaron
```

Configúralo en `pyproject.toml` (el mismo archivo donde uv anota tus dependencias):

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=app --cov-report=term-missing --cov-fail-under=80"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "N"]   # errores, imports, bugs comunes, modernización, nombres

[tool.mypy]
strict = false
ignore_missing_imports = true
```

La cobertura dice qué código **no** se probó; no garantiza que lo probado esté bien. Úsala como
mapa, no como meta ciega.

### pre-commit: revisiones antes de cada commit

`.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0          # usa la versión más reciente que indique su repositorio
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

```bash
uv run pre-commit install          # desde ahora se ejecuta en cada git commit
uv run pre-commit run --all-files  # ejecutarlo a mano
```

### CI con GitHub Actions

`.github/workflows/ci.yml`:

```yaml
name: CI
on: [push, pull_request]

jobs:
  pruebas:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6     # instala uv (revisa en su repositorio la versión más reciente)
      - run: uv sync --locked           # instala exactamente lo de uv.lock (falla si está desactualizado)
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run mypy app
      - run: uv run pytest
```

Cada push instala las dependencias desde `uv.lock` y ejecuta lint, tipos y pruebas en un servidor
limpio. Si algo falla, lo sabes antes de
desplegar.

---

## Buenas prácticas de la fase

- Pirámide: muchas pruebas unitarias (servicios), menos de integración (rutas).
- Una prueba = un comportamiento, con un nombre que lo describa.
- Arrange–Act–Assert.
- Cada prueba con su BD limpia; nunca pruebas contra la BD real.
- `dependency_overrides` para reemplazar piezas; límpialo después.
- Lint, tipos y pruebas automáticos en cada commit y en CI.

Siguiente paso: resuelve `ejercicios.md`.
