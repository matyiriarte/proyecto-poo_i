# src/persistencia/indicador_dao.py
# Respaldo local de la API: una fila por código y fecha (PK compuesta).
from dominio.indicador import Indicador
from persistencia.conexion import abrir_conexion, obtener_marcador


class IndicadorDAO:
    @staticmethod
    def guardar(indicador):
        # Política: si ya existe un dato para ese código y fecha, se actualiza el valor
        # (queda el último informado por la API); si no existe, se inserta.
        m = obtener_marcador()
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(f"SELECT 1 FROM indicador WHERE codigo = {m} AND fecha = {m}",
                           (indicador.codigo, indicador.fecha))
            if cursor.fetchone() is None:
                cursor.execute(f"INSERT INTO indicador (codigo, fecha, valor) VALUES ({m}, {m}, {m})",
                               (indicador.codigo, indicador.fecha, indicador.valor))
                accion = "insertado"
            else:
                cursor.execute(f"UPDATE indicador SET valor = {m} WHERE codigo = {m} AND fecha = {m}",
                               (indicador.valor, indicador.codigo, indicador.fecha))
                accion = "actualizado"
            conexion.commit()
            return accion
        finally:
            conexion.close()

    @staticmethod
    def ultimo(codigo):
        # Dato más reciente guardado; None si todavía no hay respaldo
        sql = f"""
            SELECT codigo, fecha, valor FROM indicador
            WHERE codigo = {obtener_marcador()}
            ORDER BY fecha DESC
            LIMIT 1
        """
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (codigo,))
            fila = cursor.fetchone()
        finally:
            conexion.close()
        if fila is None:
            return None
        codigo, fecha, valor = fila
        return Indicador(codigo, str(fecha), float(valor))