# Fase 5 · Ejercicios para entregar

Pide la revisión con: "revisa el ejercicio N de la fase 5".

---

## E1 · Módulo de seguridad

**Concepto evaluado:** hashing de contraseñas, creación y validación de JWT, excepciones propias.

**Enunciado.** `seguridad.py`, sin FastAPI, con:

- `hashear_password(password: str) -> str` y `verificar_password(password: str, hash_: str) -> bool`
- `crear_token(sujeto: str, datos_extra: dict[str, str] | None = None, expira_en: timedelta | None = None) -> str`
- `decodificar_token(token: str) -> dict` que lanza `TokenExpirado` si venció y
  `TokenInvalido` en cualquier otro problema (pista: `jwt.exceptions.ExpiredSignatureError` es
  una subclase de `InvalidTokenError`; captúrala primero).
- La clave y el algoritmo salen de variables de entorno (`SECRET_KEY`, `JWT_ALGORITHM`), con un
  valor por defecto solo para desarrollo.

Y `demo.py` que, con `assert`, demuestre: la verificación correcta e incorrecta; que un token
válido se decodifica; que uno vencido lanza `TokenExpirado`; y que uno manipulado (cambia un
carácter) lanza `TokenInvalido`.

**Requisitos**

- [ ] `[bloqueante]` Se usa un algoritmo de hash seguro (`pwdlib` con Argon2), nunca texto plano
      ni `hashlib.md5/sha256` sin sal.
- [ ] `[bloqueante]` Distingue token vencido de token inválido.
- [ ] El token incluye `exp` y `sub`.
- [ ] `demo.py` pasa todos sus `assert`.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-05/ejercicio-01/` (`seguridad.py`, `demo.py`)

---

## E2 · Mini API con roles

**Concepto evaluado:** `OAuth2PasswordBearer`, `get_current_user`, autorización por rol.

**Enunciado.** Usando tu módulo del E1:

- Usuarios en memoria con roles `lector`, `editor` y `admin`.
- `POST /token` (formulario OAuth2) → `Token`.
- `GET /articulos` → cualquier usuario autenticado.
- `POST /articulos` → `editor` o `admin`.
- `DELETE /articulos/{id}` → solo `admin`.
- Una dependencia reutilizable `requiere_rol(*roles: str)` que **devuelva** una dependencia
  (pista: una función que define y retorna otra función).

**Requisitos**

- [ ] `[bloqueante]` Sin token → 401 con header `WWW-Authenticate: Bearer`.
- [ ] `[bloqueante]` Con token pero sin rol → 403.
- [ ] `requiere_rol` es una sola función reutilizada en las tres rutas protegidas por rol.
- [ ] El login no revela si falló el usuario o la contraseña.
- [ ] Las respuestas nunca incluyen el hash.
- [ ] Type hints y `ruff check` sin errores.

**Entrega:** `entregas/fase-05/ejercicio-02/`

---

## E3 · TaskFlow: usuarios y JWT

**Concepto evaluado:** autenticación integrada en una arquitectura por capas.

**Enunciado.**

1. `taskflow/app/core/security.py` con hashing y JWT.
2. Usuarios: esquemas `UsuarioCrear`, `UsuarioPublico`; repositorio + servicio de usuarios
   (mismo patrón de la fase 4).
3. `POST /usuarios` (registro, 201; email único → 409) y `POST /token` (login).
4. `get_current_user` en `dependencies.py` y alias `UsuarioActual`.
5. Todas las rutas de tareas requieren usuario; cada tarea guarda su `propietario_id`.
6. Un usuario solo ve, edita y borra sus tareas (las ajenas → 404). Esta regla vive en
   `TareaService`.
7. `SECRET_KEY` desde variable de entorno; añade `.env.example` con las variables necesarias.
8. Commit y `git tag fase-05`.

**Requisitos**

- [ ] `[bloqueante]` Sin token, ninguna ruta de tareas devuelve datos.
- [ ] `[bloqueante]` Un usuario no puede acceder a tareas de otro.
- [ ] La regla de propiedad está en el servicio, no en las rutas.
- [ ] Contraseñas con hash; nunca salen en respuestas.
- [ ] `.env.example` existe y `.env` está ignorado.
- [ ] Type hints, `ruff check` sin errores y tag `fase-05`.

**Entrega:** proyecto `taskflow/`
