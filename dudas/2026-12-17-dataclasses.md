# Duda · Dataclasses y el decorador `@dataclass`

**Fase 0 · Día 3 · §3.1** — *"No entiendo muy bien qué es lo de Dataclasses, o cómo funciona ese decorador `@dataclass`."*

## Respuesta corta

Una dataclass es una clase normal pensada para **guardar datos**. El decorador `@dataclass` lee los
atributos con type hints que escribes en la clase y **le genera automáticamente** los métodos
aburridos que tendrías que escribir a mano: `__init__`, `__repr__` y `__eq__`.

## Explicación

1. Cuando una clase solo guarda datos (una película, una tarea…), a mano tienes que escribir:
   - `__init__`: recibir los valores y guardarlos en `self` (cada atributo se repite 3 veces).
   - `__repr__`: cómo se ve al hacer `print()`; si no, sale `<__main__.Pelicula object at 0x...>`.
   - `__eq__`: qué significa `==`; si no, dos objetos con los mismos datos son "distintos".
2. `@dataclass` es un **decorador**: una función que recibe la clase, la modifica y la devuelve.
   `@dataclass` encima de `class Pelicula` equivale a `Pelicula = dataclass(Pelicula)`.
3. Para saber qué generar, mira las **anotaciones** (`titulo: str`). Cada una se convierte en un
   parámetro del `__init__`, en el mismo orden. Si tiene `= valor`, es opcional.
4. Los type hints **no se validan**: `Pelicula(titulo=123)` funciona. Validar es lo que añade
   Pydantic (fase 1–2).

Analogía: es como un formulario con plantilla. Tú solo dices qué casillas tiene; la imprenta
(`@dataclass`) fabrica el formulario completo.

```
class Pelicula:              @dataclass                 class Pelicula:
    titulo: str      ───►    (lee las anotaciones) ───►     titulo, anio, vista
    anio: int                                               + __init__(titulo, anio, vista=False)
    vista: bool = False                                     + __repr__  + __eq__
```

## Ejemplo comentado

- `ejemplos/dataclasses/1_sin_dataclass.py` — la clase escrita a mano (20 líneas).
- `ejemplos/dataclasses/2_con_dataclass.py` — lo mismo con `@dataclass` (4 líneas) y la forma sin `@`.
- `ejemplos/dataclasses/3_lista_por_defecto.py` — `field(default_factory=list)`.
- `ejemplos/dataclasses/4_no_valida_tipos.py` — los tipos no se comprueban.

Salida real de `uv run python dudas/ejemplos/dataclasses/2_con_dataclass.py`:

```
Pelicula(titulo='Coco', anio=2017, vista=False)
True
(self, titulo: str, anio: int, vista: bool = False) -> None
Serie(nombre='Dark', temporadas=3)
```

Salida de `3_lista_por_defecto.py`:

```
Mascota(nombre='Luna', vacunas=['rabia'])
Mascota(nombre='Toby', vacunas=[])
False
```

Salida de `4_no_valida_tipos.py`:

```
Pelicula(titulo=123, anio='dos mil')
<class 'str'>
```

## Experiméntalo tú

1. **Quita el decorador.** *Cambia:* nada, ya está preparado en `exp1_quitar_decorador.py`
   (es el ejemplo 2 sin `@dataclass`). *Predice:* ¿qué pasa al crear `Pelicula("Coco", 2017)`?
   *Ejecuta:* `uv run python dudas/ejemplos/dataclasses/exp1_quitar_decorador.py`.
   *Observa:* el tipo de error y qué método "falta".
2. **Lista con `= []`.** *Predice:* ¿las mascotas compartirán la lista, o pasará otra cosa?
   *Ejecuta:* `uv run python dudas/ejemplos/dataclasses/exp2_lista_mutable.py`.
   *Observa:* la última línea del error y qué te sugiere usar.
3. **Orden de los campos.** *Predice:* ¿se puede poner un campo obligatorio después de uno con
   valor por defecto? *Ejecuta:* `uv run python dudas/ejemplos/dataclasses/exp3_orden_campos.py`.
   *Observa:* en qué momento falla (¿al crear el objeto o al definir la clase?).

## Error común

- Usar `= []` (o `{}`, `set()`) como valor por defecto. En una dataclass Python lo **prohíbe**
  con `ValueError: mutable default <class 'list'> ... use default_factory`. Solución:
  `field(default_factory=list)`.
- Creer que los type hints validan: `@dataclass` no convierte `"2017"` en `2017`.

## Relación con el curso

- Lección Fase 0, §3.1; ejercicio E1 de la fase 0 (`Tarea` con `field(default_factory=list)`).
- Fase 1 (§ modelos) y fase 2: los modelos de Pydantic se escriben casi igual, pero **validan y
  convierten**. Es el mismo principio de "declara los datos y deja que la herramienta genere el resto".
- Buena práctica: menos código repetido = menos errores (DRY).

## Comprueba que lo entendiste

1. ¿Qué tres métodos genera `@dataclass` por defecto?
2. ¿A qué es equivalente escribir `@dataclass` encima de una clase?
3. ¿Qué imprime `Pelicula(titulo=5, anio="x")` con una dataclass: un error o el objeto?

## Soluciones de los experimentos

1. `TypeError: Pelicula() takes no arguments`. Sin el decorador nadie escribió el `__init__`,
   así que la clase usa el de `object`, que no acepta argumentos. Las anotaciones solas no hacen nada.
2. `ValueError: mutable default <class 'list'> for field vacunas is not allowed: use default_factory`.
   La dataclass detecta el error clásico y no te deja cometerlo. (En una clase normal o en el
   valor por defecto de una función sí se compartiría la lista en silencio.)
3. `TypeError: non-default argument 'anio' follows default argument 'vista'`. Falla al **definir**
   la clase, porque el `__init__` generado sería `(titulo, vista=False, anio)`, que en Python no
   es válido: los parámetros opcionales van al final.

## Respuestas de "Comprueba que lo entendiste"

1. `__init__`, `__repr__` y `__eq__`.
2. A `Pelicula = dataclass(Pelicula)`.
3. El objeto: `Pelicula(titulo=5, anio='x')`. No valida tipos.

## Para saber más

- https://docs.python.org/3/library/dataclasses.html
- https://docs.python.org/3/glossary.html#term-decorator
