# Fase 8 · Guía avanzada

**Días 35–38 · Semanas 7–8**

La [guía avanzada](https://fastapi.tiangolo.com/es/advanced/) no se lee de corrido: se elige por
necesidad. Esta lección cubre los seis temas con más valor práctico. **Debes aplicar al menos
cuatro** en TaskFlow (ver `ejercicios.md`). Sugerencia: un tema por día, lectura en la mañana y
práctica en la tarde.

| Tema | Páginas oficiales |
| --- | --- |
| 1. Permisos con scopes | [Scopes de OAuth2](https://fastapi.tiangolo.com/es/advanced/security/oauth2-scopes/) · [Dependencias avanzadas](https://fastapi.tiangolo.com/es/advanced/advanced-dependencies/) |
| 2. Respuestas personalizadas y streaming | [Response personalizado](https://fastapi.tiangolo.com/es/advanced/custom-response/) · [Transmitir datos](https://fastapi.tiangolo.com/es/advanced/stream-data/) · [JSON Lines](https://fastapi.tiangolo.com/es/tutorial/stream-json-lines/) · [Server-Sent Events](https://fastapi.tiangolo.com/es/tutorial/server-sent-events/) |
| 3. Tiempo real con WebSockets | [WebSockets](https://fastapi.tiangolo.com/es/advanced/websockets/) · [Probando WebSockets](https://fastapi.tiangolo.com/es/advanced/testing-websockets/) |
| 4. Sub aplicaciones | [Sub aplicaciones](https://fastapi.tiangolo.com/es/advanced/sub-applications/) · [Detrás de un proxy](https://fastapi.tiangolo.com/es/advanced/behind-a-proxy/) |
| 5. OpenAPI y clientes generados | [Generando SDKs](https://fastapi.tiangolo.com/es/advanced/generate-clients/) · [Config. avanzada de path operation](https://fastapi.tiangolo.com/es/advanced/path-operation-advanced-configuration/) · [Responses adicionales](https://fastapi.tiangolo.com/es/advanced/additional-responses/) |
| 6. Observabilidad | [OpenTelemetry](https://fastapi.tiangolo.com/es/advanced/opentelemetry/) · [Middleware avanzado](https://fastapi.tiangolo.com/es/advanced/middleware/) |

---

## Tema 1 · Permisos finos con scopes

Los roles de la fase 5 son gruesos. Los **scopes** son permisos concretos que viajan dentro del
token (`tareas:leer`, `tareas:escribir`, `admin`) y cada ruta declara cuáles exige.

```python
from typing import Annotated

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import OAuth2PasswordBearer, SecurityScopes

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
    scopes={                                   # aparecen como casillas en /docs → Authorize
        "tareas:leer": "Leer tus tareas",
        "tareas:escribir": "Crear y modificar tus tareas",
        "admin": "Administrar usuarios",
    },
)


def get_current_user(
    security_scopes: SecurityScopes,           # FastAPI rellena los scopes que exige la ruta
    token: Annotated[str, Depends(oauth2_scheme)],
) -> Usuario:
    autenticar = f'Bearer scope="{security_scopes.scope_str}"'
    datos = decodificar_token(token)           # tu función de la fase 5
    scopes_token: list[str] = datos.get("scopes", [])
    for scope in security_scopes.scopes:
        if scope not in scopes_token:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Falta el permiso {scope}",
                headers={"WWW-Authenticate": autenticar},
            )
    return obtener_usuario(datos["sub"])


@app.get("/tareas")
def listar(usuario: Annotated[Usuario, Security(get_current_user, scopes=["tareas:leer"])]):
    ...


@app.post("/tareas")
def crear(usuario: Annotated[Usuario, Security(get_current_user, scopes=["tareas:escribir"])]):
    ...
```

- `Security(...)` es como `Depends(...)` pero acepta `scopes`.
- Al iniciar sesión, `/token` incluye en el JWT los scopes que el usuario **pidió**
  (`form.scopes`) y **tiene permitidos**.
- (La documentación oficial usa 401 al faltar un scope; 403 es más preciso semánticamente.
  Elige uno y sé consistente).

---

## Tema 2 · Respuestas personalizadas y streaming

### Exportar CSV sin cargar todo en memoria

```python
import csv
import io
from collections.abc import Iterator

from fastapi.responses import StreamingResponse


def filas_csv(tareas: list[Tarea]) -> Iterator[str]:
    buffer = io.StringIO()
    escritor = csv.writer(buffer)               # el módulo csv escapa comas y comillas
    escritor.writerow(["id", "titulo", "estado"])
    for tarea in tareas:
        escritor.writerow([tarea.id, tarea.titulo, tarea.estado])
        yield buffer.getvalue()                 # envía lo acumulado
        buffer.seek(0)
        buffer.truncate(0)
    yield buffer.getvalue()


@app.get("/tareas/exportar")
def exportar(servicio: TareaServiceDep, usuario: UsuarioActual) -> StreamingResponse:
    tareas = servicio.listar_de(usuario.id)
    return StreamingResponse(
        filas_csv(tareas),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="tareas.csv"'},
    )
```

`StreamingResponse` envía la respuesta por partes a medida que el generador produce datos.

### Otras respuestas útiles

```python
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse


@app.get("/reporte", response_class=HTMLResponse)
def reporte() -> str:
    return "<h1>Reporte</h1><p>Generado por TaskFlow</p>"


@app.get("/logo")
def logo() -> FileResponse:
    return FileResponse("static/logo.png")


@app.get("/viejo")
def viejo() -> RedirectResponse:
    return RedirectResponse("/nuevo", status_code=308)
```

---

## Tema 3 · Tiempo real con WebSockets

HTTP es pregunta–respuesta. Un **WebSocket** es una conexión abierta en ambos sentidos: el
servidor puede avisar al cliente sin que pregunte.

```python
from fastapi import WebSocket, WebSocketDisconnect


class GestorConexiones:
    def __init__(self) -> None:
        self.activas: dict[int, list[WebSocket]] = {}   # usuario_id → sus conexiones

    async def conectar(self, usuario_id: int, ws: WebSocket) -> None:
        await ws.accept()
        self.activas.setdefault(usuario_id, []).append(ws)

    def desconectar(self, usuario_id: int, ws: WebSocket) -> None:
        self.activas.get(usuario_id, []).remove(ws)

    async def notificar(self, usuario_id: int, mensaje: dict) -> None:
        for ws in self.activas.get(usuario_id, []):
            await ws.send_json(mensaje)


gestor = GestorConexiones()


@app.websocket("/ws/notificaciones")
async def notificaciones(websocket: WebSocket, token: str):
    usuario = usuario_desde_token(token)        # en WebSockets el token suele ir en la query
    await gestor.conectar(usuario.id, websocket)
    try:
        while True:
            await websocket.receive_text()      # mantiene viva la conexión
    except WebSocketDisconnect:
        gestor.desconectar(usuario.id, websocket)
```

Para avisar cuando se completa una tarea, la ruta `PATCH` llama a
`await gestor.notificar(usuario.id, {"evento": "tarea_completada", "id": tarea.id})` (la ruta
debe ser `async def`). En una app con varios procesos se necesita un intermediario (Redis
pub/sub); para aprender basta en memoria.

Prueba:

```python
def test_websocket(client):
    with client.websocket_connect(f"/ws/notificaciones?token={token}") as ws:
        ...  # provoca el evento y luego:
        assert ws.receive_json()["evento"] == "tarea_completada"
```

---

## Tema 4 · Sub aplicaciones

```python
from fastapi import FastAPI

app = FastAPI(title="TaskFlow")
admin_app = FastAPI(title="TaskFlow Admin", dependencies=[Depends(requiere_admin)])


@admin_app.get("/usuarios")
def listar_usuarios() -> list[UsuarioPublico]:
    ...


app.mount("/admin", admin_app)   # todo lo de admin_app vive bajo /admin
```

Una sub aplicación montada es **independiente**: tiene su propia documentación en
`/admin/docs`, sus middlewares y sus dependencias globales. Útil para separar un panel interno o
una versión `v2` de la API.

---

## Tema 5 · OpenAPI y clientes generados

Tu API ya publica un contrato en `/openapi.json`. Con él se puede **generar** un cliente
tipado para el frontend. Primero, nombres de operación limpios:

```python
from fastapi.routing import APIRoute


def id_unico(route: APIRoute) -> str:
    return f"{route.tags[0]}-{route.name}"      # p. ej. "tareas-listar"


app = FastAPI(generate_unique_id_function=id_unico)
```

Después, en un proyecto frontend con Node:

```bash
npx @hey-api/openapi-ts -i http://localhost:8000/openapi.json -o src/cliente
```

Genera funciones y tipos TypeScript para cada ruta. Si cambias la API, regeneras y el
compilador te avisa de lo que se rompió.

Documentar respuestas de error ayuda a que el cliente generado las conozca:

```python
@router.get("/{tarea_id}", responses={404: {"model": ErrorRespuesta, "description": "No existe"}})
def obtener(tarea_id: int, servicio: TareaServiceDep) -> TareaRespuesta:
    ...
```

---

## Tema 6 · Observabilidad con OpenTelemetry

Las **trazas** muestran el recorrido de cada petición y cuánto tardó cada parte.

```bash
uv add opentelemetry-sdk opentelemetry-instrumentation-fastapi
```

```python
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

proveedor = TracerProvider()
proveedor.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))  # imprime en consola
trace.set_tracer_provider(proveedor)

FastAPIInstrumentor.instrument_app(app)      # una traza por petición, automáticamente

tracer = trace.get_tracer(__name__)


def completar(self, tarea_id: int) -> Tarea:
    with tracer.start_as_current_span("completar_tarea"):   # un tramo propio dentro de la traza
        ...
```

En producción el exportador de consola se cambia por uno que envía a Jaeger, Grafana Tempo o un
servicio en la nube, sin tocar el resto del código.

Consulta la documentación oficial de OpenTelemetry por si la instalación cambió.

---

## Para consulta puntual

[Recetas](https://fastapi.tiangolo.com/es/how-to/): GraphQL, migrar de Pydantic v1 a v2,
configurar Swagger UI, `APIRoute` personalizada, OpenAPI condicional, extender OpenAPI.
Otros temas avanzados: [límites del body](https://fastapi.tiangolo.com/es/advanced/request-body-limits/),
[Content-Type estricto](https://fastapi.tiangolo.com/es/advanced/strict-content-type/),
[plantillas](https://fastapi.tiangolo.com/es/advanced/templates/),
[WSGI](https://fastapi.tiangolo.com/es/advanced/wsgi/),
[webhooks](https://fastapi.tiangolo.com/es/advanced/openapi-webhooks/).

Siguiente paso: elige tus cuatro temas en `ejercicios.md`.
