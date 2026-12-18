# Fase 8 · Ejercicios para entregar

**Elige al menos 4 de los 6.** Todos se hacen sobre TaskFlow y **cada uno debe incluir pruebas**
(la fase 7 ya te dio la base). Pide la revisión con: "revisa el ejercicio N de la fase 8".

Al terminar los cuatro: commit y `git tag fase-08`.

---

## E1 · Permisos con scopes

**Concepto evaluado:** `Security`, `SecurityScopes`, scopes en el JWT.

- Scopes `tareas:leer`, `tareas:escribir`, `usuarios:admin`.
- `/token` incluye en el token solo los scopes pedidos que el usuario tiene permitidos (los
  usuarios normales no pueden obtener `usuarios:admin`).
- Cada ruta de tareas exige el scope adecuado.

**Requisitos**

- [ ] `[bloqueante]` Un token sin `tareas:escribir` no puede crear tareas.
- [ ] `[bloqueante]` Un usuario normal no obtiene `usuarios:admin` aunque lo pida.
- [ ] Pruebas para cada combinación relevante.

**Entrega:** `taskflow/` (+ pruebas en `taskflow/tests/`)

---

## E2 · Exportar tareas

**Concepto evaluado:** `StreamingResponse` y respuestas personalizadas.

- `GET /tareas/exportar?formato=csv|jsonl` → CSV (con el módulo `csv`) o JSON Lines, por
  streaming, como archivo descargable.
- Solo exporta las tareas del usuario autenticado.

**Requisitos**

- [ ] `[bloqueante]` Usa `StreamingResponse` con un generador.
- [ ] `[bloqueante]` Header `Content-Disposition` y `media_type` correctos para cada formato.
- [ ] Un título con comas o comillas no rompe el CSV (pruébalo).
- [ ] Pruebas de ambos formatos.

---

## E3 · Notificaciones en tiempo real

**Concepto evaluado:** WebSockets.

- `WS /ws/notificaciones?token=...` autenticado (token inválido → cerrar con código 1008).
- Al crear, completar o borrar una tarea, el propietario recibe un mensaje JSON
  `{"evento": ..., "tarea_id": ...}`.
- Un usuario no recibe eventos de tareas ajenas.

**Requisitos**

- [ ] `[bloqueante]` La conexión exige un token válido.
- [ ] `[bloqueante]` Los eventos llegan solo al propietario.
- [ ] La desconexión se maneja sin errores.
- [ ] Prueba con `client.websocket_connect`.

---

## E4 · Panel de administración como sub aplicación

**Concepto evaluado:** `app.mount`, dependencias globales de una sub aplicación.

- Sub aplicación montada en `/admin`, protegida por una dependencia que exige rol o scope de
  administración.
- `GET /admin/usuarios`, `PATCH /admin/usuarios/{id}` (activar/desactivar) y
  `GET /admin/estadisticas` (tareas por estado).
- Documentación propia en `/admin/docs`.

**Requisitos**

- [ ] `[bloqueante]` Toda la sub aplicación está protegida (sin repetir la dependencia en cada
      ruta).
- [ ] `[bloqueante]` Las rutas de admin reutilizan los servicios existentes (no duplican lógica).
- [ ] Un usuario desactivado no puede iniciar sesión.
- [ ] Pruebas de acceso permitido y denegado.

---

## E5 · Cliente TypeScript generado

**Concepto evaluado:** contrato OpenAPI de calidad.

- `generate_unique_id_function` para nombres de operación legibles.
- Todas las rutas documentan sus respuestas de error con un modelo `ErrorRespuesta`.
- Genera el cliente con `@hey-api/openapi-ts` en `taskflow-cliente/` y escribe un pequeño
  `ejemplo.ts` que inicie sesión y liste tareas.
- `CLIENTE.md` con los pasos para regenerarlo.

**Requisitos**

- [ ] `[bloqueante]` `/openapi.json` tiene `operationId` legibles y únicos.
- [ ] `[bloqueante]` Los errores 401, 404, 409 y 422 están documentados donde aplican.
- [ ] El cliente generado existe y `ejemplo.ts` compila.

---

## E6 · Observabilidad

**Concepto evaluado:** OpenTelemetry y logging estructurado.

- Instrumenta TaskFlow con OpenTelemetry (exportador de consola, activable con un setting
  `telemetria: bool`).
- Un tramo (*span*) propio en cada método de `TareaService`, con atributos útiles
  (`tarea.id`, `usuario.id`).
- Logging con el módulo `logging` en formato JSON, incluyendo el `X-Request-ID` en cada línea.

**Requisitos**

- [ ] `[bloqueante]` La telemetría se activa o desactiva solo con configuración.
- [ ] `[bloqueante]` Cada petición produce una traza con los tramos del servicio dentro.
- [ ] Los logs incluyen el id de la petición.
- [ ] Una prueba comprueba que la app funciona con la telemetría desactivada.
