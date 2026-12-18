from dataclasses import dataclass, field


@dataclass
class Mascota:
    nombre: str
    vacunas: list[str] = field(default_factory=list)  # list() se llama en CADA instancia


luna = Mascota("Luna")
toby = Mascota("Toby")
luna.vacunas.append("rabia")
print(luna)
print(toby)                          # Toby no se ve afectado
print(luna.vacunas is toby.vacunas)  # False: son dos listas distintas
