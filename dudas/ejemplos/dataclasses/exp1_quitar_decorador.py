# Experimento 1: es 2_con_dataclass.py SIN el decorador @dataclass.
class Pelicula:
    titulo: str
    anio: int
    vista: bool = False


a = Pelicula("Coco", 2017)
print(a)
