# Fase 9 · Ejercicios para entregar

Pide la revisión con: "revisa el ejercicio N de la fase 9".

---

## E1 · Docker y Compose

**Concepto evaluado:** imagen Docker optimizada y orquestación local con PostgreSQL.

**Enunciado.**

- `taskflow/Dockerfile` con capas ordenadas (dependencias antes que el código) y
  `.dockerignore`. El `requirements.txt` se genera con `uv export` (o usas uv dentro de la
  imagen); explica en `DESPLIEGUE.md` cuál elegiste.
- `taskflow/compose.yaml` con `api` y `db` (PostgreSQL), volumen persistente y `healthcheck`.
- Las migraciones se aplican al arrancar el contenedor.
- Ningún secreto escrito en `Dockerfile` ni en `compose.yaml` (se leen de `.env`).
- `DESPLIEGUE.md` con los comandos para levantar todo.

**Requisitos**

- [ ] `[bloqueante]` `docker compose up --build` levanta la API conectada a PostgreSQL.
- [ ] `[bloqueante]` No hay secretos en archivos versionados.
- [ ] La imagen no contiene `.venv`, `.env`, `.git` ni pruebas.
- [ ] Los datos persisten tras `docker compose down` y `up` (sin `-v`).
- [ ] La API espera a que la BD esté lista.

**Entrega:** proyecto `taskflow/`

---

## E2 · Configuración de producción

**Concepto evaluado:** configuración por entorno, salud, documentación condicional, workers.

**Enunciado.**

- `Settings` con `entorno`, `docs_habilitadas`, `nivel_log`; tres archivos de ejemplo:
  `.env.example` (desarrollo), `.env.test.example` y `.env.prod.example`.
- `GET /salud` que comprueba la base de datos y responde `degradado` si falla.
- Documentación desactivable por configuración.
- Logging configurado según `nivel_log`.
- Arranque con varios workers en el contenedor de producción (o justificación en
  `DESPLIEGUE.md` si tu plataforma escala por contenedores).
- Prueba automatizada de `/salud` y de que `/docs` responde 404 con `docs_habilitadas=false`.

**Requisitos**

- [ ] `[bloqueante]` Cambiar de entorno no requiere tocar código.
- [ ] `[bloqueante]` `/salud` refleja el estado real de la BD.
- [ ] Prueba de documentación desactivada.
- [ ] `DESPLIEGUE.md` explica la decisión sobre workers.

**Entrega:** proyecto `taskflow/`

---

## E3 · Despliegue público

**Concepto evaluado:** llevar la API a producción.

**Enunciado.**

- Despliega TaskFlow en un proveedor (FastAPI Cloud, Render, Railway, Fly.io o un VPS) con
  PostgreSQL.
- Completa en `DESPLIEGUE.md`: URL pública, proveedor, variables configuradas (solo nombres,
  nunca valores), cómo se redepliega y el checklist de producción de la lección marcado.
- Commit y `git tag fase-09` (y si quieres, `v1.0.0`).

**Requisitos**

- [ ] `[bloqueante]` `https://<tu-url>/salud` responde `{"estado": "ok", ...}`.
- [ ] `[bloqueante]` Se puede registrar un usuario, iniciar sesión y crear una tarea en la URL
      pública.
- [ ] El redespliegue está documentado y no depende de pasos manuales en el servidor.
- [ ] Checklist de producción completo.
- [ ] Tag `fase-09`.

**Entrega:** proyecto `taskflow/` + `DESPLIEGUE.md`
