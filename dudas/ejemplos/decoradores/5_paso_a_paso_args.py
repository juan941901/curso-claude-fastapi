# De lo conocido a *args y **kwargs, en tres pasos.


# Paso 1: parámetros normales. Sabes cuántos llegan.
def saludar(nombre, saludo):
    print(f"  paso 1 -> nombre={nombre!r}, saludo={saludo!r}")


saludar("Ana", saludo="hola")


# Paso 2: *args = "y todos los posicionales que sobren, guárdalos en una tupla".
def sumar(*numeros):
    print(f"  paso 2 -> numeros={numeros} (tipo {type(numeros).__name__}), suma={sum(numeros)}")


sumar(1, 2, 3)
sumar(10)


# Paso 3: **kwargs = "y todos los nombrados que sobren, guárdalos en un diccionario".
def ficha(**datos):
    print(f"  paso 3 -> datos={datos} (tipo {type(datos).__name__})")


ficha(nombre="Luna", especie="gato", edad=3)
