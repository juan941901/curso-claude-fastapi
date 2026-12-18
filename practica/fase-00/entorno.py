# practica/fase-00/entorno.py
import os

# os.getenv(nombre, valor_por_defecto) devuelve un str o el valor por defecto
nombre_app = os.getenv("APP_NAME", "Mi App")
modo_debug = os.getenv("DEBUG", "false").lower() == "true"  # siempre llega como texto

print(f"App: {nombre_app} · debug={modo_debug}")