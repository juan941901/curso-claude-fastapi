# Fase 2 · Modelado de datos con Pydantic y respuestas

**Días 8–11 · Semanas 2–3**

Al terminar sabrás diseñar los datos de una API: campos con reglas, modelos anidados, tipos
especiales y, sobre todo, **un modelo por propósito** (entrada, actualización, salida). Esta es
tu primera aplicación de SOLID: el **principio de responsabilidad única (SRP)**.

Lecturas oficiales:
[Múltiples parámetros](https://fastapi.tiangolo.com/es/tutorial/body-multiple-params/) ·
[Campos](https://fastapi.tiangolo.com/es/tutorial/body-fields/) ·
[Modelos anidados](https://fastapi.tiangolo.com/es/tutorial/body-nested-models/) ·
[Datos de ejemplo](https://fastapi.tiangolo.com/es/tutorial/schema-extra-example/) ·
[Tipos extra](https://fastapi.tiangolo.com/es/tutorial/extra-data-types/) ·
[Modelo de respuesta](https://fastapi.tiangolo.com/es/tutorial/response-model/) ·
[Modelos extra](https://fastapi.tiangolo.com/es/tutorial/extra-models/) ·
[Código de estado](https://fastapi.tiangolo.com/es/tutorial/response-status-code/)

Dominio de la lección: una tienda de **cursos en línea**.

---

## Día 8 · `Field` y múltiples parámetros de body

### 8.1 Reglas por campo con `Field`

```python
# practica/fase-02/modelos.py
from decimal import Decimal

from pydantic import BaseModel, Field


class Curso(BaseModel):
    titulo: str = Field(min_length=5, max_length=120, description="Nombre visible del curso")
    precio: Decimal = Field(ge=0, max_digits=8, decimal_places=2)  # Decimal: dinero exacto
    horas: int = Field(gt=0, le=500)
    nivel: str = Field("basico", pattern="^(basico|intermedio|avanzado)$")
```

- `Field` es a los modelos lo que `Query`/`Path` son a los parámetros: reglas + documentación.
- Para dinero usa `Decimal`, nunca `float` (`0.1 + 0.2 != 0.3` en float).
- Un campo sin valor por defecto es obligatorio.

### 8.2 Varios objetos en el mismo body

```python
from typing import Annotated

from fastapi import Body, FastAPI

app = FastAPI(title="Academia")


class Instructor(BaseModel):
    nombre: str
    email: str


@app.post("/publicar")
def publicar(
    curso: Curso,
    instructor: Instructor,
    destacado: Annotated[bool, Body()] = False,   # un valor simple en el body
) -> dict:
    return {"curso": curso, "instructor": instructor, "destacado": destacado}
```

Con dos modelos, FastAPI espera un body con una clave por parámetro:

```json
{
  "curso": {"titulo": "FastAPI desde cero", "precio": "49.90", "horas": 20},
  "instructor": {"nombre": "Ana", "email": "ana@ejemplo.com"},
  "destacado": true
}
```

`Body()` fuerza que un tipo simple (que por defecto iría a la query) se lea del body.

---

## Día 9 · Modelos anidados, tipos extra y ejemplos

### 9.1 Modelos dentro de modelos

```python
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import EmailStr, HttpUrl


class Leccion(BaseModel):
    titulo: str
    minutos: int = Field(gt=0)
    video: HttpUrl | None = None          # valida que sea una URL real


class Modulo(BaseModel):
    nombre: str
    lecciones: list[Leccion] = Field(min_length=1)   # al menos una lección


class CursoCompleto(BaseModel):
    id: UUID = Field(default_factory=uuid4)          # genera un UUID nuevo
    titulo: str
    autor_email: EmailStr                            # valida formato de email
    modulos: list[Modulo]
    etiquetas: set[str] = set()                      # set elimina duplicados
    creado_en: datetime = Field(default_factory=datetime.now)
```

- Pydantic valida **en profundidad**: si la tercera lección del segundo módulo tiene
  `minutos: -5`, el error 422 indica exactamente esa ruta (`loc`).
- `EmailStr` y `HttpUrl` validan formato. (`EmailStr` necesita `email-validator`, que ya viene
  con `fastapi[standard]`).
- `UUID`, `datetime`, `date`, `Decimal` se convierten desde/hacia texto JSON automáticamente.

### 9.2 Ejemplos en la documentación

```python
from pydantic import ConfigDict


class CursoCrear(BaseModel):
    titulo: str
    precio: Decimal

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"titulo": "FastAPI desde cero", "precio": "49.90"}]
        }
    )
```

El ejemplo aparece precargado en `/docs` al pulsar **Try it out**. Es documentación viva para
quien consuma tu API.

---

## Día 10 · Modelo de respuesta: controlar lo que sale

### 10.1 El problema

Si devuelves el mismo objeto que guardas, puedes filtrar datos que nunca debieron salir:

```python
class UsuarioMalo(BaseModel):
    email: EmailStr
    password: str     # 🚨 si devuelves este modelo, la contraseña viaja en la respuesta
```

### 10.2 La solución: un modelo por propósito

```python
class UsuarioBase(BaseModel):            # lo común a todos
    email: EmailStr
    nombre: str


class UsuarioCrear(UsuarioBase):         # lo que ENTRA al registrarse
    password: str = Field(min_length=8)


class UsuarioEnBD(UsuarioBase):          # lo que se GUARDA
    id: int
    password_hash: str


class UsuarioPublico(UsuarioBase):       # lo que SALE
    id: int


USUARIOS: dict[int, UsuarioEnBD] = {}


def hash_falso(password: str) -> str:
    return "hash$" + password[::-1]      # solo para el ejemplo; el real llega en la fase 5


@app.post("/usuarios", status_code=201)
def registrar(datos: UsuarioCrear) -> UsuarioPublico:
    usuario = UsuarioEnBD(
        id=len(USUARIOS) + 1,
        password_hash=hash_falso(datos.password),
        **datos.model_dump(exclude={"password"}),   # copia email y nombre
    )
    USUARIOS[usuario.id] = usuario
    return usuario       # aunque devuelves UsuarioEnBD, sale filtrado como UsuarioPublico
```

Qué está pasando:

- El **tipo de retorno** (`-> UsuarioPublico`) es el **modelo de respuesta**. FastAPI convierte
  lo que devuelves a ese modelo y **descarta** los campos que no están en él
  (`password_hash`). También lo usa para documentar la respuesta.
- La herencia evita repetir campos (**DRY**): `email` y `nombre` se escriben una vez.
- Cada clase tiene **una sola razón para cambiar** (**SRP**): si cambian las reglas de la
  contraseña, solo cambias `UsuarioCrear`; si añades un dato interno, solo `UsuarioEnBD`.

### 10.3 `response_model` cuando el tipo de retorno no sirve

```python
@app.get("/usuarios/{usuario_id}", response_model=UsuarioPublico)
def obtener_usuario(usuario_id: int) -> dict:
    # Devuelves un dict (por ejemplo, de otra librería) pero quieres el filtrado y la
    # documentación de UsuarioPublico: usa response_model en el decorador.
    return USUARIOS[usuario_id].model_dump()
```

Si existen ambos, **`response_model` tiene prioridad** sobre el tipo de retorno.

Opciones útiles:

```python
@app.get("/usuarios", response_model=list[UsuarioPublico], response_model_exclude_none=True)
def listar_usuarios() -> list[UsuarioEnBD]:
    return list(USUARIOS.values())
```

---

## Día 11 · Códigos de estado y repaso de métodos de Pydantic

### 11.1 Códigos de estado

```python
from fastapi import status


@app.post("/cursos", status_code=status.HTTP_201_CREATED)
def crear_curso(curso: CursoCrear) -> CursoCrear:
    return curso


@app.delete("/cursos/{curso_id}", status_code=status.HTTP_204_NO_CONTENT)
def borrar_curso(curso_id: int) -> None:
    return None
```

| Código | Significado | Cuándo |
| --- | --- | --- |
| 200 | OK | lectura o actualización correcta |
| 201 | Created | se creó un recurso |
| 204 | No Content | éxito sin body (borrado) |
| 400 | Bad Request | la petición es válida en forma pero no tiene sentido |
| 404 | Not Found | el recurso no existe |
| 409 | Conflict | choca con el estado actual (duplicado) |
| 422 | Unprocessable Content | falló la validación (lo genera FastAPI) |

`status.HTTP_201_CREATED` es más legible que el número suelto.

### 11.2 Métodos de Pydantic que usarás siempre

```python
curso = CursoCrear(titulo="FastAPI", precio=Decimal("10"))

curso.model_dump()                       # -> dict
curso.model_dump(exclude={"precio"})     # dict sin ciertos campos
curso.model_dump(exclude_unset=True)     # solo los campos que se enviaron (clave en PATCH)
curso.model_dump_json()                  # -> str JSON
CursoCrear.model_validate({"titulo": "X", "precio": "5"})   # dict -> modelo (valida)
curso.model_copy(update={"precio": Decimal("20")})          # copia con cambios
```

### 11.3 Buenas prácticas de esta fase

- **Nunca** uses el mismo modelo para entrar y salir.
- Organiza: `XBase` (común) → `XCrear` (entrada) → `XActualizar` (entrada parcial, todos los
  campos opcionales) → `XRespuesta` (salida).
- Declara siempre el modelo de respuesta y el código de estado.
- Guarda los modelos en un módulo propio (`schemas.py`), separados de las rutas.

Siguiente paso: resuelve `ejercicios.md`.
