from collections.abc import Callable
from functools import wraps


def anunciar(funcion: Callable) -> Callable:
    @wraps(funcion)
    def envoltura():  # ¡no acepta argumentos!
        return funcion()

    return envoltura


@anunciar
def preparar_receta(plato: str, porciones: int) -> str:
    return f"{porciones} porciones de {plato}"


print(preparar_receta("arepas", 4))
