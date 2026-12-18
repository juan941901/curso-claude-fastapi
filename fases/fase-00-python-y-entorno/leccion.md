# Fase 0 · Fundamentos de Python moderno y entorno

**Días 1–4 · Semana 1**

Al terminar sabrás preparar un proyecto profesional desde cero y entenderás las dos ideas de
Python en las que se apoya FastAPI: los **type hints** y **`async`/`await`**.

Lecturas oficiales:
[Entornos virtuales](https://fastapi.tiangolo.com/es/virtual-environments/) ·
[Variables de entorno](https://fastapi.tiangolo.com/es/environment-variables/) ·
[Tipos en Python](https://fastapi.tiangolo.com/es/python-types/) ·
[Concurrencia y async/await](https://fastapi.tiangolo.com/es/async/) ·
[FastAPI CLI](https://fastapi.tiangolo.com/es/fastapi-cli/) ·
[Soporte del editor](https://fastapi.tiangolo.com/es/editor-support/)

---

## Día 1 · Entorno de trabajo profesional

### 1.1 Instalar uv

La documentación oficial de FastAPI recomienda **[uv](https://docs.astral.sh/uv/)**: una sola
herramienta que instala Python, crea el entorno virtual, instala paquetes y fija sus versiones.
Es mucho más rápida que `pip`.

```bash
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Cierra y abre la terminal, y comprueba:
uv --version
```

El curso usa **Python 3.15**, la versión estable más reciente (3.15.3 en diciembre de 2026),
que FastAPI ya soporta oficialmente. No necesitas instalarla aparte: uv la descarga con
`uv python install 3.15` o automáticamente al crear el proyecto.

### 1.2 Crear el proyecto e instalar FastAPI

```bash
# Desde la carpeta curso-claude-fastapi
uv init --bare --python 3.15      # crea solo el archivo pyproject.toml (y fija Python 3.15)
uv add "fastapi[standard]"        # instala FastAPI y lo anota en pyproject.toml
uv add --dev ruff pytest          # herramientas de desarrollo (no van a producción)
```

Qué acaba de pasar:

- **`pyproject.toml`**: describe el proyecto y sus dependencias. Es el archivo estándar de
  Python moderno.
- `--python 3.15` deja escrito `requires-python = ">=3.15"` en `pyproject.toml`: uv usará
  Python 3.15 en este proyecto.
- Si algún paquete no se instala en 3.15 (pasa a veces con librerías compiladas que aún no
  publican versión para la última Python), cambia a la anterior: edita
  `requires-python` en `pyproject.toml` a `">=3.14"`, ejecuta `uv python pin 3.14` (crea el
  archivo `.python-version`) y después `uv sync`.
- **`.venv/`**: el **entorno virtual**, una carpeta con su propio Python y sus paquetes, para que
  cada proyecto tenga sus versiones sin chocar con otros. uv lo crea solo; no tienes que crearlo
  ni activarlo a mano.
- **`uv.lock`**: las versiones **exactas** de todo lo instalado. Se guarda en git; así otra
  persona (o tú en otro equipo) reproduce el mismo entorno con un solo comando: `uv sync`.
- `fastapi[standard]` instala FastAPI más el servidor (Uvicorn), la CLI `fastapi`, `httpx`
  (para pruebas), `python-multipart` (formularios) y otras utilidades.
- `ruff` revisa estilo y errores comunes, y formatea el código. `pytest` ejecuta pruebas.
- `--dev` las marca como dependencias de desarrollo: se usan mientras programas, no en el
  servidor de producción.

### Ejecutar con `uv run`

`uv run <comando>` ejecuta el comando **dentro del entorno del proyecto**, sin activarlo:

```bash
uv run python practica/fase-00/tipos.py
uv run fastapi dev practica/fase-00/main.py
uv run ruff check .
```

Si prefieres activar el entorno (para escribir `fastapi dev` sin `uv run`), también puedes:

```bash
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate
```

> Si PowerShell bloquea el script, ejecuta una vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

En este curso todos los comandos se escriben con `uv run`. Si en algún tutorial ves
`pip install paquete`, el equivalente es `uv add paquete`.

### 1.3 Git desde el primer minuto

```bash
git init
```

Crea un archivo `.gitignore`:

```gitignore
.venv/
__pycache__/
*.pyc
.env
.pytest_cache/
.ruff_cache/
*.db
```

**Por qué:** nunca se sube al repositorio el entorno virtual (pesa y depende del sistema) ni el
archivo `.env` (contiene secretos). En cambio, `pyproject.toml` y `uv.lock` **sí** se suben: son
la receta para reconstruir el entorno con `uv sync`.

### 1.4 Variables de entorno

Una variable de entorno es un valor que vive fuera del código, en el sistema. Se usa para
configuración y secretos.

```python
# practica/fase-00/entorno.py
import os

# os.getenv(nombre, valor_por_defecto) devuelve un str o el valor por defecto
nombre_app = os.getenv("APP_NAME", "Mi App")
modo_debug = os.getenv("DEBUG", "false").lower() == "true"  # siempre llega como texto

print(f"App: {nombre_app} · debug={modo_debug}")
```

```bash
# Windows (PowerShell)
$env:APP_NAME="TaskFlow"; uv run python practica/fase-00/entorno.py
# macOS / Linux
APP_NAME=TaskFlow uv run python practica/fase-00/entorno.py
```

**Clave:** las variables de entorno siempre son texto. Convertirlas a `bool`, `int`, etc. es
trabajo tuyo (en la fase 6 lo hará `pydantic-settings` por ti).

---

## Día 2 · Type hints: el idioma de FastAPI

Los type hints declaran qué tipo de dato espera o devuelve cada cosa. Python no los obliga en
tiempo de ejecución, pero **FastAPI sí los lee** para validar datos, convertirlos y generar la
documentación automática. Además, tu editor los usa para autocompletar y avisarte de errores.

### 2.1 Tipos básicos y colecciones

```python
# practica/fase-00/tipos.py

def saludar(nombre: str, veces: int = 1) -> str:
    #        ^ parámetro tipado   ^ con valor por defecto   ^ tipo de retorno
    return " ".join([f"Hola {nombre}"] * veces)


def promedio(notas: list[float]) -> float:
    # list[float] = lista cuyos elementos son float
    return sum(notas) / len(notas)


def contar_palabras(texto: str) -> dict[str, int]:
    # dict[str, int] = claves str, valores int
    conteo: dict[str, int] = {}
    for palabra in texto.lower().split():
        conteo[palabra] = conteo.get(palabra, 0) + 1
    return conteo


coordenada: tuple[float, float] = (4.6, -74.08)  # tupla de exactamente 2 float
etiquetas: set[str] = {"urgente", "casa"}
```

### 2.2 Valores opcionales y uniones

```python
def buscar_usuario(usuario_id: int) -> str | None:
    # "str | None" = puede devolver un str o None (antes se escribía Optional[str])
    usuarios = {1: "Ana", 2: "Luis"}
    return usuarios.get(usuario_id)


resultado = buscar_usuario(3)
if resultado is not None:      # el editor sabe que aquí resultado es str
    print(resultado.upper())
```

`int | str` significa "un int o un str". Ojo: **`| None` no hace opcional un parámetro**; lo que
lo hace opcional es darle un valor por defecto (`= None`).

### 2.3 Tipos con clases y `Annotated`

```python
from typing import Annotated


class Usuario:
    def __init__(self, nombre: str, edad: int) -> None:
        self.nombre = nombre
        self.edad = edad


def mayor_de_edad(usuario: Usuario) -> bool:
    return usuario.edad >= 18


# Annotated[tipo, metadatos]: el tipo sigue siendo int; lo demás es información extra
# que Python ignora pero que otras librerías (FastAPI) pueden leer.
Edad = Annotated[int, "debe ser positiva"]


def cumplir_anios(edad: Edad) -> Edad:
    return edad + 1
```

En FastAPI usarás `Annotated[int, Query(gt=0)]` para decir "un int que llega por la query y es
mayor que 0". Por eso conviene entender ya que **el primer argumento es el tipo y el resto son
metadatos**.

### 2.4 Pruébalo con el editor

Escribe `saludar(123)` en VS Code: Pylance lo subraya porque espera un `str`. Esa ayuda gratis es
la razón por la que en este curso **todo** el código lleva type hints.

---

## Día 3 · Python que FastAPI usa por dentro

### 3.1 Dataclasses: clases de datos sin repetir código

```python
# practica/fase-00/dataclasses_demo.py
from dataclasses import dataclass, field
from datetime import date


@dataclass
class Tarea:
    id: int
    titulo: str
    completada: bool = False
    etiquetas: list[str] = field(default_factory=list)  # nunca uses "= []" como defecto
    creada: date = field(default_factory=date.today)


t = Tarea(id=1, titulo="Estudiar tipos")
print(t)                       # __repr__ generado automáticamente
print(t == Tarea(1, "Estudiar tipos", creada=t.creada))  # __eq__ también: True
```

`@dataclass` genera `__init__`, `__repr__` y `__eq__` a partir de los atributos tipados.
`field(default_factory=list)` crea una lista nueva por instancia; con `= []` todas las tareas
compartirían la misma lista (un error clásico).

En la fase 2 verás los **modelos de Pydantic**, que se escriben casi igual pero además validan
los datos.

### 3.2 Decoradores: funciones que envuelven funciones

FastAPI registra rutas con decoradores (`@app.get("/")`). Entender cómo funcionan quita la magia.

```python
# practica/fase-00/decoradores.py
import time
from collections.abc import Callable
from functools import wraps


def medir_tiempo(funcion: Callable) -> Callable:
    @wraps(funcion)  # conserva el nombre y la documentación de la función original
    def envoltura(*args, **kwargs):
        inicio = time.perf_counter()
        resultado = funcion(*args, **kwargs)   # llama a la función original
        duracion = time.perf_counter() - inicio
        print(f"{funcion.__name__} tardó {duracion:.4f} s")
        return resultado

    return envoltura


@medir_tiempo            # equivale a: sumar_hasta = medir_tiempo(sumar_hasta)
def sumar_hasta(n: int) -> int:
    return sum(range(n))


print(sumar_hasta(1_000_000))
```

Un decorador que **registra** funciones (como hace FastAPI) se ve así:

```python
rutas: dict[str, Callable] = {}


def ruta(camino: str) -> Callable:
    def registrar(funcion: Callable) -> Callable:
        rutas[camino] = funcion   # guarda la función asociada al camino
        return funcion            # la devuelve sin cambios
    return registrar


@ruta("/hola")
def hola() -> str:
    return "hola"


print(rutas["/hola"]())  # "hola"
```

`@app.get("/hola")` hace algo parecido: guarda tu función para llamarla cuando llegue una
petición `GET /hola`.

### 3.3 Context managers: abrir y cerrar con garantía

```python
# practica/fase-00/contextos.py
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def conexion_falsa(nombre: str) -> Iterator[str]:
    print(f"Abriendo conexión a {nombre}")
    try:
        yield f"conexion:{nombre}"   # lo que recibe el bloque "with ... as c"
    finally:
        print(f"Cerrando conexión a {nombre}")  # se ejecuta aunque haya error


with conexion_falsa("tareas.db") as c:
    print("Usando", c)
```

Todo lo que va antes de `yield` es preparación; lo que va después, limpieza. En la fase 4 verás
**dependencias con `yield`**, que siguen exactamente este patrón para abrir y cerrar sesiones de
base de datos.

### 3.4 Excepciones propias

```python
class TareaNoEncontrada(Exception):
    def __init__(self, tarea_id: int) -> None:
        self.tarea_id = tarea_id
        super().__init__(f"No existe la tarea {tarea_id}")


def obtener(tareas: dict[int, str], tarea_id: int) -> str:
    if tarea_id not in tareas:
        raise TareaNoEncontrada(tarea_id)
    return tareas[tarea_id]


try:
    obtener({1: "a"}, 99)
except TareaNoEncontrada as error:
    print(error, "→ id:", error.tarea_id)
```

Una excepción con nombre propio dice **qué** salió mal en el idioma del negocio. En la fase 3 se
traducen a respuestas HTTP en un único lugar.

---

## Día 4 · Concurrencia, async/await y tu primera app

### 4.1 La idea

Una API pasa mucho tiempo **esperando**: a la base de datos, a otra API, al disco. Con `async`,
mientras una petición espera, el programa atiende otras. Es como un mesero que toma el pedido de
otra mesa mientras la cocina prepara el tuyo, en vez de quedarse parado frente a la cocina.

```python
# practica/fase-00/asincronia.py
import asyncio
import time


async def consultar(servicio: str, segundos: float) -> str:
    await asyncio.sleep(segundos)   # "espera sin bloquear": cede el turno a otras tareas
    return f"{servicio} listo"


async def secuencial() -> None:
    inicio = time.perf_counter()
    await consultar("usuarios", 1)
    await consultar("tareas", 1)
    await consultar("pagos", 1)
    print(f"Secuencial: {time.perf_counter() - inicio:.1f} s")   # ~3 s


async def concurrente() -> None:
    inicio = time.perf_counter()
    resultados = await asyncio.gather(          # lanza las tres a la vez
        consultar("usuarios", 1),
        consultar("tareas", 1),
        consultar("pagos", 1),
    )
    print(resultados, f"Concurrente: {time.perf_counter() - inicio:.1f} s")  # ~1 s


asyncio.run(secuencial())
asyncio.run(concurrente())
```

Reglas:

- `async def` define una **corrutina**. Llamarla no la ejecuta: devuelve algo que hay que
  `await`-ear.
- `await` solo puede usarse dentro de `async def`.
- `time.sleep()` **bloquea** todo; `await asyncio.sleep()` no.

### 4.2 `def` o `async def` en FastAPI

| Si dentro de la ruta… | Usa | Por qué |
| --- | --- | --- |
| llamas librerías con `await` (httpx async, bases de datos async) | `async def` | puedes esperar sin bloquear |
| llamas librerías normales que bloquean (la mayoría de ORMs síncronos, `requests`) | `def` | FastAPI la ejecuta en un hilo aparte y no bloquea al resto |
| no esperas nada (cálculos rápidos) | cualquiera | ambos funcionan |

El error grave es **`async def` + código que bloquea** (por ejemplo `time.sleep(5)` o
`requests.get`): congela toda la aplicación mientras dura.

### 4.3 Tu primera aplicación

```python
# practica/fase-00/main.py
import asyncio

from fastapi import FastAPI

app = FastAPI(title="Mi primera API")   # el objeto que recibe todas las peticiones


@app.get("/")                 # cuando llegue GET /, llama a esta función
def inicio() -> dict[str, str]:
    return {"mensaje": "Hola FastAPI"}   # FastAPI convierte el dict a JSON


@app.get("/espera")
async def espera() -> dict[str, str]:
    await asyncio.sleep(1)
    return {"mensaje": "Esperé 1 segundo sin bloquear a nadie"}
```

```bash
uv run fastapi dev practica/fase-00/main.py
```

- `fastapi dev` arranca en modo desarrollo: recarga sola cuando guardas cambios.
- Abre http://127.0.0.1:8000 para ver el JSON.
- Abre http://127.0.0.1:8000/docs: es la documentación interactiva (Swagger UI), generada a
  partir de tu código. Pulsa **Try it out** para llamar a la API.
- `fastapi run` es el modo producción (sin recarga); lo usarás en la fase 9.

### 4.4 Ruff

```bash
uv run ruff check .        # busca errores y malas prácticas
uv run ruff format .       # formatea el código
```

Acostúmbrate a ejecutar ambos antes de cada commit. La revisión de ejercicios también los usa.

---

## Resumen de la fase

- uv (`pyproject.toml` + `uv.lock`) + `.gitignore` + git = proyecto reproducible.
- Los type hints son la base de todo lo que hace FastAPI.
- `@dataclass`, decoradores, `with`/`yield` y excepciones propias reaparecen en las fases 2–4.
- `async def` sirve para esperar sin bloquear; nunca pongas código bloqueante dentro.

Siguiente paso: resuelve `ejercicios.md`.
