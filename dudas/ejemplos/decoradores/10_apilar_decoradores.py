from collections.abc import Callable
from functools import wraps


def en_mayusculas(funcion: Callable) -> Callable:
    @wraps(funcion)
    def envoltura(*args, **kwargs):
        return funcion(*args, **kwargs).upper()
    return envoltura


def con_signos(funcion: Callable) -> Callable:
    @wraps(funcion)
    def envoltura(*args, **kwargs):
        return "¡" + funcion(*args, **kwargs) + "!"
    return envoltura


@en_mayusculas   # se aplica de SEGUNDA (capa de afuera)
@con_signos      # se aplica PRIMERO (capa más cercana a la función)
def saludar(nombre: str) -> str:
    return f"hola {nombre}"


@con_signos
def despedir(nombre: str) -> str:   # con un solo decorador
    return f"chao {nombre}"


print(saludar("ana"))
print(despedir("ana"))
