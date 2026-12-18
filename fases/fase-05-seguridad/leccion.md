# Fase 5 · Seguridad: OAuth2, contraseñas con hash y JWT

**Días 21–23 · Semana 5**

Al terminar sabrás registrar usuarios guardando sus contraseñas de forma segura, emitir tokens
**JWT** al iniciar sesión y proteger rutas con una dependencia `get_current_user`.

Lecturas oficiales:
[Seguridad](https://fastapi.tiangolo.com/es/tutorial/security/) ·
[Primeros pasos](https://fastapi.tiangolo.com/es/tutorial/security/first-steps/) ·
[Obtener usuario actual](https://fastapi.tiangolo.com/es/tutorial/security/get-current-user/) ·
[OAuth2 simple](https://fastapi.tiangolo.com/es/tutorial/security/simple-oauth2/) ·
[OAuth2 con JWT](https://fastapi.tiangolo.com/es/tutorial/security/oauth2-jwt/)

Instala las librerías que usa la documentación oficial (en la carpeta del curso, y también
dentro de `taskflow/` cuando llegues al ejercicio 3):

```bash
uv add pyjwt "pwdlib[argon2]"
```

---

## Día 21 · Conceptos y contraseñas

### 21.1 El flujo completo

```text
1. Cliente → POST /token (usuario + contraseña, como formulario)
2. Servidor verifica la contraseña contra el hash guardado
3. Servidor ← responde {"access_token": "<JWT>", "token_type": "bearer"}
4. Cliente → GET /tareas  con header  Authorization: Bearer <JWT>
5. Servidor decodifica el JWT, sabe quién es el usuario y responde
```

- **Autenticación**: ¿quién eres? (falla → **401 Unauthorized**)
- **Autorización**: ¿puedes hacer esto? (falla → **403 Forbidden**)

### 21.2 Nunca guardes contraseñas

Se guarda un **hash**: una transformación de un solo sentido. Para verificar, se vuelve a
calcular y se compara. Argon2 es un algoritmo diseñado para ser lento a propósito, lo que hace
muy costosos los ataques por fuerza bruta.

```python
# practica/fase-05/seguridad.py
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()   # Argon2 con parámetros recomendados


def hashear(password: str) -> str:
    return password_hash.hash(password)


def verificar(password: str, hash_guardado: str) -> bool:
    return password_hash.verify(password, hash_guardado)


if __name__ == "__main__":   # solo se ejecuta al correr este archivo, no al importarlo
    h = hashear("mi-clave-segura")
    print(h)                                # $argon2id$v=19$m=...  (distinto cada vez: lleva "sal")
    print(verificar("mi-clave-segura", h))  # True
    print(verificar("otra", h))             # False
```

---

## Día 22 · Tokens JWT

Un **JWT** es un texto con tres partes separadas por puntos: cabecera, datos (*payload*) y
firma. Los datos **no están cifrados** (cualquiera puede leerlos en https://jwt.io); lo que
garantiza la firma es que **nadie los modificó** sin conocer la clave secreta. Por eso nunca
metas datos sensibles en el payload.

```python
# practica/fase-05/tokens.py
import os
from datetime import UTC, datetime, timedelta

import jwt
from jwt.exceptions import InvalidTokenError

SECRET_KEY = os.getenv("SECRET_KEY", "solo-para-desarrollo-cambiar-por-una-clave-larga")  # ≥ 32 caracteres
ALGORITHM = "HS256"
MINUTOS_EXPIRACION = 30


def crear_token(sujeto: str, expira_en: timedelta | None = None) -> str:
    expira = datetime.now(UTC) + (expira_en or timedelta(minutes=MINUTOS_EXPIRACION))
    datos = {"sub": sujeto, "exp": expira}     # "sub" = a quién pertenece; "exp" = vencimiento
    return jwt.encode(datos, SECRET_KEY, algorithm=ALGORITHM)


class TokenInvalido(Exception):
    pass


def leer_sujeto(token: str) -> str:
    try:
        datos = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])   # valida firma y "exp"
    except InvalidTokenError as error:      # firma mala, token vencido, formato roto…
        raise TokenInvalido(str(error)) from error
    sujeto = datos.get("sub")
    if not isinstance(sujeto, str):
        raise TokenInvalido("El token no tiene 'sub'")
    return sujeto


if __name__ == "__main__":
    token = crear_token("ana")
    print(leer_sujeto(token))                          # ana
    vencido = crear_token("ana", timedelta(seconds=-1))
    try:
        leer_sujeto(vencido)
    except TokenInvalido as e:
        print("rechazado:", e)                          # Signature has expired
```

Genera una clave secreta seria con: `python -c "import secrets; print(secrets.token_hex(32))"`.

---

## Día 23 · Proteger la API

```python
# practica/fase-05/main.py
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

from seguridad import hashear, verificar
from tokens import TokenInvalido, crear_token, leer_sujeto

app = FastAPI(title="API segura")

# Le dice a FastAPI: el token llega en "Authorization: Bearer ..." y se obtiene en /token.
# Además activa el botón "Authorize" en /docs.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


class Usuario(BaseModel):
    nombre: str
    rol: str = "usuario"


class UsuarioEnBD(Usuario):
    password_hash: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


USUARIOS: dict[str, UsuarioEnBD] = {
    "ana": UsuarioEnBD(nombre="ana", rol="admin", password_hash=hashear("clave-ana")),
    "luis": UsuarioEnBD(nombre="luis", password_hash=hashear("clave-luis")),
}

CREDENCIALES_INVALIDAS = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="No se pudo validar la identidad",
    headers={"WWW-Authenticate": "Bearer"},   # lo exige el estándar para 401 con Bearer
)


@app.post("/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> Token:
    # OAuth2PasswordRequestForm lee "username" y "password" de un FORMULARIO (no JSON)
    usuario = USUARIOS.get(form.username)
    if usuario is None or not verificar(form.password, usuario.password_hash):
        # Mismo mensaje para usuario inexistente y contraseña mala: no des pistas a un atacante
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    return Token(access_token=crear_token(usuario.nombre))


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> Usuario:
    try:
        nombre = leer_sujeto(token)
    except TokenInvalido:
        raise CREDENCIALES_INVALIDAS from None
    usuario = USUARIOS.get(nombre)
    if usuario is None:
        raise CREDENCIALES_INVALIDAS
    return Usuario(nombre=usuario.nombre, rol=usuario.rol)   # sin el hash


UsuarioActual = Annotated[Usuario, Depends(get_current_user)]


def requiere_admin(usuario: UsuarioActual) -> Usuario:
    if usuario.rol != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Solo administradores")
    return usuario


@app.get("/yo")
def quien_soy(usuario: UsuarioActual) -> Usuario:
    return usuario


@app.get("/admin/estadisticas")
def estadisticas(admin: Annotated[Usuario, Depends(requiere_admin)]) -> dict[str, int]:
    return {"usuarios": len(USUARIOS)}
```

Pruébalo en `/docs`: pulsa **Authorize**, entra como `luis` / `clave-luis`, llama a `/yo`
(200) y a `/admin/estadisticas` (403). Luego entra como `ana`.

### Datos de cada usuario

En TaskFlow cada tarea tendrá un `propietario`. La regla se aplica **en el servicio**:

```python
def obtener_tarea(self, tarea_id: int, usuario: str) -> Tarea:
    tarea = self.repo.obtener(tarea_id)
    if tarea is None or tarea.propietario != usuario:
        raise TareaNoEncontrada(tarea_id)   # 404: no revelamos que existe una tarea ajena
    return tarea
```

Devolver 404 en vez de 403 para recursos ajenos evita confirmar que existen.

### Buenas prácticas de la fase

- Contraseñas solo como hash (Argon2 con `pwdlib`).
- La clave secreta en una variable de entorno, nunca en el repositorio.
- Tokens con expiración corta (15–60 minutos).
- 401 para identidad inválida, 403 para falta de permisos.
- Autenticación en su propio módulo (`core/security.py`) y aplicada por dependencias.
- No metas datos sensibles en el payload del JWT.

Siguiente paso: resuelve `ejercicios.md`.
