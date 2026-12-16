import logging
from datetime import date

from dominio.registro_tiempo import RegistroTiempo
from persistencia.conexion import ERRORES_INTEGRIDAD, ERRORES_OPERACION

logger = logging.getLogger(__name__)


def ejecutar(accion, *argumentos):
    """Ejecuta una opción del menú. Los errores se informan sin detalles internos
    y nunca se anuncia un éxito si la operación falló."""
    try:
        return accion(*argumentos)
    except PermissionError as error:
        print(f"Acceso denegado: {error}")
    except ValueError as error:  # reglas del negocio y validaciones del dominio
        print(f"No se pudo realizar: {error}")
    except ERRORES_INTEGRIDAD:
        logger.exception("Restricción de BD en %s", accion.__name__)
        print("No se pudo realizar: los datos están en uso o ya existen.")
    except ERRORES_OPERACION:
        logger.exception("Fallo de BD en %s", accion.__name__)
        print("No se pudo completar la operación en la base de datos. Intenta más tarde.")
    return None


def solicitar_fecha():
    while True:
        texto = input("Fecha (AAAA-MM-DD, Enter = hoy): ").strip()
        try:
            return RegistroTiempo.validar_fecha(texto or date.today().isoformat())
        except ValueError as error:
            print(error)


def solicitar_horas():
    while True:
        texto = input("Horas (ej. 7.5): ").strip().replace(",", ".")
        try:
            return RegistroTiempo.validar_horas(float(texto))
        except ValueError as error:
            print(error if "horas" in str(error).lower() else "Ingresa un número, por ejemplo 7.5.")


def solicitar_texto(mensaje, minimo, maximo, campo):
    while True:
        try:
            return RegistroTiempo.validar_texto(input(mensaje), minimo, maximo, campo)
        except ValueError as error:
            print(error)


def solicitar_descripcion():
    return solicitar_texto("Descripción: ", RegistroTiempo.MIN_DESCRIPCION,
                           RegistroTiempo.MAX_DESCRIPCION, "La descripción")


def solicitar_motivo():
    return solicitar_texto("Motivo del rechazo: ", RegistroTiempo.MIN_MOTIVO,
                           RegistroTiempo.MAX_MOTIVO, "El motivo del rechazo")


def confirmar(mensaje):
    return input(f"{mensaje} (s/n): ").strip().lower() == "s"
