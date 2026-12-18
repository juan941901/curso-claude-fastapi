# Experimento 3: un campo SIN valor por defecto después de uno CON valor por defecto.
from dataclasses import dataclass


@dataclass
class Pelicula:
    titulo: str
    vista: bool = False
    anio: int


print(Pelicula("Coco", False, 2017))
