# El truco de fondo: * y ** EMPACAN al recibir y DESEMPACAN al llamar.


def empacar(*args, **kwargs):
    print("args   =", args)    # tupla con los posicionales
    print("kwargs =", kwargs)  # diccionario con los nombrados
    return args, kwargs


def destino(plato: str, porciones: int, picante: bool = False) -> None:
    print(f"destino recibió plato={plato!r}, porciones={porciones}, picante={picante}")


args, kwargs = empacar("tamales", 8, picante=True)
destino(*args, **kwargs)  # = destino("tamales", 8, picante=True)
