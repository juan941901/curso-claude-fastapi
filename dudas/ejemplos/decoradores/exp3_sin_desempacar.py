from collections.abc import Callable
from functools import wraps


def anunciar(funcion: Callable) -> Callable:
    @wraps(funcion)
    def envoltura(*args, **kwargs):
        return funcion(args, kwargs)  # sin * ni **: pasa la tupla y el dict como 2 argumentos

    return envoltura


@anunciar
def preparar_receta(plato: str, porciones: int, picante: bool = False) -> str:
    return f"{porciones} porciones de {plato}"


print(preparar_receta("arepas", 4, picante=True))
