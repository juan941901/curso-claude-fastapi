# practica/fase-00/tipos.py

def saludar(nombre: str, veces: int = 1) -> str:
    #        ^ parámetro tipado   ^ con valor por defecto   ^ tipo de retorno
    return " ".join([f"Hola {nombre}"] * veces)


def promedio(notas: list[float]) -> float:
    # list[float] = lista cuyos elementos son float
    return sum(notas) / len(notas)


def contar_palabras(texto: str) -> dict[str, int]:
    # dict[str, int] = claves str, valores int
    conteo: dict[str, int] = {}
    for palabra in texto.lower().split():
        conteo[palabra] = conteo.get(palabra, 0) + 1
    return conteo


coordenada: tuple[float, float] = (4.6, -74.08)  # tupla de exactamente 2 float
etiquetas: set[str] = {"urgente", "casa"}

def buscar_usuario(usuario_id: int) -> str | None:
    # "str | None" = puede devolver un str o None (antes se escribía Optional[str])
    usuarios = {1: "Ana", 2: "Luis"}
    return usuarios.get(usuario_id)


resultado = buscar_usuario(3)
if resultado is not None:      # el editor sabe que aquí resultado es str
    print(resultado.upper())

def buscar_usuario(usuario_id: int) -> str | None:
    # "str | None" = puede devolver un str o None (antes se escribía Optional[str])
    usuarios = {1: "Ana", 2: "Luis"}
    return usuarios.get(usuario_id)


resultado = buscar_usuario(3)
if resultado is not None:      # el editor sabe que aquí resultado es str
    print(resultado.upper())

from typing import Annotated


class Usuario:
    def __init__(self, nombre: str, edad: int) -> None:
        self.nombre = nombre
        self.edad = edad


def mayor_de_edad(usuario: Usuario) -> bool:
    return usuario.edad >= 18


# Annotated[tipo, metadatos]: el tipo sigue siendo int; lo demás es información extra
# que Python ignora pero que otras librerías (FastAPI) pueden leer.
Edad = Annotated[int, "debe ser positiva"]


def cumplir_anios(edad: Edad) -> Edad:
    return edad + 1

saludar("Ana", 3)