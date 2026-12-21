# ¿Cuándo se ejecuta el decorador y cuándo la envoltura?
from collections.abc import Callable
from functools import wraps


def anunciar(funcion: Callable) -> Callable:
    print(f"[decorador] envolviendo {funcion.__name__} (una sola vez, al definirla)")

    @wraps(funcion)
    def envoltura(*args, **kwargs):
        print("  [envoltura] ANTES de llamar a la original")
        resultado = funcion(*args, **kwargs)
        print("  [envoltura] DESPUÉS de llamar a la original")
        return resultado

    return envoltura


@anunciar
def cocinar(plato: str) -> str:
    print(f"  [original] cocinando {plato}")
    return f"{plato} listo"


print("--- empiezan las llamadas ---")
print(cocinar("sancocho"))
print(cocinar("bandeja paisa"))
