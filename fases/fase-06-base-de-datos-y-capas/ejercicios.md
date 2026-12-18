# Fase 6 · Ejercicios para entregar

Pide la revisión con: "revisa el ejercicio N de la fase 6".

---

## E1 · Biblioteca con SQLModel

**Concepto evaluado:** modelos de tabla, relaciones, sesiones y consultas.

**Enunciado.** Script (sin FastAPI) con SQLite:

1. Tablas `Autor` (`id`, `nombre`, `pais`) y `Libro` (`id`, `titulo`, `anio`, `autor_id` con
   `Field(foreign_key="autor.id")`). Opcional: `Relationship` para navegar `autor.libros`.
2. `poblar(session)`: crea 3 autores y 8 libros.
3. Funciones de consulta, cada una recibe la sesión:
   - `libros_de(session, nombre_autor) -> list[Libro]`
   - `libros_entre(session, desde: int, hasta: int) -> list[Libro]` ordenados por año
   - `contar_por_pais(session) -> dict[str, int]`
4. `main()` que crea la BD desde cero, la puebla y muestra los resultados.

**Requisitos**

- [ ] `[bloqueante]` Clave foránea declarada entre `Libro` y `Autor`.
- [ ] `[bloqueante]` Las consultas usan `select(...)` con `where`/`order_by`, no filtros en
      Python sobre `.all()`.
- [ ] La sesión se maneja con `with Session(engine) as session`.
- [ ] Ejecutarlo dos veces no duplica datos (borra o recrea la BD al inicio).
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-06/ejercicio-01/biblioteca.py`

---

## E2 · Settings, middleware y tareas en segundo plano

**Concepto evaluado:** `pydantic-settings`, middleware, CORS, `BackgroundTasks`, routers,
lifespan.

**Enunciado.** App pequeña de **contacto**:

1. `Settings` con `app_name`, `debug`, `cors_origins: list[str]`, `archivo_mensajes` (ruta) y
   `max_mensaje: int`. Se leen de `.env` (entrega un `.env.example`).
2. Middleware que añade `X-Process-Time` y `X-Request-ID` (el recibido o uno nuevo).
3. CORS configurado desde `cors_origins`.
4. Router `contacto` con `POST /contacto` que valida el mensaje (longitud ≤ `max_mensaje`),
   responde 202 de inmediato y guarda el mensaje en `archivo_mensajes` con una tarea en segundo
   plano.
5. `GET /info` devuelve `app_name` y `debug` (útil para comprobar que se leyó el `.env`).
6. Lifespan que imprime "arrancando" y "apagando".

**Requisitos**

- [ ] `[bloqueante]` Ningún valor configurable está escrito en el código: todo sale de
      `Settings`.
- [ ] `[bloqueante]` La escritura del archivo ocurre en una tarea en segundo plano.
- [ ] Ambos headers aparecen en todas las respuestas.
- [ ] La app está dividida en `main.py`, `core/config.py` y `routers/contacto.py`.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-06/ejercicio-02/`

---

## E3 · TaskFlow: base de datos y capas

**Concepto evaluado:** arquitectura por capas completa, repositorio SQL intercambiable,
migraciones.

**Enunciado.**

1. Reorganiza `taskflow/app/` con la estructura de la lección: `core/`, `db.py`, `models/`,
   `schemas/`, `repositories/`, `services/`, `routers/` (uno por recurso: `tareas.py`,
   `usuarios.py`, `auth.py`) y `dependencies.py`.
2. Tablas SQLModel para `Usuario`, `Tarea` y `Etiqueta` (relación de tarea con su propietario).
3. `RepositorioTareasSQL` y `RepositorioUsuariosSQL` que cumplen los mismos `Protocol` que los
   de memoria.
4. `Settings` con `database_url`, `repositorio` (`memoria` | `sql`), `secret_key`,
   `cors_origins`, `minutos_token`.
5. Migraciones con Alembic (al menos la migración inicial).
6. Middleware de `X-Request-ID` y `X-Process-Time` (sustituye lo hecho en la fase 3).
7. Al completar una tarea, una tarea en segundo plano registra el evento en un log.
8. Funciona con SQLite y con PostgreSQL cambiando solo `DATABASE_URL`.
9. Commit y `git tag fase-06`.

**Requisitos**

- [ ] `[bloqueante]` `TareaService` no cambió para soportar SQL (solo se añadió el repositorio).
- [ ] `[bloqueante]` Cambiar `REPOSITORIO=memoria` ↔ `sql` no exige tocar código.
- [ ] Existe al menos una migración de Alembic y `uv run alembic upgrade head` funciona.
- [ ] Los routers no importan nada de `sqlmodel`.
- [ ] Toda la configuración sale de `Settings`; `.env.example` actualizado.
- [ ] Todo lo de las fases anteriores sigue funcionando.
- [ ] Type hints, `ruff check` sin errores y tag `fase-06`.

**Entrega:** proyecto `taskflow/`
