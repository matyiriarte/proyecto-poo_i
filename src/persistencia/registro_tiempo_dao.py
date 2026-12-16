# src/persistencia/registro_tiempo_dao.py
from dominio.registro_tiempo import RegistroTiempo
from persistencia.conexion import abrir_conexion, obtener_marcador

COLUMNAS = ("id, empleado_id, proyecto_id, fecha, horas, descripcion, estado, motivo_rechazo, "
            "revisado_por, fecha_revision")


class RegistroTiempoDAO:
    @staticmethod
    def _a_objeto(fila):
        # Convierte una fila en objeto. str() y float() igualan los tipos de
        # ambos motores: MySQL devuelve date y Decimal; SQLite, texto y float.
        (id_reg, empleado_id, proyecto_id, fecha, horas, descripcion, estado, motivo,
         revisado_por, fecha_revision) = fila
        if fecha_revision is not None:
            fecha_revision = str(fecha_revision)  # MySQL devuelve datetime; SQLite, texto
        return RegistroTiempo(empleado_id, proyecto_id, str(fecha), float(horas),
                              descripcion, estado, motivo, revisado_por, fecha_revision, id=id_reg)

    @staticmethod
    def _consultar(sql, parametros=()):
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, parametros)
            filas = cursor.fetchall()
        finally:
            conexion.close()
        return [RegistroTiempoDAO._a_objeto(fila) for fila in filas]

    @staticmethod
    def insertar(registro):
        m = obtener_marcador()
        sql = f"""
            INSERT INTO registro_tiempo
                (empleado_id, proyecto_id, fecha, horas, descripcion, estado)
            VALUES ({m}, {m}, {m}, {m}, {m}, {m})
        """
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (registro.empleado_id, registro.proyecto_id, registro.fecha,
                                 registro.horas, registro.descripcion, registro.estado))
            conexion.commit()
            registro.id = cursor.lastrowid
            return registro
        finally:
            conexion.close()

    @staticmethod
    def buscar_por_id(id_registro):
        sql = f"SELECT {COLUMNAS} FROM registro_tiempo WHERE id = {obtener_marcador()}"
        resultado = RegistroTiempoDAO._consultar(sql, (id_registro,))
        return resultado[0] if resultado else None

    @staticmethod
    def listar_por_empleado(empleado_id):
        sql = f"""
            SELECT {COLUMNAS} FROM registro_tiempo
            WHERE empleado_id = {obtener_marcador()}
            ORDER BY fecha, id
        """
        return RegistroTiempoDAO._consultar(sql, (empleado_id,))

    @staticmethod
    def listar_por_proyecto(proyecto_id, estado=None):
        m = obtener_marcador()
        sql = f"SELECT {COLUMNAS} FROM registro_tiempo WHERE proyecto_id = {m}"
        parametros = [proyecto_id]
        if estado is not None:
            sql += f" AND estado = {m}"
            parametros.append(estado)
        sql += " ORDER BY fecha, id"
        return RegistroTiempoDAO._consultar(sql, tuple(parametros))

    @staticmethod
    def actualizar(registro):
        # Guarda correcciones y cambios de estado (aprobar, rechazar, reenviar)
        m = obtener_marcador()
        sql = f"""
            UPDATE registro_tiempo
            SET fecha = {m}, horas = {m}, descripcion = {m},
                estado = {m}, motivo_rechazo = {m},
                revisado_por = {m}, fecha_revision = {m}
            WHERE id = {m}
        """
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (registro.fecha, registro.horas, registro.descripcion,
                                 registro.estado, registro.motivo_rechazo,
                                 registro.revisado_por, registro.fecha_revision, registro.id))
            conexion.commit()
            return cursor.rowcount
        finally:
            conexion.close()

    @staticmethod
    def contar_pendientes(proyecto_id):
        m = obtener_marcador()
        sql = f"""
            SELECT COUNT(*) FROM registro_tiempo
            WHERE proyecto_id = {m} AND estado = {m}
        """
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (proyecto_id, RegistroTiempo.PENDIENTE))
            return cursor.fetchone()[0]
        finally:
            conexion.close()

    @staticmethod
    def resumen_aprobadas(proyecto_id):
        # Suma SOLO horas aprobadas, agrupadas por empleado
        m = obtener_marcador()
        sql = f"""
            SELECT e.id, e.nombre, SUM(r.horas)
            FROM registro_tiempo r
            JOIN empleado e ON r.empleado_id = e.id
            WHERE r.proyecto_id = {m} AND r.estado = {m}
            GROUP BY e.id, e.nombre
            ORDER BY e.nombre
        """
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (proyecto_id, RegistroTiempo.APROBADO))
            filas = cursor.fetchall()
        finally:
            conexion.close()
        return [(id_emp, nombre, float(total)) for id_emp, nombre, total in filas]