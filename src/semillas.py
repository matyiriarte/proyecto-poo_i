import os

from dominio.departamento import Departamento
from dominio.empleado import Empleado
from dominio.proyecto import Proyecto
from dominio.registro_tiempo import RegistroTiempo
from dominio.usuario import Usuario
from persistencia.conexion import ERRORES_INTEGRIDAD
from persistencia.crear_bd import crear_tablas
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from persistencia.usuario_dao import UsuarioDAO
from servicios.autenticacion import crear_hash

DEPARTAMENTOS = ["Soporte", "Ventas", "Administración"]

EMPLEADOS = [
    ("Ana Torres", "ana.torres@ecotech.cl", "Soporte"),
    ("Luis Soto", "luis.soto@ecotech.cl", "Soporte"),
    ("Marta Díaz", "marta.diaz@ecotech.cl", "Ventas"),
    ("Carla Reyes", "carla.reyes@ecotech.cl", "Administración"),
]

# (nombre de usuario, correo del empleado, rol)
USUARIOS = [
    ("admin", "carla.reyes@ecotech.cl", Usuario.ROL_ADMIN),
    ("ana", "ana.torres@ecotech.cl", Usuario.ROL_EMPLEADO),
    ("luis", "luis.soto@ecotech.cl", Usuario.ROL_EMPLEADO),
    ("marta", "marta.diaz@ecotech.cl", Usuario.ROL_EMPLEADO),
]

# (nombre del proyecto, correos de los empleados asignados)
PROYECTOS = [
    ("Portal Web", ["ana.torres@ecotech.cl", "luis.soto@ecotech.cl"]),
    ("App Móvil", ["ana.torres@ecotech.cl", "marta.diaz@ecotech.cl"]),
]

# (proyecto, correo, fecha, horas, descripción, decisión, motivo)
REGISTROS = [
    ("Portal Web", "ana.torres@ecotech.cl", "2026-11-23", 8, "Diseño de pantallas", "aprobar", None),
    ("Portal Web", "ana.torres@ecotech.cl", "2026-11-24", 6.5, "Login y validaciones", "aprobar", None),
    ("Portal Web", "luis.soto@ecotech.cl", "2026-11-24", 7, "Modelo de base de datos", "aprobar", None),
    ("Portal Web", "luis.soto@ecotech.cl", "2026-11-25", 5, "Pruebas", "rechazar", "Describe qué módulo se probó"),
    ("Portal Web", "luis.soto@ecotech.cl", "2026-11-26", 4, "Reporte de horas", None, None),
    ("App Móvil", "marta.diaz@ecotech.cl", "2026-11-25", 3, "Reunión con cliente", None, None),
    ("App Móvil", "ana.torres@ecotech.cl", "2026-11-26", 2.5, "Prototipo inicial", "aprobar", None),
]


def sembrar_departamentos():
    existentes = {d.nombre: d for d in DepartamentoDAO.listar()}
    creados = 0
    for nombre in DEPARTAMENTOS:
        if nombre not in existentes:
            existentes[nombre] = DepartamentoDAO.insertar(Departamento(nombre))
            creados += 1
    print(f"Departamentos: {creados} creados, {len(DEPARTAMENTOS) - creados} ya existían.")
    return existentes


def sembrar_empleados(departamentos):
    existentes = {e.correo: e for e in EmpleadoDAO.listar()}
    creados = 0
    for nombre, correo, nombre_dep in EMPLEADOS:
        empleado = existentes.get(correo)
        if empleado is None:
            empleado = EmpleadoDAO.insertar(Empleado(nombre, correo))
            existentes[correo] = empleado
            creados += 1
        actual = EmpleadoDAO.buscar_por_id(empleado.id)
        departamento = departamentos[nombre_dep]
        if actual.departamento is None or actual.departamento.id != departamento.id:
            departamento.agregar_empleado(actual)
            EmpleadoDAO.actualizar_departamento(actual)
    print(f"Empleados: {creados} creados, {len(EMPLEADOS) - creados} ya existían.")
    return existentes


def sembrar_usuarios(empleados):
    # La clave de las cuentas de prueba se lee del .env: no queda escrita en el código
    clave = os.getenv("SEMILLA_CLAVE")
    if not clave:
        print("Usuarios: omitidos. Define SEMILLA_CLAVE en el .env para crear las cuentas de prueba.")
        return
    creados = 0
    for nombre_usuario, correo, rol in USUARIOS:
        if UsuarioDAO.buscar_por_nombre(nombre_usuario) is not None:
            continue
        usuario = Usuario(nombre_usuario, crear_hash(clave), empleados[correo].id, rol)
        try:
            UsuarioDAO.insertar(usuario)
            creados += 1
        except ERRORES_INTEGRIDAD:
            print(f"  {nombre_usuario}: ese empleado ya tiene otra cuenta, se omite.")
    print(f"Usuarios: {creados} creados.")


def sembrar_proyectos(empleados):
    existentes = {p.nombre: p for p in ProyectoDAO.listar()}
    creados = 0
    for nombre, correos in PROYECTOS:
        proyecto = existentes.get(nombre)
        if proyecto is None:
            proyecto = ProyectoDAO.insertar(Proyecto(nombre))
            existentes[nombre] = proyecto
            creados += 1
        for correo in correos:
            id_empleado = empleados[correo].id
            if not ProyectoDAO.esta_asignado(proyecto.id, id_empleado):
                ProyectoDAO.asignar_empleado(proyecto.id, id_empleado)
    print(f"Proyectos: {creados} creados, {len(PROYECTOS) - creados} ya existían.")
    return existentes


def sembrar_registros(proyectos, empleados):
    # Las decisiones de prueba las toma la cuenta admin; sin ella, los registros quedan pendientes
    admin = UsuarioDAO.buscar_por_nombre("admin")
    if admin is None:
        print("  Sin cuenta admin: los registros de prueba quedan pendientes.")
    creados = 0
    for nombre_proy, correo, fecha, horas, descripcion, decision, motivo in REGISTROS:
        proyecto = proyectos[nombre_proy]
        id_empleado = empleados[correo].id
        ya_existe = any(
            r.empleado_id == id_empleado and r.fecha == fecha and r.descripcion == descripcion
            for r in RegistroTiempoDAO.listar_por_proyecto(proyecto.id)
        )
        if ya_existe:
            continue
        registro = RegistroTiempoDAO.insertar(
            RegistroTiempo(id_empleado, proyecto.id, fecha, horas, descripcion))
        if admin is not None and decision == "aprobar":
            registro.aprobar(admin.id)
        elif admin is not None and decision == "rechazar":
            registro.rechazar(motivo, admin.id)
        if admin is not None and decision:
            RegistroTiempoDAO.actualizar(registro)
        creados += 1
    print(f"Registros de horas: {creados} creados.")


if __name__ == "__main__":
    crear_tablas()
    departamentos = sembrar_departamentos()
    empleados = sembrar_empleados(departamentos)
    sembrar_usuarios(empleados)
    proyectos = sembrar_proyectos(empleados)
    sembrar_registros(proyectos, empleados)
    print("Semillas listas.")