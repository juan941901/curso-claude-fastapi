# Clase "a mano": hay que escribir __init__, __repr__ y __eq__ nosotros mismos.
class Pelicula:
    def __init__(self, titulo: str, anio: int, vista: bool = False) -> None:
        self.titulo = titulo  # cada atributo se repite 3 veces: parámetro, self.x, valor
        self.anio = anio
        self.vista = vista

    def __repr__(self) -> str:  # cómo se muestra con print()
        return f"Pelicula(titulo={self.titulo!r}, anio={self.anio!r}, vista={self.vista!r})"

    def __eq__(self, otra: object) -> bool:  # qué significa "=="
        if not isinstance(otra, Pelicula):
            return NotImplemented
        return (self.titulo, self.anio, self.vista) == (otra.titulo, otra.anio, otra.vista)


a = Pelicula("Coco", 2017)
b = Pelicula("Coco", 2017)
print(a)
print(a == b)
