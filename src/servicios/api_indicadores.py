
import requests

from dominio.indicador import Indicador

URL_INDICADORES = "https://api.boostr.cl/economy/indicators.json"
TIEMPO_ESPERA = (3, 5)  # segundos para conectar y para recibir la respuesta


def obtener_indicador(codigo):
    respuesta = requests.get(URL_INDICADORES, timeout=TIEMPO_ESPERA)
    respuesta.raise_for_status()  # 4xx o 5xx se tratan como error
    datos = respuesta.json()
    # Forma de la respuesta: {"status": "success", "data": {"uf": {"date": ..., "value": ...}}}
    dato = datos["data"][codigo]
    return Indicador(codigo, dato["date"], dato["value"])