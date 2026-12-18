# Fase 2 · Ejercicios para entregar

Pide la revisión con: "revisa el ejercicio N de la fase 2".

---

## E1 · Pedidos con modelos anidados

**Concepto evaluado:** `Field`, modelos anidados, tipos extra (`UUID`, `datetime`, `Decimal`,
`EmailStr`), ejemplos en el esquema.

**Enunciado.** API de pedidos de una tienda.

- `Cliente`: `nombre` (2–80), `email` (`EmailStr`), `direccion` (modelo anidado `Direccion`
  con `ciudad`, `calle`, `codigo_postal` de 5 a 6 dígitos con `pattern`).
- `ItemPedido`: `producto` (texto), `cantidad` (> 0, ≤ 100), `precio_unitario` (`Decimal` ≥ 0).
- `PedidoCrear`: `cliente: Cliente`, `items: list[ItemPedido]` (al menos 1), `notas`
  opcional. Incluye un ejemplo con `json_schema_extra`.
- `PedidoRespuesta`: todo lo anterior más `id: UUID`, `creado_en: datetime` y `total: Decimal`
  (suma de `cantidad × precio_unitario`).
- Endpoints: `POST /pedidos` (201) → `PedidoRespuesta`; `GET /pedidos/{pedido_id}` (UUID).

**Requisitos**

- [ ] `[bloqueante]` Los modelos están anidados (no un único modelo plano).
- [ ] `[bloqueante]` `total` se calcula en el servidor; el cliente no lo envía.
- [ ] Dinero con `Decimal`, nunca `float`.
- [ ] Un item con `cantidad: 0` produce un 422 que señala el item exacto.
- [ ] El ejemplo aparece en `/docs`.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-02/ejercicio-01/` (`main.py` y `schemas.py`)

---

## E2 · Usuarios: entrada, base de datos y salida

**Concepto evaluado:** modelos por propósito, modelo de respuesta como filtro, SRP y DRY.

**Enunciado.**

- Modelos `UsuarioBase`, `UsuarioCrear` (con `password` y `confirmar_password`),
  `UsuarioEnBD` (con `password_hash` y `activo`) y `UsuarioPublico`.
- `POST /usuarios` (201): si las contraseñas no coinciden responde 400. Guarda en memoria.
- `GET /usuarios` y `GET /usuarios/{id}` devuelven `UsuarioPublico`.
- `RESPUESTAS.md`:
  1. ¿Cómo garantiza tu código que `password_hash` nunca sale en una respuesta?
  2. ¿Qué principio SOLID aplica tener cuatro modelos y por qué?
  3. ¿Qué pasa si declaras a la vez tipo de retorno y `response_model` distintos?

**Requisitos**

- [ ] `[bloqueante]` Ninguna respuesta incluye `password`, `confirmar_password` ni
      `password_hash`.
- [ ] `[bloqueante]` Los modelos usan herencia para no repetir campos.
- [ ] `confirmar_password` no se guarda.
- [ ] Respuestas correctas en `RESPUESTAS.md`.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-02/ejercicio-02/` (`main.py`, `schemas.py`, `RESPUESTAS.md`)

---

## E3 · TaskFlow: esquemas por propósito

**Concepto evaluado:** aplicar SRP a los esquemas de un proyecto real.

**Enunciado.**

1. Mueve los modelos a `taskflow/app/schemas.py`.
2. Crea `TareaBase`, `TareaCrear`, `TareaActualizar` (todos los campos opcionales, para la fase
   3) y `TareaRespuesta`.
3. Añade a las tareas:
   - `fecha_limite: date | None`
   - `prioridad: int` de 1 a 5 (por defecto 3)
   - `etiquetas: list[Etiqueta]`, donde `Etiqueta` tiene `nombre` (1–20) y `color` en formato
     hexadecimal `#RRGGBB` (usa `pattern`)
   - `creada_en: datetime` (solo en la respuesta; la pone el servidor)
4. Todos los endpoints declaran modelo de respuesta y código de estado.
5. Un ejemplo en `TareaCrear`.
6. Commit y `git tag fase-02`.

**Requisitos**

- [ ] `[bloqueante]` Existen los cuatro esquemas, en `schemas.py`, y las rutas los usan.
- [ ] `[bloqueante]` `creada_en` no se puede enviar desde el cliente.
- [ ] Validaciones de `prioridad` y `color` activas.
- [ ] Todos los endpoints tienen modelo de respuesta y código de estado explícito.
- [ ] Los endpoints de fases anteriores siguen funcionando.
- [ ] Type hints, `ruff check` sin errores y tag `fase-02`.

**Entrega:** proyecto `taskflow/`
