# Fase 7 · Ejercicios para entregar

Los tres ejercicios se hacen sobre TaskFlow. Pide la revisión con:
"revisa el ejercicio N de la fase 7".

---

## E1 · Pruebas unitarias del servicio

**Concepto evaluado:** pruebas unitarias con fakes, fixtures, `parametrize`, AAA.

**Enunciado.** En `taskflow/tests/unit/`:

- Un repositorio falso (o usa el de memoria) para construir `TareaService` sin BD.
- Al menos **10 pruebas** de `TareaService` que cubran: crear, título duplicado, obtener
  inexistente, tarea ajena (propiedad), cada regla de transición de estado, fecha límite en el
  pasado, actualización parcial y listado con filtros.
- Al menos una prueba con `@pytest.mark.parametrize`.

**Requisitos**

- [ ] `[bloqueante]` Las pruebas unitarias no usan `TestClient` ni base de datos.
- [ ] `[bloqueante]` Todas pasan con `uv run pytest tests/unit`.
- [ ] Cada regla de negocio del servicio tiene al menos una prueba que la hace fallar.
- [ ] Nombres descriptivos y estructura Arrange–Act–Assert.
- [ ] Fixtures en lugar de código repetido.

**Entrega:** `taskflow/tests/unit/`

---

## E2 · Pruebas de integración

**Concepto evaluado:** `TestClient`, BD de prueba aislada, `dependency_overrides`, rutas
protegidas.

**Enunciado.** En `taskflow/tests/integration/` y `taskflow/tests/conftest.py`:

- Fixtures `session` (SQLite en memoria con `StaticPool`), `client` (con override de
  `get_session`) y `auth` (headers con token).
- Pruebas de: registro y login (incluido login fallido), CRUD completo de tareas, 401 sin
  token, 404 al acceder a tarea ajena (con dos usuarios), 409 por duplicado, 422 por datos
  inválidos y que `X-Request-ID` aparece en las respuestas.
- Al menos una prueba asíncrona con `httpx.AsyncClient`.

**Requisitos**

- [ ] `[bloqueante]` Ninguna prueba toca la base de datos real (`.db` del proyecto).
- [ ] `[bloqueante]` `dependency_overrides` se limpia después de cada prueba.
- [ ] Hay una prueba con dos usuarios que demuestra el aislamiento de datos.
- [ ] Todas las pruebas son independientes (pasan en cualquier orden).
- [ ] Todas pasan con `uv run pytest tests/integration`.

**Entrega:** `taskflow/tests/`

---

## E3 · Cobertura, pre-commit y CI

**Concepto evaluado:** automatización de la calidad.

**Enunciado.**

1. `pyproject.toml` con configuración de pytest (cobertura mínima 80 %), Ruff y mypy.
2. `.pre-commit-config.yaml` con Ruff (lint y formato).
3. `.github/workflows/ci.yml` que instale con `uv sync --locked` y ejecute `ruff check`,
   `ruff format --check`, `mypy app` y `pytest` con `uv run`.
4. Sube el repositorio a GitHub y comprueba que el CI pasa (añade la insignia de estado al
   README).
5. `CALIDAD.md` con la salida de `uv run pytest --cov` y 3 líneas sobre qué partes quedaron sin cubrir
   y por qué.
6. Commit y `git tag fase-07`.

**Requisitos**

- [ ] `[bloqueante]` `uv run pytest` pasa con cobertura ≥ 80 %.
- [ ] `[bloqueante]` El workflow de CI existe y ejecuta lint, tipos y pruebas.
- [ ] `uv run pre-commit run --all-files` pasa.
- [ ] `uv run mypy app` sin errores (o con justificación de los que queden en `CALIDAD.md`).
- [ ] Tag `fase-07`.

**Entrega:** proyecto `taskflow/`
