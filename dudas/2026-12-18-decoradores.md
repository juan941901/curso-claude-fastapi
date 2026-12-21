# Duda · Decoradores: cómo recibe los parámetros la función interna

**Fase 0 · Día 3 · §3.2** — *"No entiendo muy bien cómo funcionan los decoradores: veo que hace una
función, luego usa `@wraps` y llama otra función, pero me pierdo en cómo recibe los parámetros esa
función para operar."*

## Respuesta corta

Al decorar, el nombre de tu función pasa a apuntar a la **envoltura**. Por eso, cuando llamas
`preparar_receta("arepas", 4, picante=True)`, quien recibe esos argumentos es `envoltura`:
`*args` los empaca en una tupla `('arepas', 4)`, `**kwargs` en un dict `{'picante': True}`, y
`funcion(*args, **kwargs)` los desempaca y se los reenvía tal cual a la función original.
`@wraps` no participa en eso: solo copia el nombre y la documentación.

## Explicación

Hay **dos momentos** distintos, y la confusión suele venir de mezclarlos:

1. **Al definir** (cuando Python lee `@anunciar` + `def preparar_receta`): se ejecuta
   `preparar_receta = anunciar(preparar_receta)`. `anunciar` recibe **la función** (no
   argumentos), crea `envoltura` sin ejecutarla, y la devuelve. Desde ahora el nombre
   `preparar_receta` apunta a `envoltura`.
2. **Al llamar** `preparar_receta("arepas", 4, picante=True)`: en realidad llamas a
   `envoltura("arepas", 4, picante=True)`. Ahí sí llegan los argumentos.
   - `def envoltura(*args, **kwargs)` = "acepto lo que sea": los posicionales van a `args`
     (tupla), los nombrados a `kwargs` (dict).
   - `funcion(*args, **kwargs)` = "reparte lo que recibí": desempaca la tupla y el dict.
     `funcion` es la original, que `envoltura` todavía "recuerda" porque se creó dentro de
     `anunciar` (eso se llama *closure*).
3. `@wraps(funcion)` es un detalle cosmético pero importante: sin él, `preparar_receta.__name__`
   diría `"envoltura"`. Herramientas como FastAPI leen esos datos de la función.

Analogía: el decorador es una **recepcionista** puesta delante de la oficina de la chef. Tú
crees que hablas con la chef, pero hablas con la recepcionista (`envoltura`). Ella recibe tu
pedido completo sin abrirlo (`*args, **kwargs`), hace algo antes (anotar, cronometrar…), pasa el
pedido intacto a la chef (`funcion(*args, **kwargs)`), y te devuelve el plato (`return`).
`@wraps` es el gafete con el nombre de la chef que lleva la recepcionista.

```
DEFINIR:   preparar_receta = anunciar(preparar_receta)
                                 │  recibe la función original
                                 └─► devuelve envoltura  (ahora el nombre apunta aquí)

LLAMAR:    preparar_receta("arepas", 4, picante=True)
              = envoltura("arepas", 4, picante=True)
                   args   = ("arepas", 4)        ← * empaca
                   kwargs = {"picante": True}    ← ** empaca
                   funcion(*args, **kwargs)      ← desempaca
                     = original("arepas", 4, picante=True)
                   return resultado  ──► vuelve a quien llamó
```

## Ejemplo comentado

`dudas/ejemplos/decoradores/1_paso_a_paso.py` (sigue los números):

```python
from collections.abc import Callable
from functools import wraps


def anunciar(funcion: Callable) -> Callable:
    print(f"[1] anunciar() recibe la FUNCIÓN: {funcion.__name__}")

    @wraps(funcion)
    def envoltura(*args, **kwargs):
        # args y kwargs son los argumentos que escribió quien llamó a preparar_receta(...)
        print(f"[3] envoltura recibe args={args} kwargs={kwargs}")
        resultado = funcion(*args, **kwargs)  # se los reenvía tal cual a la original
        print(f"[5] la original devolvió: {resultado!r}")
        return resultado

    print("[2] anunciar() devuelve envoltura (todavía NO la ejecuta)")
    return envoltura


@anunciar  # equivale a: preparar_receta = anunciar(preparar_receta)
def preparar_receta(plato: str, porciones: int, picante: bool = False) -> str:
    print(f"[4] preparar_receta corre con plato={plato!r}, porciones={porciones}, picante={picante}")
    extra = " picante" if picante else ""
    return f"{porciones} porciones de {plato}{extra}"


print("--- ya se decoró; ahora llamamos ---")
texto = preparar_receta("arepas", 4, picante=True)
print(f"[6] afuera recibimos: {texto!r}")
print(f"nombre visible gracias a @wraps: {preparar_receta.__name__}")
```

Salida real:

```
[1] anunciar() recibe la FUNCIÓN: preparar_receta
[2] anunciar() devuelve envoltura (todavía NO la ejecuta)
--- ya se decoró; ahora llamamos ---
[3] envoltura recibe args=('arepas', 4) kwargs={'picante': True}
[4] preparar_receta corre con plato='arepas', porciones=4, picante=True
[5] la original devolvió: '4 porciones de arepas picante'
[6] afuera recibimos: '4 porciones de arepas picante'
nombre visible gracias a @wraps: preparar_receta
```

Fíjate: `[1]` y `[2]` salen **antes** de llamar a nada; ocurren al decorar.

Otros dos ejemplos de apoyo:

- `2_sin_arroba.py`: lo mismo escrito sin `@`, para ver que el nombre ahora apunta a la envoltura:
  ```
  ¿Es la misma función? False
  ¿Qué hay ahora en el nombre? <function anunciar.<locals>.envoltura at 0x...>
  envoltura recibe args=('ajiaco',) kwargs={'porciones': 6}
  6 porciones de ajiaco
  ```
- `3_args_kwargs.py`: solo el empacar/desempacar, sin decoradores:
  ```
  args   = ('tamales', 8)
  kwargs = {'picante': True}
  destino recibió plato='tamales', porciones=8, picante=True
  ```

## Experiméntalo tú

**Experimento 1 · Quitar `@wraps`**
- *Cambia:* nada, ya está hecho en `exp1_sin_wraps.py` (la envoltura no usa `@wraps`).
- *Predice:* ¿sigue funcionando la llamada? ¿qué imprimirán `__name__` y `__doc__`?
- *Ejecuta:* `uv run python dudas/ejemplos/decoradores/exp1_sin_wraps.py`
- *Observa y explica:* compara el nombre con el de `1_paso_a_paso.py`.

**Experimento 2 · Una envoltura que no acepta argumentos (se rompe)**
- *Cambia:* en `exp2_envoltura_sin_parametros.py` la envoltura es `def envoltura():`.
- *Predice:* ¿qué error saldrá al llamar `preparar_receta("arepas", 4)`? ¿qué nombre de función
  aparecerá en el mensaje?
- *Ejecuta:* `uv run python dudas/ejemplos/decoradores/exp2_envoltura_sin_parametros.py`
- *Observa y explica:* lee la última línea del traceback. ¿Es realmente `preparar_receta` quien
  "no acepta argumentos"?

**Experimento 3 · Olvidar los asteriscos al reenviar**
- *Cambia:* en `exp3_sin_desempacar.py` la envoltura llama `funcion(args, kwargs)` sin `*`/`**`.
- *Predice:* ¿error o resultado? Si hay resultado, ¿cuál?
- *Ejecuta:* `uv run python dudas/ejemplos/decoradores/exp3_sin_desempacar.py`
- *Observa y explica:* ¿qué valor terminó en `plato` y cuál en `porciones`?

## Error común

- **Olvidar `return resultado` en la envoltura:** la función original sí corre, pero quien
  llama recibe `None`. Si un decorador te "pierde" el valor de retorno, busca ese `return`.
- **Pensar que `anunciar` recibe los argumentos:** el de afuera recibe **la función**; el de
  adentro (`envoltura`) recibe **los argumentos**.
- **Escribir `@anunciar()` con paréntesis** cuando el decorador no los espera: los paréntesis
  son para decoradores *con parámetros* de tres niveles, como `@ruta("/hola")` en la lección.

## Relación con el curso

- Fase 0, Día 3, §3.2 (`fases/fase-00-python-y-entorno/leccion.md`): el ejemplo `medir_tiempo`
  es exactamente este patrón; solo cambia lo que hace antes y después de llamar a `funcion`.
- El decorador `ruta("/hola")` de la misma sección tiene **un nivel más**: `ruta` recibe el
  camino y devuelve el decorador real (`registrar`), que recibe la función. Así funciona
  `@app.get("/hola")` en FastAPI (fase 1).
- Buenas prácticas: un decorador separa una preocupación transversal (medir, registrar,
  permisos) de la lógica de la función, lo que se alinea con la **responsabilidad única** (la S
  de SOLID): `preparar_receta` solo prepara la receta.

## Comprueba que lo entendiste

1. En `@anunciar def preparar_receta(...)`, ¿qué recibe `anunciar` y qué recibe `envoltura`?
2. Si llamas `preparar_receta("sopa", porciones=2)`, ¿qué valen `args` y `kwargs` dentro de la
   envoltura?
3. Si quitas `@wraps`, ¿deja de funcionar el decorador?

## Soluciones de los experimentos

1. Funciona igual (`listo: arepas`), pero `__name__` es `envoltura` y `__doc__` es `None`: el
   nombre `preparar_receta` apunta a la envoltura y nadie le copió los datos de la original.
2. `TypeError: preparar_receta() takes 0 positional arguments but 2 were given`. Quien no acepta
   argumentos es la **envoltura**; el mensaje dice `preparar_receta` porque `@wraps` le copió el
   nombre. Prueba de que lo que llamas es la envoltura.
3. No hay error, pero sale `{'picante': True} porciones de ('arepas', 4)`: la tupla entera cayó
   en `plato` y el dict en `porciones`. Es peor que un error porque pasa en silencio; los `*` y
   `**` al llamar son los que "reparten" cada valor en su parámetro.

## Respuestas de "Comprueba que lo entendiste"

1. `anunciar` recibe la función `preparar_receta`; `envoltura` recibe los argumentos de cada llamada.
2. `args = ('sopa',)` y `kwargs = {'porciones': 2}`.
3. No: sigue funcionando, pero la función pierde su nombre y documentación (`__name__`, `__doc__`).

## Para saber más

- Glosario de Python, *decorator*: https://docs.python.org/3/glossary.html#term-decorator
- `functools.wraps`: https://docs.python.org/3/library/functools.html#functools.wraps
- `*args` y `**kwargs` en el tutorial: https://docs.python.org/3/tutorial/controlflow.html#arbitrary-argument-lists
- Desempacar argumentos: https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists

---

## Seguimiento · ¿Por qué 3 valores llegan como una tupla de 2 y un diccionario de 1?

*"En mi entendimiento la función está enviando 3 valores, pero cuando los recibe resulta que los
2 primeros son una tupla y el siguiente un diccionario, ¿por qué pasa eso?"*

**Respuesta corta:** sí se envían 3 valores, pero Python los separa en dos grupos según **cómo
los escribiste al llamar**: los que van **sin nombre** (`"arepas"`, `4`) son *posicionales* y
`*args` los guarda en una tupla; los que van **con nombre** (`picante=True`) son *nombrados* y
`**kwargs` los guarda en un diccionario (el nombre es la clave). Cada valor llega a uno de los
dos, nunca se pierde ninguno.

```
preparar_receta( "arepas",   4,   picante=True )
                 └─ sin nombre ─┘  └─ con nombre ┘
                        │                │
                        ▼                ▼
          args = ("arepas", 4)   kwargs = {"picante": True}
```

¿Por qué una tupla y un diccionario?
- Los posicionales solo tienen **orden** (primero, segundo…) → una tupla guarda orden.
- Los nombrados tienen **nombre y valor** → un diccionario guarda pares clave: valor.

Analogía: es una caja con dos compartimentos. Lo que llega sin etiqueta va a la fila (tupla),
en orden de llegada; lo que llega con etiqueta va al casillero con ese nombre (dict).

`dudas/ejemplos/decoradores/4_posicional_vs_nombrado.py` — la misma función, llamada de
4 formas. Salida real:

```
A) mirar('arepas', 4, picante=True)  -> 2 sin nombre + 1 con nombre
  args   = ('arepas', 4)
  kwargs = {'picante': True}
B) mirar('arepas', 4, True)  -> los 3 sin nombre
  args   = ('arepas', 4, True)
  kwargs = {}
C) mirar(plato='arepas', porciones=4, picante=True)  -> los 3 con nombre
  args   = ()
  kwargs = {'plato': 'arepas', 'porciones': 4, 'picante': True}
D) mirar()  -> nada
  args   = ()
  kwargs = {}
```

`dudas/ejemplos/decoradores/5_paso_a_paso_args.py` — de parámetros normales a `*args` y
`**kwargs`. Salida real:

```
  paso 1 -> nombre='Ana', saludo='hola'
  paso 2 -> numeros=(1, 2, 3) (tipo tuple), suma=6
  paso 2 -> numeros=(10,) (tipo tuple), suma=10
  paso 3 -> datos={'nombre': 'Luna', 'especie': 'gato', 'edad': 3} (tipo dict)
```

**Por qué el decorador los usa:** la envoltura no sabe qué parámetros tendrá la función que
decore (puede ser `preparar_receta`, `sumar`, `ficha`…). `*args, **kwargs` significa "acepto
cualquier cosa, sea como sea que la escriban", y `funcion(*args, **kwargs)` lo devuelve en la
misma forma: los de la tupla otra vez sin nombre y los del dict otra vez con nombre. La original
recibe exactamente la llamada que escribiste.

**Experimento:** en `1_paso_a_paso.py` cambia la llamada a `preparar_receta("arepas", 4, True)`
y luego a `preparar_receta(plato="arepas", porciones=4, picante=True)`. Predice antes qué
imprimirá la línea `[3]` en cada caso. *(Solución: `args=('arepas', 4, True) kwargs={}` y
`args=() kwargs={'plato': 'arepas', 'porciones': 4, 'picante': True}`; la línea `[4]` es igual
en los tres casos, porque la original recibe lo mismo.)*

**Nota de nombres:** `args` y `kwargs` son solo convención. Lo que importa son `*` y `**`:
`*numeros` o `**datos` funcionan igual.

---

## Seguimiento 2 · ¿Para qué sirve? ¿No es más simple poner todo en una sola función?

*"¿Qué ventaja tiene encapsular funciones? Mirando el ejemplo, creo que haciendo la lógica en una
sola función sería más simple; no logro entender por qué es importante el uso de decoradores."*

**Respuesta corta:** con **una** función, tienes razón: el decorador sobra. Su valor aparece
cuando **muchas** funciones necesitan el mismo comportamiento extra (comprobar permisos, dejar
registro, medir, reintentar…). Sin decorador lo copias en cada una; con decorador lo escribes
**una vez** y lo aplicas con una línea (`@...`).

**Comparación (mismo resultado):**

`dudas/ejemplos/decoradores/6_sin_decorador.py` — 3 funciones, y cada una repite las mismas
3 líneas de "¿está abierta la cocina?" + "registro". Salida real:

```
[registro] preparar_receta('arepas')
plato listo: arepas
[registro] lavar_platos(12)
12 platos limpios
[registro] hacer_inventario()
inventario completo
```

`dudas/ejemplos/decoradores/7_con_decorador.py` — esas líneas viven solo en
`accion_de_cocina`; cada función hace solo su trabajo. Salida real:

```
[registro] preparar_receta('arepas',)
plato listo: arepas
[registro] lavar_platos(12,)
12 platos limpios
[registro] hacer_inventario()
inventario completo
error: La cocina está cerrada
```

(La coma de `('arepas',)` es porque se imprime la tupla `args` tal cual.)

**Ventajas concretas:**

1. **No repetir código (DRY):** con 3 funciones son 9 líneas repetidas; con 50 rutas de una API
   serían 150.
2. **Cambiar en un solo lugar:** si mañana el registro debe ir a un archivo, o la regla de
   "cocina abierta" cambia, editas el decorador y las 50 funciones lo heredan. Copiado a mano,
   tendrías que acordarte de las 50, y es fácil olvidar una.
3. **Cada función hace una sola cosa (la S de SOLID):** `lavar_platos` solo lava. Leerla y
   probarla es más fácil porque no está mezclada con permisos ni registros.
4. **Activar o quitar con una línea:** pones o borras `@accion_de_cocina` sin tocar el cuerpo.

**Cuándo NO usarlo:** si la lógica extra la necesita **una sola** función, ponla dentro y ya.
Un decorador para un único caso es complicar de más.

**Dónde lo vas a ver en el curso:** FastAPI usa decoradores todo el tiempo: `@app.get("/")`
registra tu función como ruta sin que tengas que escribir tú el código que escucha las
peticiones (fase 1). En la fase 4 verás `Depends`, que resuelve el mismo problema ("lógica
común para muchas rutas", p. ej. comprobar el usuario) de otra forma.

**Experimento:** en `7_con_decorador.py` cambia el `print` del decorador por
`print(f"[REGISTRO ✅] {funcion.__name__}")` y ejecuta. Luego intenta lo mismo en
`6_sin_decorador.py`. ¿Cuántas líneas tocaste en cada archivo?
*(Solución: 1 en el decorado; 3 en el otro, una por función.)*

---

## Seguimiento 3 · ¿El nombre `envoltura` es libre? ¿Siempre `*args, **kwargs`?

*"El nombre envoltura es algo genérico, ¿puedo colocar lo que quiera? Lo que sí se coloca es que
recibe `*args` y `**kwargs`, y ya manejo según lo que necesite y mando a la función que está
'heredando' parte de la lógica que está en envoltura?"*

**Casi todo correcto, con tres matices:**

1. **El nombre es libre** (en inglés se suele ver `wrapper`). La única condición: el `return` del
   decorador debe devolver ese mismo nombre.
2. **`*args, **kwargs` no es obligatorio, pero sí lo recomendable.** Con una firma fija
   (`def envoltura(plato)`) el decorador solo sirve para funciones con esos mismos parámetros.
3. **No es herencia.** La función original no "hereda" nada: la envoltura la **reemplaza** en
   su nombre y la **llama** por dentro. Es composición: una función envolviendo a otra. (La
   herencia es entre clases, `class Hija(Padre)`, y se ve en otras lecciones.)

Dentro de la envoltura puedes: hacer algo **antes** de llamar, hacer algo **después**, **cambiar
el resultado**, cambiar los argumentos, o incluso **no llamar** a la original (como el ejemplo
de la cocina cerrada).

`dudas/ejemplos/decoradores/8_nombre_y_firma.py` — salida real:

```
4 PORCIONES DE AREPAS
sirviendo ajiaco
...
TypeError: servir_varios() takes 1 positional argument but 2 were given
```

`en_mayusculas` usa una envoltura llamada `lo_que_yo_quiera` y cambia el resultado;
`solo_un_plato` tiene firma fija y falla con una función de 2 parámetros.

## Seguimiento 4 · ¿Un decorador es una capa que se ejecuta antes y después de la función?

*"Un decorador es la forma de agregar una capa de ejecución antes y después de otra función…
`en_mayusculas` actúa después de retornar el resultado, y `solo_un_plato` no ejecuta nada porque
no tiene lógica adicional."*

**Casi todo correcto.** Tres matices:

1. **Antes, después, ambos o ninguno.** La envoltura *puede* ejecutar código antes y/o después,
   pero no está obligada. Incluso puede no llamar a la original (por ejemplo, un decorador que
   compruebe permisos y la bloquee). Definición precisa: un decorador es una función que recibe
   una función y devuelve otra que **la reemplaza**.
2. **`en_mayusculas`:** correcto. Llama a la original, recibe `"4 porciones de arepas"` y,
   *después*, devuelve `resultado.upper()`.
3. **`solo_un_plato`:**
   - Con `servir` es cierto que no añade lógica. Pero sí "se ejecuta": al llamar `servir("ajiaco")`
     en realidad se llama a `envoltura("ajiaco")`, que reenvía la llamada a la original.
   - Con `servir_varios` **no es que no haga nada: falla.** `envoltura(plato)` solo acepta 1
     argumento, así que `servir_varios("ajiaco", 2)` lanza
     `TypeError: servir_varios() takes 1 positional argument but 2 were given`.
     La original nunca llega a ejecutarse. Ese es el objetivo del ejemplo: la firma de la
     envoltura limita qué se puede pasar; por eso se usa `*args, **kwargs`.
     (El mensaje dice `servir_varios` y no `envoltura` por `@wraps`.)

Además, hay **dos momentos** distintos (`ejemplos/decoradores/9_cuando_se_ejecuta.py`):

```
[decorador] envolviendo cocinar (una sola vez, al definirla)
--- empiezan las llamadas ---
  [envoltura] ANTES de llamar a la original
  [original] cocinando sancocho
  [envoltura] DESPUÉS de llamar a la original
sancocho listo
  [envoltura] ANTES de llamar a la original
  [original] cocinando bandeja paisa
  [envoltura] DESPUÉS de llamar a la original
bandeja paisa listo
```

- El cuerpo del **decorador** corre una sola vez, cuando Python lee `@anunciar def cocinar`.
- La **envoltura** corre en cada llamada.

## Seguimiento 5 · Retos: arreglar `solo_un_plato`, crear `con_napa` y apilar decoradores

**Reto 1 · Arreglar.** Hacer que `servir_varios("ajiaco", 2)` funcione sin tocar la función.
Solución de la persona: cambiar `envoltura(plato)` por `envoltura(*args, **kwargs)` y la llamada
por `funcion(*args, **kwargs)` → `sirviendo 2 de ajiaco`.
- ✅ Hacen falta los dos cambios: con solo el primero, `plato` ya no existiría.
- ⚠️ "Recibe los parámetros a través de una tupla" solo es cierto para los argumentos posicionales:
  `servir_varios(plato="ajiaco", porciones=2)` los recibe en `kwargs` (comprobado: funciona igual).

**Duda intermedia.** `@en_mayusculas, @propina` es un `SyntaxError`: se apila un decorador por
línea, y el más cercano a la función se aplica primero (`ejemplos/decoradores/10_apilar_decoradores.py`).

**Reto 2 · Crear y combinar.** `con_napa` añade un texto al resultado y se apila bajo `@en_mayusculas`:

```
SIRVIENDO AJIACOCON SU ÑAPITA
SIRVIENDO 2 DE AJIACOCON SU ÑAPITA
```

- ✅ `*args, **kwargs` + `@wraps`, y modifica el resultado *después* de llamar a la original.
- ✅ Orden: `con_napa` es la capa interna, así que la ñapita también pasa a mayúsculas.
- 🔧 Falta un espacio: `" con su ñapita"`.
- 🧪 Siguiente: invertir el orden de los decoradores y predecir si la ñapita sale en minúsculas.
