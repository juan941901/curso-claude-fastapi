# Fase 3 · Ejercicios para entregar

Pide la revisión con: "revisa el ejercicio N de la fase 3".

---

## E1 · Subida de avatares

**Concepto evaluado:** `UploadFile`, `Form`, validación de archivos, headers de respuesta.

**Enunciado.**

- `POST /avatares` recibe `archivo: UploadFile` y `usuario: str` por formulario.
- Acepta solo `image/png` y `image/jpeg` (si no, 415) y como máximo 1 MB (si no, 413).
- Guarda el archivo en `entregas/fase-03/ejercicio-01/subidas/` con un nombre generado por ti
  (por ejemplo, un UUID + extensión), nunca el nombre original.
- Responde 201 con `{"id", "usuario", "bytes", "tipo"}` y un header `Location: /avatares/{id}`.
- `GET /avatares/{id}` devuelve los metadatos (guárdalos en memoria).

**Requisitos**

- [ ] `[bloqueante]` Valida tipo y tamaño con los códigos 415 y 413.
- [ ] `[bloqueante]` El nombre en disco no depende de `filename`.
- [ ] Usa `async def` y `await archivo.read()`.
- [ ] Header `Location` en la respuesta 201.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-03/ejercicio-01/main.py` (añade `subidas/` a un `.gitignore`)

---

## E2 · Inventario con excepciones de dominio

**Concepto evaluado:** separar el dominio de HTTP, `exception_handler`, formato de error único.

**Enunciado.**

1. `dominio.py` (sin importar FastAPI): clase `Inventario` con `agregar(producto, cantidad)`,
   `retirar(producto, cantidad)` y `stock(producto)`, y las excepciones `ProductoNoEncontrado`,
   `StockInsuficiente` y `CantidadInvalida` (todas heredan de una base `ErrorInventario`).
2. `main.py`: endpoints `POST /productos/{nombre}/entradas`, `POST /productos/{nombre}/salidas`
   y `GET /productos/{nombre}`, que usan `Inventario`.
3. Un handler que traduzca: no encontrado → 404, stock insuficiente → 409, cantidad inválida →
   400, siempre con el formato `{"error": {"codigo": ..., "mensaje": ...}}`.
4. Un handler para `RequestValidationError` con el mismo formato.

**Requisitos**

- [ ] `[bloqueante]` `dominio.py` no importa nada de `fastapi`.
- [ ] `[bloqueante]` Las rutas no usan `HTTPException` para errores de negocio.
- [ ] Todos los errores (incluida la validación) comparten el mismo formato.
- [ ] Añadir un error nuevo solo requiere una clase y una línea de mapeo.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-03/ejercicio-02/` (`dominio.py`, `main.py`)

---

## E3 · TaskFlow: errores, PATCH y adjuntos

**Concepto evaluado:** aplicar toda la fase al proyecto.

**Enunciado.**

1. `taskflow/app/errores.py`: `ErrorTaskFlow` (base), `TareaNoEncontrada`, `TareaDuplicada`
   (dos tareas no pueden tener el mismo título) y el handler que los traduce.
2. `PATCH /tareas/{tarea_id}` con `TareaActualizar` y `exclude_unset=True`.
3. En `GET /tareas` y `POST /tareas`, lee el header `X-Request-ID` con `Header()` y devuélvelo
   en la respuesta con `response.headers` (si no llega, genera uno con `uuid4`). En la fase 6
   lo moverás a un middleware para que aplique a todas las rutas.
4. `POST /tareas/{tarea_id}/adjuntos` (archivo ≤ 5 MB) que guarda los metadatos del adjunto
   en la tarea; `GET /tareas/{tarea_id}/adjuntos` los lista.
5. Todas las rutas con `tags` y `summary`; los errores posibles declarados en `responses`.
6. Commit y `git tag fase-03`.

**Requisitos**

- [ ] `[bloqueante]` `PATCH` modifica solo los campos enviados.
- [ ] `[bloqueante]` Los errores de negocio salen del handler central con formato único.
- [ ] `TareaDuplicada` responde 409.
- [ ] `X-Request-ID` está en la respuesta de esos dos endpoints, llegue o no en la petición.
- [ ] Los adjuntos validan el tamaño.
- [ ] Type hints, `ruff check` sin errores y tag `fase-03`.

**Entrega:** proyecto `taskflow/`
