# ¿Por qué 3 valores llegan como una tupla de 2 y un dict de 1?
# Porque Python los clasifica según CÓMO los escribes al llamar.


def mirar(*args, **kwargs):
    print(f"  args   = {args}")
    print(f"  kwargs = {kwargs}")


print("A) mirar('arepas', 4, picante=True)  -> 2 sin nombre + 1 con nombre")
mirar("arepas", 4, picante=True)

print("B) mirar('arepas', 4, True)  -> los 3 sin nombre")
mirar("arepas", 4, True)

print("C) mirar(plato='arepas', porciones=4, picante=True)  -> los 3 con nombre")
mirar(plato="arepas", porciones=4, picante=True)

print("D) mirar()  -> nada")
mirar()
