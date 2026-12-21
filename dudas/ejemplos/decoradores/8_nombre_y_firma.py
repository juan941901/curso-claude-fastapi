# 1) El nombre de la función interna es libre.  2) *args/**kwargs no es obligatorio, pero sí lo más útil.
from collections.abc import Callable
from functools import wraps


def en_mayusculas(funcion: Callable) -> Callable:
    @wraps(funcion)
    def lo_que_yo_quiera(*args, **kwargs):  # nombre libre...
        resultado = funcion(*args, **kwargs)
        return resultado.upper()             # la envoltura puede cambiar el resultado

    return lo_que_yo_quiera                   # ...pero aquí debe ir EL MISMO nombre


def solo_un_plato(funcion: Callable) -> Callable:
    @wraps(funcion)
    def envoltura(*args, **kwargs):                    
        return funcion(*args, **kwargs)

    return envoltura

def con_napa(funcion: Callable) -> Callable:
    @wraps(funcion)
    def wrapper(*args, **kwargs):                    
        resultado = funcion(*args, **kwargs)
        return resultado + "con su ñapita"
    return wrapper


@en_mayusculas
def preparar_receta(plato: str, porciones: int) -> str:
    return f"{porciones} porciones de {plato}"

@en_mayusculas
@con_napa
def servir(plato: str) -> str:
    return f"sirviendo {plato}"

@en_mayusculas
@con_napa
def servir_varios(plato: str, porciones: int) -> str:
    return f"sirviendo {porciones} de {plato}"


print(preparar_receta("arepas", 4))
print(servir("ajiaco"))
print(servir_varios("ajiaco", 2))  
