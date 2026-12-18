from collections.abc import Callable


def anunciar(funcion: Callable) -> Callable:
    # sin @wraps(funcion)
    def envoltura(*args, **kwargs):
        return funcion(*args, **kwargs)

    return envoltura


@anunciar
def preparar_receta(plato: str) -> str:
    """Prepara un plato."""
    return f"listo: {plato}"


print(preparar_receta("arepas"))
print("__name__:", preparar_receta.__name__)
print("__doc__:", preparar_receta.__doc__)
