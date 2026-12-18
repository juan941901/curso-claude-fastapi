import inspect
from dataclasses import dataclass


@dataclass  # lee las anotaciones de la clase y le AÑADE __init__, __repr__ y __eq__
class Pelicula:
    titulo: str        # sin valor por defecto -> obligatorio en el __init__
    anio: int
    vista: bool = False  # con valor por defecto -> opcional


a = Pelicula("Coco", 2017)
b = Pelicula(titulo="Coco", anio=2017)
print(a)                                   # __repr__ generado
print(a == b)                              # __eq__ generado: compara campo a campo
print(inspect.signature(Pelicula.__init__))  # el __init__ que escribió @dataclass por ti

# Un decorador es solo azúcar sintáctico: "@dataclass" sobre la clase equivale a esto:
class Serie:
    nombre: str
    temporadas: int = 1

Serie = dataclass(Serie)  # la función recibe la clase, la modifica y la devuelve
print(Serie("Dark", 3))
