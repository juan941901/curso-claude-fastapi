# Fase 1 · Ejercicios para entregar

Pide la revisión con: "revisa el ejercicio N de la fase 1".

---

## E1 · API de calificaciones

**Concepto evaluado:** parámetros de path con `Enum`, parámetros de query opcionales, orden de
rutas.

**Enunciado.** Una API en memoria para consultar calificaciones de estudiantes.

- Datos iniciales: al menos 8 registros `{"id", "estudiante", "materia", "nota"}` con notas
  entre 0.0 y 5.0.
- `Materia` es un `Enum`: `matematicas`, `lenguaje`, `ciencias`, `historia`.
- Endpoints:
  - `GET /calificaciones` con query opcionales `materia`, `nota_minima` (float) y `aprobadas`
    (bool: si es `true`, solo notas ≥ 3.0).
  - `GET /calificaciones/{calificacion_id}` → 404 si no existe.
  - `GET /materias/{materia}/promedio` → `{"materia": ..., "promedio": ..., "cantidad": ...}`.
  - `GET /calificaciones/mejor` → la calificación más alta.

**Requisitos**

- [ ] `[bloqueante]` `materia` en la ruta usa el `Enum` (un valor inválido da 422).
- [ ] `[bloqueante]` `GET /calificaciones/mejor` funciona (orden correcto de las rutas).
- [ ] Los tres filtros de query se pueden combinar.
- [ ] 404 con `HTTPException` para ids inexistentes.
- [ ] El promedio de una materia sin notas no rompe la API (devuelve 0 o 404, y lo justificas en
      un comentario).
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-01/ejercicio-01/main.py`

**Cómo verificar:** `uv run fastapi dev entregas/fase-01/ejercicio-01/main.py` y prueba en `/docs`.

---

## E2 · Calculadora con validaciones

**Concepto evaluado:** `Annotated` con `Query`/`Path`, validaciones numéricas y de string, lectura
de errores 422.

**Enunciado.**

1. `GET /calcular/{operacion}` donde `operacion` es un Enum (`sumar`, `restar`, `multiplicar`,
   `dividir`) y `a`, `b` son floats por query.
   - `b` debe ser distinto de 0 al dividir → responde 400 con un mensaje claro.
   - `a` y `b` entre -1 000 000 y 1 000 000.
2. `GET /repetir` con query `texto` (3 a 20 caracteres, solo letras: usa `pattern`) y `veces`
   (1 a 10) → `{"resultado": "texto texto texto"}`.
3. `RESPUESTAS.md`: haz tres peticiones inválidas a propósito (por ejemplo `veces=50`,
   `texto=ab1`, `a=abc`), pega el JSON del error 422 de cada una y explica qué significan
   `loc`, `msg` e `input`.

**Requisitos**

- [ ] `[bloqueante]` Todas las validaciones usan `Annotated[..., Query(...)]` o `Path(...)`.
- [ ] `[bloqueante]` La división entre 0 responde 400, no 500.
- [ ] `RESPUESTAS.md` explica correctamente los tres errores.
- [ ] Cada parámetro tiene `description`, visible en `/docs`.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-01/ejercicio-02/main.py` y `RESPUESTAS.md`

---

## E3 · TaskFlow: CRUD en memoria

**Concepto evaluado:** CRUD completo con path, query y body; modelos de parámetros query.

**Enunciado.** En `taskflow/app/main.py`, añade tareas guardadas en un `dict` en memoria.

- `EstadoTarea` (Enum): `pendiente`, `en_progreso`, `completada`.
- Modelo `TareaCrear`: `titulo` (3–100 caracteres), `descripcion` (opcional, máx. 500),
  `estado` (por defecto `pendiente`).
- Modelo de query `FiltrosTareas`: `estado` (opcional), `limit` (1–100, por defecto 10),
  `offset` (≥ 0, por defecto 0).
- Endpoints:
  - `GET /tareas` (usa `FiltrosTareas`)
  - `GET /tareas/{tarea_id}` (`tarea_id` > 0; 404 si no existe)
  - `POST /tareas` (201)
  - `PUT /tareas/{tarea_id}`
  - `DELETE /tareas/{tarea_id}` (204)
- Commit y `git tag fase-01`.

**Requisitos**

- [ ] `[bloqueante]` Los cinco endpoints funcionan y usan el método HTTP correcto.
- [ ] `[bloqueante]` Los filtros se declaran con un modelo y `Annotated[FiltrosTareas, Query()]`.
- [ ] Validaciones de `titulo`, `descripcion` y `tarea_id` activas (422 al incumplirlas).
- [ ] Códigos 201, 204 y 404 donde corresponde.
- [ ] Los endpoints de la fase 0 siguen funcionando.
- [ ] Type hints, `ruff check` sin errores y tag `fase-01`.

**Entrega:** proyecto `taskflow/`
