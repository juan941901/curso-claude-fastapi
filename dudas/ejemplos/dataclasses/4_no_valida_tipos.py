from dataclasses import dataclass


@dataclass
class Pelicula:
    titulo: str
    anio: int


# Los type hints son solo información: @dataclass NO comprueba ni convierte los tipos.
p = Pelicula(titulo=123, anio="dos mil")
print(p)
print(type(p.anio))
