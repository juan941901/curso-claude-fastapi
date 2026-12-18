# Fase 1 · Primeros pasos con la API

**Días 5–7 · Semanas 1–2**

Al terminar sabrás recibir datos por la **ruta**, por la **query** y por el **body**, y dejar
que FastAPI los valide solo. En la lección construimos una API de **libros**; en los ejercicios
aplicarás lo mismo a otros dominios y a TaskFlow.

Lecturas oficiales:
[Primeros pasos](https://fastapi.tiangolo.com/es/tutorial/first-steps/) ·
[Parámetros de path](https://fastapi.tiangolo.com/es/tutorial/path-params/) ·
[Parámetros de query](https://fastapi.tiangolo.com/es/tutorial/query-params/) ·
[Request body](https://fastapi.tiangolo.com/es/tutorial/body/) ·
[Validaciones de string](https://fastapi.tiangolo.com/es/tutorial/query-params-str-validations/) ·
[Validaciones numéricas](https://fastapi.tiangolo.com/es/tutorial/path-params-numeric-validations/) ·
[Modelos de parámetros query](https://fastapi.tiangolo.com/es/tutorial/query-param-models/)

---

## Día 5 · Anatomía de una petición y parámetros de path

### 5.1 Las piezas de HTTP que vas a usar

```text
GET /libros/3?formato=resumen HTTP/1.1     ← método, ruta (path), query
Content-Type: application/json             ← headers
                                           
{"titulo": "..."}                          ← body (solo en POST, PUT, PATCH)
```

| Método | Uso | Ejemplo |
| --- | --- | --- |
| `GET` | leer | `GET /libros`, `GET /libros/3` |
| `POST` | crear | `POST /libros` |
| `PUT` | reemplazar completo | `PUT /libros/3` |
| `PATCH` | modificar parcialmente | `PATCH /libros/3` |
| `DELETE` | borrar | `DELETE /libros/3` |

Convención REST: las rutas usan **sustantivos en plural** (`/libros`), y el método dice la acción.
Nada de `/crearLibro`.

### 5.2 Parámetros de path

```python
# practica/fase-01/main.py
from enum import Enum

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Biblioteca")

LIBROS: dict[int, dict] = {
    1: {"id": 1, "titulo": "Cien años de soledad", "genero": "novela", "anio": 1967},
    2: {"id": 2, "titulo": "Breve historia del tiempo", "genero": "ciencia", "anio": 1988},
}


@app.get("/libros/{libro_id}")
def obtener_libro(libro_id: int) -> dict:
    # {libro_id} en la ruta se pasa como argumento con el mismo nombre.
    # Como está tipado int, FastAPI convierte "3" -> 3, y si llega "abc"
    # responde 422 automáticamente sin ejecutar tu función.
    if libro_id not in LIBROS:
        # HTTPException corta la ejecución y responde con ese código (más en la fase 3)
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return LIBROS[libro_id]
```

Prueba `GET /libros/1`, `GET /libros/99` y `GET /libros/abc` desde `/docs`. Lee la respuesta
422 de la última: dice **dónde** (`loc`), **qué** (`msg`) y **qué llegó** (`input`). Aprender a
leer ese error te ahorrará horas.

### 5.3 Valores predefinidos con `Enum`

```python
class Genero(str, Enum):        # hereda de str para que se serialice como texto
    novela = "novela"
    ciencia = "ciencia"
    historia = "historia"


@app.get("/generos/{genero}")
def libros_por_genero(genero: Genero) -> list[dict]:
    # Solo se aceptan los valores del Enum; /docs muestra un desplegable.
    return [libro for libro in LIBROS.values() if libro["genero"] == genero.value]
```

### 5.4 El orden de las rutas importa

```python
@app.get("/libros/destacado")      # debe ir ANTES que /libros/{libro_id}
def libro_destacado() -> dict:
    return LIBROS[1]
```

FastAPI revisa las rutas en el orden en que se declaran. Si `/libros/{libro_id}` estuviera
primero, `"destacado"` se intentaría convertir a `int` y daría 422.

---

## Día 6 · Parámetros de query y request body

### 6.1 Query: todo lo que no está en la ruta

```python
@app.get("/libros")
def listar_libros(
    genero: Genero | None = None,   # opcional: si no llega, vale None
    desde_anio: int = 0,            # con valor por defecto
    limit: int = 10,
    offset: int = 0,
) -> list[dict]:
    resultado = list(LIBROS.values())
    if genero is not None:
        resultado = [libro for libro in resultado if libro["genero"] == genero.value]
    resultado = [libro for libro in resultado if libro["anio"] >= desde_anio]
    return resultado[offset : offset + limit]
```

Regla de FastAPI: un parámetro de la función que **no** aparece en la ruta y es de tipo simple
(`int`, `str`, `bool`, `Enum`…) se lee de la **query**: `GET /libros?genero=novela&limit=5`.

- Sin valor por defecto → obligatorio.
- Con valor por defecto → opcional.
- `bool` acepta `true`, `1`, `yes`, `on` (y sus contrarios).

### 6.2 Request body con Pydantic

Para recibir un objeto JSON se declara un **modelo de Pydantic**: una clase con atributos tipados,
parecida a una dataclass pero que **valida y convierte** los datos.

```python
from pydantic import BaseModel


class LibroCrear(BaseModel):
    titulo: str
    genero: Genero
    anio: int
    resumen: str | None = None      # opcional


@app.post("/libros", status_code=201)   # 201 Created: código correcto al crear
def crear_libro(libro: LibroCrear) -> dict:
    # Un parámetro cuyo tipo es un BaseModel se lee del BODY.
    nuevo_id = max(LIBROS, default=0) + 1
    datos = libro.model_dump()          # modelo -> dict
    LIBROS[nuevo_id] = {"id": nuevo_id, **datos}
    return LIBROS[nuevo_id]
```

Qué hace FastAPI con ese parámetro:

1. Lee el body como JSON.
2. Valida tipos (`anio` debe ser entero, `genero` un valor del Enum…).
3. Si algo falla → 422 con el detalle, y tu función **no** se ejecuta.
4. Si todo va bien → te entrega un objeto `LibroCrear` con autocompletado en el editor.
5. Documenta el esquema en `/docs`.

### 6.3 Combinar path, query y body

```python
@app.put("/libros/{libro_id}")
def reemplazar_libro(libro_id: int, libro: LibroCrear, notificar: bool = False) -> dict:
    # libro_id -> path · libro -> body · notificar -> query
    if libro_id not in LIBROS:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    LIBROS[libro_id] = {"id": libro_id, **libro.model_dump()}
    return LIBROS[libro_id]
```

---

## Día 7 · Validaciones con `Annotated` y modelos de query

### 7.1 Validar strings y números

```python
from typing import Annotated

from fastapi import Path, Query


@app.get("/buscar")
def buscar(
    q: Annotated[str, Query(min_length=3, max_length=50, description="Texto a buscar")],
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> list[dict]:
    texto = q.lower()
    return [libro for libro in LIBROS.values() if texto in libro["titulo"].lower()][:limit]


@app.delete("/libros/{libro_id}", status_code=204)
def borrar_libro(libro_id: Annotated[int, Path(gt=0, description="Id del libro")]) -> None:
    if LIBROS.pop(libro_id, None) is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
```

- `Annotated[tipo, Query(...)]`: el tipo es `str` o `int`; `Query(...)` añade reglas y
  documentación. Es la forma recomendada hoy (la antigua `q: str = Query(...)` sigue existiendo
  pero evítala).
- Strings: `min_length`, `max_length`, `pattern` (expresión regular).
- Números: `gt` (>), `ge` (≥), `lt` (<), `le` (≤).
- `204 No Content` no lleva body: la función devuelve `None`.

### 7.2 Agrupar parámetros de query en un modelo

Cuando varios endpoints comparten los mismos filtros, agrúpalos:

```python
from pydantic import BaseModel, Field


class FiltrosLibros(BaseModel):
    genero: Genero | None = None
    desde_anio: int = Field(0, ge=0)
    limit: int = Field(10, ge=1, le=100)
    offset: int = Field(0, ge=0)


@app.get("/v2/libros")
def listar_libros_v2(filtros: Annotated[FiltrosLibros, Query()]) -> list[dict]:
    resultado = [libro for libro in LIBROS.values() if libro["anio"] >= filtros.desde_anio]
    if filtros.genero is not None:
        resultado = [libro for libro in resultado if libro["genero"] == filtros.genero.value]
    return resultado[filtros.offset : filtros.offset + filtros.limit]
```

`Annotated[FiltrosLibros, Query()]` le dice a FastAPI: "los campos de este modelo vienen de la
query", no del body. Ventaja: las reglas de los filtros viven en un solo lugar (DRY).

### 7.3 Buenas prácticas de esta fase

- Un recurso = una ruta en plural; el verbo HTTP indica la acción.
- Valida en la frontera: si un dato no cumple, que FastAPI responda 422 antes de tu lógica.
- Devuelve el código correcto: `201` al crear, `204` al borrar, `404` si no existe.
- Prueba cada endpoint en `/docs`, incluidos los casos inválidos.

Siguiente paso: resuelve `ejercicios.md`.
