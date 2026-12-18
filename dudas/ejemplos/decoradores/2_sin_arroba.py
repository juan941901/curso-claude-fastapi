# Lo mismo que 1_paso_a_paso.py pero SIN la @: así se ve qué hace Python por debajo.
from collections.abc import Callable


def anunciar(funcion: Callable) -> Callable:
    def envoltura(*args, **kwargs):
        print(f"envoltura recibe args={args} kwargs={kwargs}")
        return funcion(*args, **kwargs)

    return envoltura


def preparar_receta(plato: str, porciones: int) -> str:
    return f"{porciones} porciones de {plato}"


original = preparar_receta
preparar_receta = anunciar(preparar_receta)  # esto es lo que hace la @

print("¿Es la misma función?", preparar_receta is original)  # False
print("¿Qué hay ahora en el nombre?", preparar_receta)        # la envoltura
print(preparar_receta("ajiaco", porciones=6))                 # llamas a envoltura
