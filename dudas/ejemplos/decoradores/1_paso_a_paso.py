# Sigue los números [1]..[6] para ver el orden en que ocurre todo.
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
