# Fase 4 · Ejercicios para entregar

Pide la revisión con: "revisa el ejercicio N de la fase 4".

---

## E1 · Dependencias reutilizables

**Concepto evaluado:** dependencias de función y de clase, sub-dependencias, dependencias en el
decorador y globales, `yield`.

**Enunciado.** API de **eventos** en memoria.

1. Clase `Paginacion` (limit 1–50, offset ≥ 0) usada en `GET /eventos` y `GET /lugares`.
2. Clase `FiltroFechas` (`desde: date | None`, `hasta: date | None`) que lanza 400 si
   `desde > hasta`. Úsala en `GET /eventos`.
3. `verificar_api_key`: lee el header `X-API-Key` y lo compara con la variable de entorno
   `API_KEY`; si no coincide → 401. Aplícala con `dependencies=[...]` a `POST` y `DELETE`.
4. Una dependencia **global** que imprima en consola `"<método> <ruta>"` de cada petición.
5. `obtener_registro()` con `yield` que abra un archivo `registro.log` en modo append, lo
   entregue a la ruta `POST /eventos` (que escribe una línea) y lo cierre en `finally`.

**Requisitos**

- [ ] `[bloqueante]` `Paginacion` se declara una vez y se usa en dos rutas mediante un alias.
- [ ] `[bloqueante]` La dependencia con `yield` cierra el archivo en `finally`.
- [ ] `verificar_api_key` no aparece como parámetro de las funciones de ruta.
- [ ] La validación de fechas vive en la dependencia, no en la ruta.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-04/ejercicio-01/` (`main.py`, `dependencies.py`)

---

## E2 · Notificador con inversión de dependencias

**Concepto evaluado:** DIP con `Protocol`, servicio con inyección por constructor,
`dependency_overrides`.

**Enunciado.**

1. `Notificador` (`Protocol`) con `enviar(destino: str, mensaje: str) -> None`.
2. Dos implementaciones: `NotificadorConsola` (imprime) y `NotificadorArchivo` (escribe en
   `notificaciones.txt`). La variable de entorno `NOTIFICADOR=consola|archivo` decide cuál
   entrega la dependencia `get_notificador`.
3. `RegistroService` con `registrar(email: str) -> dict`, que guarda el email en memoria (sin
   duplicados → excepción de dominio) y usa el notificador para enviar una bienvenida.
4. `POST /registros` que usa el servicio por `Depends`.
5. `probar_sin_http.py`: crea un `NotificadorEspia` que guarda los mensajes en una lista, se lo
   pasa a `RegistroService` y comprueba con `assert` que se envió la bienvenida.
6. `RESPUESTAS.md`: explica qué principios SOLID aplicaste y qué tendrías que cambiar para
   añadir un `NotificadorSMS`.

**Requisitos**

- [ ] `[bloqueante]` `RegistroService` recibe el notificador por constructor y su tipo es el
      `Protocol`, no una clase concreta.
- [ ] `[bloqueante]` La ruta no crea ni el servicio ni el notificador.
- [ ] `probar_sin_http.py` funciona sin levantar el servidor.
- [ ] Añadir `NotificadorSMS` no exige modificar `RegistroService` (lo explicas en
      `RESPUESTAS.md`).
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-04/ejercicio-02/`

---

## E3 · TaskFlow: servicio y repositorio

**Concepto evaluado:** reestructurar el proyecto según DIP y SRP.

**Enunciado.**

1. `taskflow/app/repositories/tareas.py`: `TareaRepositorio` (`Protocol`) y
   `RepositorioTareasMemoria`.
2. `taskflow/app/services/tareas.py`: `TareaService` con todas las reglas de negocio:
   - título único (lanza `TareaDuplicada`)
   - una tarea `completada` no puede volver a `pendiente` (lanza `TransicionInvalida`)
   - `fecha_limite` no puede estar en el pasado al crear la tarea
3. `taskflow/app/dependencies.py`: `get_repo` (instancia única), `get_service` y el alias
   `TareaServiceDep`. Añade también `get_session()` con `yield` que por ahora no haga nada
   (se completará en la fase 6).
4. Las rutas de tareas solo llaman al servicio: no tocan el `dict` ni contienen reglas.
5. Commit y `git tag fase-04`.

**Requisitos**

- [ ] `[bloqueante]` Ninguna ruta accede directamente al almacenamiento.
- [ ] `[bloqueante]` `TareaService` depende del `Protocol`, no de `RepositorioTareasMemoria`.
- [ ] Las reglas de negocio están en el servicio y lanzan excepciones de dominio.
- [ ] El repositorio en memoria conserva los datos entre peticiones.
- [ ] Todo lo de las fases anteriores sigue funcionando.
- [ ] Type hints, `ruff check` sin errores y tag `fase-04`.

**Entrega:** proyecto `taskflow/`
