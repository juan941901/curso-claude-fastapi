# Experimento 2: usar "= []" en lugar de field(default_factory=list).
from dataclasses import dataclass


@dataclass
class Mascota:
    nombre: str
    vacunas: list[str] = []


print(Mascota("Luna"))
