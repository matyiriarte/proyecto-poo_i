
import logging

import requests

from dominio.indicador import Indicador
from persistencia.indicador_dao import IndicadorDAO
from servicios.api_indicadores import obtener_indicador
from servicios.permisos import exigir_admin, exigir_sesion

logger = logging.getLogger(__name__)

# Fallas posibles de la API: red, tiempo de espera, HTTP, JSON inválido o con otra forma
ERRORES_API = (requests.RequestException, ValueError, KeyError, TypeError)


def _validar_codigo(codigo):
    if not isinstance(codigo, str) or codigo.strip().lower() not in Indicador.CODIGOS:
        raise ValueError("Indicador no disponible.")
    return codigo.strip().lower()


def consultar_indicador(usuario, codigo="uf"):
    # Empleado y administrador: solo lee el respaldo local, no usa Internet
    exigir_sesion(usuario)
    codigo = _validar_codigo(codigo)
    indicador = IndicadorDAO.ultimo(codigo)
    if indicador is None:
        raise ValueError("Todavía no hay información guardada de ese indicador.")
    return indicador


def actualizar_indicador(usuario, codigo="uf"):
    # Solo el administrador consulta la API. Devuelve (indicador, origen)
    exigir_admin(usuario)
    codigo = _validar_codigo(codigo)
    try:
        indicador = obtener_indicador(codigo)
    except ERRORES_API:
        logger.exception("Falla al consultar la API de indicadores.")
        respaldo = IndicadorDAO.ultimo(codigo)
        if respaldo is None:
            raise ValueError("La API no respondió y no hay información guardada.") from None
        return respaldo, "respaldo"
    IndicadorDAO.guardar(indicador)
    return indicador, "api"