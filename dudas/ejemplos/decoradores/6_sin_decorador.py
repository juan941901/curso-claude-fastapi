# Una cocina con 3 acciones. A TODAS les pedimos lo mismo:
#   1) comprobar que la cocina esté abierta   2) dejar un registro de qué se hizo
# Sin decorador, esa lógica se copia y pega en cada función.

cocina_abierta = True


def preparar_receta(plato: str) -> str:
    if not cocina_abierta:                                   # repetido
        raise RuntimeError("La cocina está cerrada")         # repetido
    print(f"[registro] preparar_receta({plato!r})")          # repetido
    return f"plato listo: {plato}"


def lavar_platos(cantidad: int) -> str:
    if not cocina_abierta:                                   # repetido
        raise RuntimeError("La cocina está cerrada")         # repetido
    print(f"[registro] lavar_platos({cantidad!r})")          # repetido
    return f"{cantidad} platos limpios"


def hacer_inventario() -> str:
    if not cocina_abierta:                                   # repetido
        raise RuntimeError("La cocina está cerrada")         # repetido
    print("[registro] hacer_inventario()")                   # repetido
    return "inventario completo"


print(preparar_receta("arepas"))
print(lavar_platos(12))
print(hacer_inventario())
