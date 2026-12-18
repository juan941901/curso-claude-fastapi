# Lo mismo que 6_sin_decorador.py, pero la lógica común vive en UN solo lugar.
from collections.abc import Callable
from functools import wraps

cocina_abierta = True


def accion_de_cocina(funcion: Callable) -> Callable:
    @wraps(funcion)
    def envoltura(*args, **kwargs):
        if not cocina_abierta:
            raise RuntimeError("La cocina está cerrada")
        print(f"[registro] {funcion.__name__}{args}")
        return funcion(*args, **kwargs)

    return envoltura


@accion_de_cocina
def preparar_receta(plato: str) -> str:
    return f"plato listo: {plato}"       # solo su trabajo


@accion_de_cocina
def lavar_platos(cantidad: int) -> str:
    return f"{cantidad} platos limpios"  # solo su trabajo


@accion_de_cocina
def hacer_inventario() -> str:
    return "inventario completo"         # solo su trabajo


print(preparar_receta("arepas"))
print(lavar_platos(12))
print(hacer_inventario())

cocina_abierta = False  # ¿y si cierra? las 3 lo respetan sin tocarlas
try:
    lavar_platos(3)
except RuntimeError as error:
    print(f"error: {error}")
