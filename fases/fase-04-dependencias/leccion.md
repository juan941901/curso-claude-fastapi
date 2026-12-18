# Fase 4 · Inyección de dependencias (la base de SOLID en FastAPI)

**Días 16–20 · Semana 4**

Es la fase más importante para el diseño. Al terminar sabrás usar `Depends` para compartir
lógica entre rutas y, sobre todo, para aplicar la **inversión de dependencias (DIP)**: las rutas
dependen de **contratos**, no de implementaciones concretas. Eso es lo que permitirá, en la fase
6, cambiar de memoria a base de datos sin tocar las rutas, y en la fase 7, probar todo con
objetos falsos.

Lecturas oficiales:
[Dependencias](https://fastapi.tiangolo.com/es/tutorial/dependencies/) ·
[Clases como dependencias](https://fastapi.tiangolo.com/es/tutorial/dependencies/classes-as-dependencies/) ·
[Sub-dependencias](https://fastapi.tiangolo.com/es/tutorial/dependencies/sub-dependencies/) ·
[Dependencias en decoradores](https://fastapi.tiangolo.com/es/tutorial/dependencies/dependencies-in-path-operation-decorators/) ·
[Dependencias globales](https://fastapi.tiangolo.com/es/tutorial/dependencies/global-dependencies/) ·
[Dependencias con yield](https://fastapi.tiangolo.com/es/tutorial/dependencies/dependencies-with-yield/)

Dominio de la lección: los **libros** de la fase 1, ahora bien diseñados.

---

## Día 16 · Qué es una dependencia

Una dependencia es **una función (o clase) que FastAPI ejecuta antes de tu ruta** y cuyo
resultado te entrega como argumento. FastAPI se encarga de llamarla, pasarle sus propios
parámetros (query, headers…) y reutilizar el resultado.

```python
# practica/fase-04/basico.py
from typing import Annotated

from fastapi import Depends, FastAPI, Query

app = FastAPI()


def paginacion(
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict[str, int]:
    # Sus parámetros se leen de la petición igual que los de una ruta
    return {"limit": limit, "offset": offset}


@app.get("/libros")
def listar_libros(pag: Annotated[dict[str, int], Depends(paginacion)]) -> dict:
    return {"paginacion": pag}


@app.get("/autores")
def listar_autores(pag: Annotated[dict[str, int], Depends(paginacion)]) -> dict:
    return {"paginacion": pag}   # misma lógica, escrita una sola vez
```

Para no repetir `Annotated[..., Depends(...)]` en cada ruta, crea un **alias**:

```python
PaginacionDep = Annotated[dict[str, int], Depends(paginacion)]


@app.get("/editoriales")
def listar_editoriales(pag: PaginacionDep) -> dict:
    return {"paginacion": pag}
```

---

## Día 17 · Clases, sub-dependencias, decoradores y globales

### 17.1 Una clase como dependencia

Un `dict` no da autocompletado. Una clase sí:

```python
class Paginacion:
    def __init__(
        self,
        limit: Annotated[int, Query(ge=1, le=100)] = 10,
        offset: Annotated[int, Query(ge=0)] = 0,
    ) -> None:
        self.limit = limit
        self.offset = offset

    def aplicar(self, elementos: list) -> list:
        return elementos[self.offset : self.offset + self.limit]


PaginacionDep = Annotated[Paginacion, Depends()]   # Depends() sin argumento = usa la clase


@app.get("/v2/libros")
def listar_v2(pag: PaginacionDep) -> list[int]:
    return pag.aplicar(list(range(100)))
```

FastAPI llama a `Paginacion(limit=..., offset=...)` con los valores de la query.

### 17.2 Sub-dependencias

Una dependencia puede depender de otra. FastAPI resuelve el árbol completo y, si dos ramas usan
la misma, **la ejecuta una sola vez por petición** (caché).

```python
from fastapi import Header, HTTPException


def leer_token(authorization: Annotated[str | None, Header()] = None) -> str:
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Falta el token")
    return authorization.removeprefix("Bearer ")


def usuario_actual(token: Annotated[str, Depends(leer_token)]) -> str:
    # depende de leer_token
    return f"usuario-de-{token}"


@app.get("/mis-libros")
def mis_libros(usuario: Annotated[str, Depends(usuario_actual)]) -> dict[str, str]:
    return {"usuario": usuario}
```

### 17.3 Dependencias que no devuelven nada útil

Si solo quieres **verificar** algo (y lanzar error si falla), ponla en el decorador:

```python
def verificar_api_key(x_api_key: Annotated[str, Header()]) -> None:
    if x_api_key != "secreta":
        raise HTTPException(status_code=401, detail="API key inválida")


@app.delete("/libros/{libro_id}", dependencies=[Depends(verificar_api_key)], status_code=204)
def borrar_libro(libro_id: int) -> None:
    ...
```

Y si debe aplicar a **toda** la aplicación: `app = FastAPI(dependencies=[Depends(...)])`.

---

## Día 18 · Dependencias con `yield`: preparar y limpiar

El patrón de los context managers (fase 0) aplicado a FastAPI:

```python
class ConexionFalsa:
    def __init__(self) -> None:
        print("→ abrir conexión")

    def cerrar(self) -> None:
        print("← cerrar conexión")


def obtener_conexion():
    conexion = ConexionFalsa()
    try:
        yield conexion          # se entrega a la ruta
    finally:
        conexion.cerrar()       # se ejecuta al terminar la petición, incluso si hubo error


ConexionDep = Annotated[ConexionFalsa, Depends(obtener_conexion)]


@app.get("/con-conexion")
def usar_conexion(conexion: ConexionDep) -> dict[str, str]:
    return {"estado": "usé la conexión"}
```

En la fase 6 este mismo patrón abrirá y cerrará la **sesión de base de datos** por petición.

---

## Día 19 · SOLID con dependencias: repositorio + servicio

### 19.1 El problema

```python
# ❌ La ruta hace todo: HTTP, reglas de negocio y acceso a datos
LIBROS: dict[int, dict] = {}


@app.post("/malos/libros")
def crear_libro_malo(titulo: str) -> dict:
    if any(libro["titulo"] == titulo for libro in LIBROS.values()):   # regla de negocio
        raise HTTPException(409, "Duplicado")
    nuevo = {"id": len(LIBROS) + 1, "titulo": titulo}          # acceso a datos
    LIBROS[nuevo["id"]] = nuevo
    return nuevo
```

Problemas: si cambias el almacenamiento, tocas todas las rutas; no puedes probar la regla de
"no duplicados" sin levantar HTTP; la ruta tiene tres razones para cambiar (rompe SRP).

### 19.2 La solución en tres piezas

```text
Ruta (HTTP)  →  Servicio (reglas de negocio)  →  Repositorio (contrato)  ←  Implementación
                                                     Protocol              memoria / SQL
```

**1. El contrato (abstracción)** con `typing.Protocol`:

```python
# practica/fase-04/repositorio.py
from typing import Protocol

from pydantic import BaseModel


class Libro(BaseModel):
    id: int
    titulo: str
    autor: str


class LibroRepositorio(Protocol):
    """Lo que el negocio necesita de un almacenamiento. No dice CÓMO se guarda."""

    def listar(self) -> list[Libro]: ...
    def obtener(self, libro_id: int) -> Libro | None: ...
    def buscar_por_titulo(self, titulo: str) -> Libro | None: ...
    def agregar(self, titulo: str, autor: str) -> Libro: ...
```

Un `Protocol` define **qué métodos** debe tener algo, sin herencia: cualquier clase que los
tenga lo cumple (tipado estructural, o "duck typing" verificado por el editor).

**2. Una implementación concreta:**

```python
class RepositorioLibrosMemoria:
    def __init__(self) -> None:
        self._libros: dict[int, Libro] = {}
        self._siguiente_id = 1

    def listar(self) -> list[Libro]:
        return list(self._libros.values())

    def obtener(self, libro_id: int) -> Libro | None:
        return self._libros.get(libro_id)

    def buscar_por_titulo(self, titulo: str) -> Libro | None:
        return next((libro for libro in self._libros.values() if libro.titulo == titulo), None)

    def agregar(self, titulo: str, autor: str) -> Libro:
        libro = Libro(id=self._siguiente_id, titulo=titulo, autor=autor)
        self._libros[libro.id] = libro
        self._siguiente_id += 1
        return libro
```

**3. El servicio con las reglas de negocio**, que recibe el repositorio por constructor:

```python
# practica/fase-04/servicio.py
class LibroDuplicado(Exception):
    def __init__(self, titulo: str) -> None:
        super().__init__(f"Ya existe '{titulo}'")


class LibroNoEncontrado(Exception):
    def __init__(self, libro_id: int) -> None:
        super().__init__(f"No existe el libro {libro_id}")


class LibroService:
    def __init__(self, repo: LibroRepositorio) -> None:   # depende del CONTRATO
        self.repo = repo

    def crear(self, titulo: str, autor: str) -> Libro:
        if self.repo.buscar_por_titulo(titulo) is not None:
            raise LibroDuplicado(titulo)
        return self.repo.agregar(titulo.strip(), autor.strip())

    def obtener(self, libro_id: int) -> Libro:
        libro = self.repo.obtener(libro_id)
        if libro is None:
            raise LibroNoEncontrado(libro_id)
        return libro

    def listar(self) -> list[Libro]:
        return self.repo.listar()
```

El servicio **no sabe** si los libros están en un dict, en PostgreSQL o en un archivo. Tampoco
sabe nada de HTTP.

### 19.3 Conectar todo con `Depends`

```python
# practica/fase-04/dependencias.py
from functools import lru_cache


@lru_cache   # una única instancia para toda la app (si no, cada petición tendría un dict vacío)
def get_repo() -> LibroRepositorio:
    return RepositorioLibrosMemoria()


def get_service(repo: Annotated[LibroRepositorio, Depends(get_repo)]) -> LibroService:
    return LibroService(repo)


ServicioDep = Annotated[LibroService, Depends(get_service)]
```

```python
# practica/fase-04/main.py
from pydantic import BaseModel


class LibroCrear(BaseModel):
    titulo: str
    autor: str


@app.post("/libros", status_code=201)
def crear(datos: LibroCrear, servicio: ServicioDep) -> Libro:
    return servicio.crear(datos.titulo, datos.autor)   # la ruta solo traduce HTTP ↔ servicio


@app.get("/libros/{libro_id}")
def obtener(libro_id: int, servicio: ServicioDep) -> Libro:
    return servicio.obtener(libro_id)
```

(Los `LibroDuplicado` y `LibroNoEncontrado` se traducen a 409/404 con un `exception_handler`,
como en la fase 3).

---

## Día 20 · Por qué esto es SOLID y cómo se aprovecha

| Principio | Dónde se ve |
| --- | --- |
| **S** – Responsabilidad única | Ruta = HTTP · Servicio = reglas · Repositorio = datos |
| **O** – Abierto/cerrado | Un `RepositorioLibrosSQL` nuevo se añade sin modificar el servicio |
| **L** – Sustitución de Liskov | Cualquier implementación del `Protocol` funciona igual en el servicio |
| **I** – Segregación de interfaces | El contrato tiene solo los métodos que el negocio usa |
| **D** – Inversión de dependencias | El servicio depende de `LibroRepositorio` (abstracción), y `Depends` decide la implementación |

### El gran beneficio: reemplazar piezas

```python
class RepositorioFalso:
    """Para pruebas: siempre dice que el título ya existe."""
    def listar(self) -> list[Libro]: return []
    def obtener(self, libro_id: int) -> Libro | None: return None
    def buscar_por_titulo(self, titulo: str) -> Libro | None:
        return Libro(id=1, titulo=titulo, autor="x")
    def agregar(self, titulo: str, autor: str) -> Libro: raise AssertionError("no debería llamarse")


# Probar la regla de negocio SIN HTTP:
servicio = LibroService(RepositorioFalso())
try:
    servicio.crear("Duplicado", "Ana")
except LibroDuplicado:
    print("✔ la regla de duplicados funciona")

# Reemplazar en toda la app (lo usarás en la fase 7):
app.dependency_overrides[get_repo] = RepositorioFalso
```

### Buenas prácticas de la fase

- Las rutas **no crean** sus colaboradores: todo llega por `Depends`.
- Define alias `XDep = Annotated[X, Depends(...)]` en un módulo `dependencies.py`.
- Contratos pequeños con `Protocol`, uno por necesidad.
- Las reglas de negocio viven en servicios, nunca en las rutas.
- Cuidado con el estado: un repositorio en memoria debe ser una instancia compartida.

Siguiente paso: resuelve `ejercicios.md`.
