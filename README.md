# Curso FastAPI con buenas prácticas y SOLID

Ruta de 10 fases en **8 semanas (40 días de 3 horas, 5 días por semana)**, basada en la sección
[Aprender](https://fastapi.tiangolo.com/es/learn/) de la documentación oficial de FastAPI.

Plan completo (documento): https://claude.ai/artifact/9pt8gBkXyxg7sDcdPfc3ML

## Estructura de la carpeta

```text
curso-claude-fastapi/
├── README.md              ← estás aquí
├── progreso.md            ← estado de cada ejercicio (lo actualiza la revisión)
├── fases/
│   ├── fase-00-python-y-entorno/
│   │   ├── leccion.md     ← teoría + código para escribir, explicado paso a paso
│   │   └── ejercicios.md  ← ejercicios para entregar, con criterios de aprobación
│   ├── fase-01-primeros-pasos/
│   └── ... hasta fase-09-despliegue/
├── practica/              ← aquí escribes el código de las lecciones (no se revisa)
├── entregas/              ← aquí van tus soluciones a los ejercicios
│   └── fase-00/ejercicio-01/ ...
├── taskflow/              ← el proyecto que crece fase a fase (se crea en la fase 0)
├── revisiones/            ← informes de revisión y planes de mejora
└── dudas/                 ← dudas resueltas, con ejemplos para ejecutar
```

## Cómo estudiar cada día (3 horas)

| Bloque | Tiempo | Qué haces |
| --- | --- | --- |
| 1. Lectura | 45 min | Lee la parte del día en `leccion.md` y las páginas oficiales que enlaza |
| 2. Código guiado | 1 h 45 min | Escribe a mano (sin copiar y pegar) el código de la lección en `practica/fase-XX/`, ejecútalo y rómpelo a propósito para ver qué pasa. Después resuelve los ejercicios del día |
| 3. Cierre | 30 min | Pruebas, `uv run ruff check .`, commit en git y un resumen de 5 líneas de lo aprendido |

> Escribir el código a mano es parte del aprendizaje: obliga a leer cada línea.

## Cómo entregar un ejercicio

1. Lee el enunciado en `fases/fase-XX-.../ejercicios.md`.
2. Pon tu solución en la ruta que indica el apartado **Entrega** (normalmente
   `entregas/fase-XX/ejercicio-YY/` o el proyecto `taskflow/`).
3. Si el ejercicio pide respuestas escritas, créalas en `RESPUESTAS.md` dentro de la misma carpeta.
4. Pide la revisión a Claude, por ejemplo: **"revisa el ejercicio 2 de la fase 1"**.

## Qué hace la revisión

La skill de revisión:

1. Lee el enunciado y sus criterios.
2. Lee y ejecuta tu código (lint, pruebas y peticiones de prueba).
3. Califica sobre 100 con esta rúbrica:

| Criterio | Puntos |
| --- | --- |
| Funciona según el enunciado | 40 |
| Demuestra el concepto de la lección | 30 |
| Buenas prácticas y SOLID | 20 |
| Estilo, tipos y legibilidad | 10 |

4. **Aprobado** si sacas 70 o más y cumples todos los requisitos marcados como `[bloqueante]`.
5. Guarda el informe en `revisiones/fase-XX/`.
6. Si no apruebas, genera un **plan de mejora** con los conceptos a repasar y una
   **tarea de refuerzo nueva** en `entregas/fase-XX/refuerzo-YY-N/ENUNCIADO.md`.
   Al aprobar el refuerzo vuelves a entregar el ejercicio original.
7. Actualiza `progreso.md`.

## Cuando tengas una duda

Escríbela tal cual, por ejemplo: **"tengo una duda: ¿por qué `Depends` y no crear el objeto en la
ruta?"**. La skill de dudas te da una respuesta corta, la explicación, un ejemplo ya probado y
experimentos para comprobarlo tú mismo. Todo queda guardado en `dudas/` para repasarlo.

## Requisitos de software

- [uv](https://docs.astral.sh/uv/getting-started/installation/), el gestor de proyectos que
  recomienda la documentación de FastAPI. Instala también Python si no lo tienes
  (el curso usa Python 3.15: `uv python install 3.15`). La instalación paso a paso está en el día 1 de la fase 0.
- Git (https://git-scm.com/)
- VS Code con las extensiones Python, Pylance y Ruff. Selecciona como intérprete el de `.venv`
  (Ctrl+Shift+P → "Python: Select Interpreter").

Todos los comandos del curso se ejecutan con `uv run` (por ejemplo `uv run fastapi dev ...`).
Para instalar un paquete se usa `uv add paquete`, no `pip install`.
