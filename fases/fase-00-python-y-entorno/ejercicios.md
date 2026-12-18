# Fase 0 · Ejercicios para entregar

Cada ejercicio indica el **concepto que evalúa**, los **requisitos** (los marcados `[bloqueante]`
son obligatorios para aprobar) y **dónde entregarlo**. Cuando termines, pide:
"revisa el ejercicio N de la fase 0".

---

## E1 · Tipos y dataclasses

**Concepto evaluado:** type hints en colecciones y opcionales, dataclasses.

**Enunciado.** Escribe un módulo que gestione una lista de tareas en memoria.

1. Una `@dataclass` `Tarea` con: `id: int`, `titulo: str`, `estado: str` (por defecto
   `"pendiente"`), `prioridad: int` (por defecto `3`) y `etiquetas: list[str]`.
2. Estas funciones:
   - `filtrar_por_estado(tareas: list[Tarea], estado: str) -> list[Tarea]`
   - `buscar(tareas: list[Tarea], tarea_id: int) -> Tarea | None`
   - `contar_por_estado(tareas: list[Tarea]) -> dict[str, int]`
   - `etiquetas_unicas(tareas: list[Tarea]) -> set[str]`
   - `ordenar_por_prioridad(tareas: list[Tarea], descendente: bool = False) -> list[Tarea]`
3. Un bloque `if __name__ == "__main__":` que cree al menos 5 tareas y muestre el resultado de
   cada función.

**Requisitos**

- [ ] `[bloqueante]` Todas las funciones y atributos tienen type hints, incluido el retorno.
- [ ] `[bloqueante]` `etiquetas` usa `field(default_factory=list)`, no `= []`.
- [ ] `buscar` devuelve `None` (no lanza error) si el id no existe.
- [ ] Ninguna función modifica la lista que recibe (devuelve una nueva).
- [ ] No se usa `Any`.
- [ ] `ruff check` sin errores.

**Entrega:** `entregas/fase-00/ejercicio-01/tareas.py`

**Cómo verificar:** `uv run python entregas/fase-00/ejercicio-01/tareas.py`

**Pistas:** `sorted(..., key=lambda t: t.prioridad, reverse=...)`; una comprensión de conjunto
`{e for t in tareas for e in t.etiquetas}`.

---

## E2 · Concurrencia y decoradores

**Concepto evaluado:** `async`/`await`, `asyncio.gather`, decoradores.

**Enunciado.**

1. Escribe `async def obtener_dato(fuente: str, segundos: float) -> dict[str, str]` que simule
   una consulta con `asyncio.sleep`.
2. Escribe un decorador `medir_tiempo_async` que funcione con funciones `async` e imprima
   cuánto tardaron. (Pista: la envoltura también debe ser `async def` y usar `await`).
3. Dos funciones decoradas: `cargar_secuencial()` y `cargar_concurrente()`, que consulten tres
   fuentes de 1, 2 y 1,5 segundos. La concurrente debe tardar unos 2 s y la secuencial unos 4,5 s.
4. Un archivo `RESPUESTAS.md` que responda con tus palabras:
   1. ¿Por qué la versión concurrente tarda lo que la consulta más lenta?
   2. ¿Qué pasaría si dentro de `obtener_dato` usaras `time.sleep` en vez de `asyncio.sleep`?
   3. En FastAPI, ¿cuándo declararías una ruta con `def` y cuándo con `async def`?

**Requisitos**

- [ ] `[bloqueante]` La versión concurrente usa `asyncio.gather` y tarda claramente menos.
- [ ] `[bloqueante]` El decorador usa `functools.wraps` y funciona con corrutinas.
- [ ] `RESPUESTAS.md` responde las tres preguntas de forma correcta.
- [ ] Type hints completos y `ruff check` sin errores.

**Entrega:** `entregas/fase-00/ejercicio-02/concurrencia.py` y `RESPUESTAS.md`

**Cómo verificar:** `uv run python entregas/fase-00/ejercicio-02/concurrencia.py`

---

## E3 · TaskFlow: proyecto inicial

**Concepto evaluado:** entorno profesional, variables de entorno, primera app FastAPI.

**Enunciado.** Crea el proyecto que crecerá durante todo el curso.

1. Carpeta `taskflow/` como proyecto uv independiente: dentro de ella ejecuta
   `uv init --bare --no-workspace --python 3.15` (`--no-workspace` evita que se mezcle con el
   proyecto del curso) y `uv add "fastapi[standard]"` y `uv add --dev ruff pytest`. Añade su
   `.gitignore`.
2. Repositorio git inicializado **dentro de `taskflow/`**.
3. `taskflow/app/main.py` con:
   - `GET /` → `{"app": <nombre>, "version": "0.1.0"}`, donde `<nombre>` sale de la variable de
     entorno `APP_NAME` (por defecto `"TaskFlow"`).
   - `GET /salud` → `{"estado": "ok"}`.
4. `taskflow/README.md` con los pasos para instalar y ejecutar el proyecto.
5. Commit y etiqueta: `git tag fase-00`.

**Requisitos**

- [ ] `[bloqueante]` `uv run fastapi dev app/main.py` arranca y ambos endpoints responden.
- [ ] `[bloqueante]` `.venv` y `.env` están en `.gitignore`; `pyproject.toml` y `uv.lock`
      están en git.
- [ ] `APP_NAME` cambia el nombre devuelto sin tocar el código.
- [ ] Las funciones de ruta tienen tipo de retorno.
- [ ] El README permite a otra persona ejecutar el proyecto.
- [ ] Existe el tag `fase-00`.

**Entrega:** carpeta `taskflow/`

**Cómo verificar:**

```bash
cd taskflow
uv sync
uv run fastapi dev app/main.py
# en otra terminal: curl http://127.0.0.1:8000/  y  curl http://127.0.0.1:8000/salud
```
