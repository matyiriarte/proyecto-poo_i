# src/persistencia/proyecto_dao.py
from dominio.empleado import Empleado
from dominio.proyecto import Proyecto
from persistencia.conexion import abrir_conexion, obtener_marcador


class ProyectoDAO:
    @staticmethod
    def insertar(proyecto):
        marcador = obtener_marcador()
        sql = f"INSERT INTO proyecto (nombre, estado) VALUES ({marcador}, {marcador})"
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (proyecto.nombre, proyecto.estado))
            conexion.commit()
            proyecto.id = cursor.lastrowid
            return proyecto
        finally:
            conexion.close()

    @staticmethod
    def listar():
        sql = "SELECT id, nombre, estado FROM proyecto ORDER BY id"
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql)
            filas = cursor.fetchall()
        finally:
            conexion.close()
        return [Proyecto(nombre, estado, id=id_proyecto) for id_proyecto, nombre, estado in filas]

    @staticmethod
    def buscar_por_id(id_proyecto):
        sql = f"SELECT id, nombre, estado FROM proyecto WHERE id = {obtener_marcador()}"
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (id_proyecto,))
            fila = cursor.fetchone()
        finally:
            conexion.close()
        if fila is None:
            return None
        id_proyecto, nombre, estado = fila
        return Proyecto(nombre, estado, id=id_proyecto)

    @staticmethod
    def actualizar_estado(proyecto):
        marcador = obtener_marcador()
        sql = f"UPDATE proyecto SET estado = {marcador} WHERE id = {marcador}"
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (proyecto.estado, proyecto.id))
            conexion.commit()
            return cursor.rowcount
        finally:
            conexion.close()

    @staticmethod
    def asignar_empleado(id_proyecto, id_empleado):
        marcador = obtener_marcador()
        sql = f"INSERT INTO asignacion (proyecto_id, empleado_id) VALUES ({marcador}, {marcador})"
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (id_proyecto, id_empleado))
            conexion.commit()
        finally:
            conexion.close()

    @staticmethod
    def esta_asignado(id_proyecto, id_empleado):
        marcador = obtener_marcador()
        sql = f"""
            SELECT 1 FROM asignacion
            WHERE proyecto_id = {marcador} AND empleado_id = {marcador}
        """
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (id_proyecto, id_empleado))
            return cursor.fetchone() is not None
        finally:
            conexion.close()

    @staticmethod
    def listar_empleados(id_proyecto):
        sql = f"""
            SELECT e.id, e.nombre, e.correo
            FROM asignacion a
            JOIN empleado e ON a.empleado_id = e.id
            WHERE a.proyecto_id = {obtener_marcador()}
            ORDER BY e.id
        """
        conexion = abrir_conexion()
        try:
            cursor = conexion.cursor()
            cursor.execute(sql, (id_proyecto,))
            filas = cursor.fetchall()
        finally:
            conexion.close()
        return [Empleado(nombre, correo, id=id_emp) for id_emp, nombre, correo in filas]