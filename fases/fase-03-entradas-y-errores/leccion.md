# Fase 3 · Otras entradas, errores y configuración de rutas

**Días 12–15 · Semana 3**

Al terminar sabrás leer headers, cookies, formularios y archivos, manejar errores de forma
**predecible** y hacer actualizaciones parciales con `PATCH`. La idea de diseño de la fase: **el
dominio no sabe nada de HTTP**; los errores de negocio se traducen a respuestas en un solo lugar.

Lecturas oficiales:
[Cookies](https://fastapi.tiangolo.com/es/tutorial/cookie-params/) ·
[Headers](https://fastapi.tiangolo.com/es/tutorial/header-params/) ·
[Modelos de cookies](https://fastapi.tiangolo.com/es/tutorial/cookie-param-models/) ·
[Modelos de headers](https://fastapi.tiangolo.com/es/tutorial/header-param-models/) ·
[Formularios](https://fastapi.tiangolo.com/es/tutorial/request-forms/) ·
[Modelos de formulario](https://fastapi.tiangolo.com/es/tutorial/request-form-models/) ·
[Archivos](https://fastapi.tiangolo.com/es/tutorial/request-files/) ·
[Formularios y archivos](https://fastapi.tiangolo.com/es/tutorial/request-forms-and-files/) ·
[Manejo de errores](https://fastapi.tiangolo.com/es/tutorial/handling-errors/) ·
[Configuración de path operation](https://fastapi.tiangolo.com/es/tutorial/path-operation-configuration/) ·
[Codificador JSON](https://fastapi.tiangolo.com/es/tutorial/encoder/) ·
[Actualizaciones](https://fastapi.tiangolo.com/es/tutorial/body-updates/)

Dominio de la lección: un **blog** con artículos.

---

## Día 12 · Headers y cookies

```python
# practica/fase-03/main.py
from typing import Annotated

from fastapi import Cookie, FastAPI, Header, Response
from pydantic import BaseModel

app = FastAPI(title="Blog")


@app.get("/cliente")
def info_cliente(
    user_agent: Annotated[str | None, Header()] = None,     # lee el header "User-Agent"
    x_request_id: Annotated[str | None, Header()] = None,   # lee "X-Request-ID"
    tema: Annotated[str, Cookie()] = "claro",               # lee la cookie "tema"
) -> dict[str, str | None]:
    return {"navegador": user_agent, "request_id": x_request_id, "tema": tema}
```

- Los headers usan guiones (`X-Request-ID`), que no son válidos en nombres de Python. FastAPI
  convierte `x_request_id` → `x-request-id` automáticamente (y los headers no distinguen
  mayúsculas).
- `Cookie()` lee cookies que envía el navegador.

### Escribir headers y cookies en la respuesta

```python
@app.get("/preferencias")
def guardar_preferencia(response: Response, tema: str = "oscuro") -> dict[str, str]:
    # Si declaras un parámetro de tipo Response, puedes modificar la respuesta final
    response.set_cookie(key="tema", value=tema, httponly=True, max_age=3600)
    response.headers["X-Tema-Aplicado"] = tema
    return {"tema": tema}
```

### Agrupar headers en un modelo

```python
class HeadersComunes(BaseModel):
    x_request_id: str | None = None
    accept_language: str = "es"


@app.get("/saludo")
def saludo(headers: Annotated[HeadersComunes, Header()]) -> dict[str, str]:
    mensajes = {"es": "Hola", "en": "Hello"}
    idioma = headers.accept_language[:2]
    return {"mensaje": mensajes.get(idioma, "Hola")}
```

---

## Día 13 · Formularios y archivos

Los formularios HTML y las subidas de archivos **no** viajan como JSON, sino como
`application/x-www-form-urlencoded` o `multipart/form-data`. Por eso se declaran con `Form` y
`File` (requiere `python-multipart`, incluido en `fastapi[standard]`).

```python
from fastapi import File, Form, HTTPException, UploadFile, status

TIPOS_PERMITIDOS = {"image/png", "image/jpeg"}
TAMANIO_MAXIMO = 2 * 1024 * 1024   # 2 MB


@app.post("/articulos/{articulo_id}/portada", status_code=status.HTTP_201_CREATED)
async def subir_portada(
    articulo_id: int,
    archivo: UploadFile,                                  # un archivo
    descripcion: Annotated[str, Form(max_length=200)] = "",  # campo de formulario junto al archivo
) -> dict[str, str | int]:
    if archivo.content_type not in TIPOS_PERMITIDOS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Tipo no permitido: {archivo.content_type}",
        )
    contenido = await archivo.read()        # UploadFile es async: se lee con await
    if len(contenido) > TAMANIO_MAXIMO:
        raise HTTPException(
            status_code=413, detail="El archivo supera 2 MB"   # 413 Content Too Large
        )
    return {
        "articulo_id": articulo_id,
        "nombre": archivo.filename or "sin-nombre",
        "bytes": len(contenido),
        "descripcion": descripcion,
    }
```

- `UploadFile` guarda el archivo en memoria hasta cierto tamaño y luego en disco; no carga
  todo de golpe. Ofrece `filename`, `content_type`, `read()`, `seek()`, `close()`.
- No se puede mezclar body JSON con `Form`/`File` en el mismo endpoint: es una limitación de
  HTTP, no de FastAPI.
- **Nunca confíes en `filename`** para guardar en disco (puede traer `../../`). Genera tu propio
  nombre.

### Modelos de formulario

```python
class Login(BaseModel):
    usuario: str
    password: str


@app.post("/login")
def login(datos: Annotated[Login, Form()]) -> dict[str, str]:
    return {"usuario": datos.usuario}
```

---

## Día 14 · Errores predecibles

### 14.1 `HTTPException`

```python
raise HTTPException(
    status_code=404,
    detail="Artículo no encontrado",
    headers={"X-Error": "articulo-inexistente"},   # opcional
)
```

Es cómodo, pero si lo lanzas desde tu lógica de negocio, esa lógica queda **atada a HTTP**: no la
puedes reutilizar en un script, una tarea programada o una CLI.

### 14.2 Excepciones de dominio + un traductor central

```python
# practica/fase-03/dominio.py  ← NO importa nada de fastapi
class ErrorDominio(Exception):
    """Base de todos los errores de negocio."""
    codigo = "error_dominio"

    def __init__(self, mensaje: str) -> None:
        self.mensaje = mensaje
        super().__init__(mensaje)


class ArticuloNoEncontrado(ErrorDominio):
    codigo = "articulo_no_encontrado"

    def __init__(self, articulo_id: int) -> None:
        super().__init__(f"No existe el artículo {articulo_id}")


class TituloDuplicado(ErrorDominio):
    codigo = "titulo_duplicado"

    def __init__(self, titulo: str) -> None:
        super().__init__(f"Ya existe un artículo titulado '{titulo}'")
```

```python
# practica/fase-03/main.py  ← la traducción a HTTP vive solo aquí
from fastapi import Request
from fastapi.responses import JSONResponse

from dominio import ArticuloNoEncontrado, ErrorDominio, TituloDuplicado

ESTADO_POR_ERROR: dict[type[ErrorDominio], int] = {
    ArticuloNoEncontrado: 404,
    TituloDuplicado: 409,
}


@app.exception_handler(ErrorDominio)
async def manejar_error_dominio(request: Request, exc: ErrorDominio) -> JSONResponse:
    estado = ESTADO_POR_ERROR.get(type(exc), 400)
    return JSONResponse(
        status_code=estado,
        content={"error": {"codigo": exc.codigo, "mensaje": exc.mensaje}},
    )
```

Ahora cualquier ruta puede llamar a código que lance `ArticuloNoEncontrado`, y la respuesta será
siempre `404` con el mismo formato:

```json
{"error": {"codigo": "articulo_no_encontrado", "mensaje": "No existe el artículo 7"}}
```

Por qué es mejor:

- **Un solo lugar** decide los códigos HTTP (fácil de cambiar y revisar).
- El dominio se puede probar y reutilizar sin FastAPI.
- Añadir un error nuevo = una clase + una línea en el diccionario (abierto a extensión).

### 14.3 Personalizar los errores de validación

```python
from fastapi.exceptions import RequestValidationError


@app.exception_handler(RequestValidationError)
async def manejar_validacion(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"error": {"codigo": "validacion", "mensaje": "Datos inválidos",
                           "detalles": exc.errors()}},
    )
```

Así **todos** los errores de tu API comparten la forma `{"error": {...}}`.

---

## Día 15 · Configurar rutas, codificar a JSON y actualizar parcialmente

### 15.1 Documentar bien cada ruta

```python
@app.get(
    "/articulos/{articulo_id}",
    tags=["articulos"],                       # agrupa en /docs
    summary="Obtener un artículo",
    response_description="El artículo solicitado",
    responses={404: {"description": "El artículo no existe"}},
)
def obtener_articulo(articulo_id: int) -> dict:
    """
    Devuelve un artículo por su id.

    - **articulo_id**: identificador numérico
    """
    ...
```

El docstring en Markdown aparece como descripción en `/docs`. `deprecated=True` marca una ruta
como obsoleta sin borrarla.

### 15.2 `jsonable_encoder`

```python
from datetime import datetime

from fastapi.encoders import jsonable_encoder

datos = {"publicado": datetime(2026, 1, 15, 10, 30)}
print(jsonable_encoder(datos))   # {'publicado': '2026-01-15T10:30:00'}
```

Convierte modelos, fechas, `UUID`, `Decimal`… a tipos que JSON entiende. Útil para guardar en un
almacenamiento que solo acepta JSON.

### 15.3 `PUT` vs `PATCH`

```python
class Articulo(BaseModel):
    titulo: str
    contenido: str
    publicado: bool = False


class ArticuloActualizar(BaseModel):          # TODOS opcionales
    titulo: str | None = None
    contenido: str | None = None
    publicado: bool | None = None


ARTICULOS: dict[int, Articulo] = {1: Articulo(titulo="Hola", contenido="Primer post")}


@app.patch("/articulos/{articulo_id}", tags=["articulos"])
def actualizar_parcial(articulo_id: int, cambios: ArticuloActualizar) -> Articulo:
    actual = ARTICULOS.get(articulo_id)
    if actual is None:
        raise ArticuloNoEncontrado(articulo_id)
    datos = cambios.model_dump(exclude_unset=True)   # SOLO lo que el cliente envió
    actualizado = actual.model_copy(update=datos)
    ARTICULOS[articulo_id] = actualizado
    return actualizado
```

- `PUT` reemplaza el recurso completo: el cliente envía todos los campos.
- `PATCH` modifica solo lo enviado. La clave es `exclude_unset=True`: distingue entre "no lo
  envió" y "lo envió como `None`". Sin eso, un `PATCH {"publicado": true}` borraría el título.

---

## Buenas prácticas de la fase

- El dominio lanza excepciones con nombre de negocio; un handler las traduce a HTTP.
- Un único formato de error en toda la API.
- Valida tipo y tamaño de los archivos; nunca uses el nombre original para guardar.
- `PATCH` con un modelo de campos opcionales y `exclude_unset=True`.
- Documenta cada ruta con `tags`, `summary` y los errores posibles.

Siguiente paso: resuelve `ejercicios.md`.
