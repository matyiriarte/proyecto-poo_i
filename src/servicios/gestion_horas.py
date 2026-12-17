from dominio.proyecto import Proyecto
from dominio.registro_tiempo import RegistroTiempo
from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registro_tiempo_dao import RegistroTiempoDAO
from servicios.permisos import exigir_admin, exigir_sesion


# ---------- comprobaciones reutilizables ----------
def obtener_proyecto_abierto(proyecto_id):
    proyecto = ProyectoDAO.buscar_por_id(proyecto_id)
    if proyecto is None:
        raise ValueError("No existe un proyecto con ese ID.")
    proyecto.verificar_abierto()  # lanza ValueError si está cerrado
    return proyecto


def obtener_registro(registro_id):
    registro = RegistroTiempoDAO.buscar_por_id(registro_id)
    if registro is None:
        raise ValueError("No existe un registro con ese ID.")
    return registro


# ---------- proyectos (administrador) ----------
def listar_proyectos(usuario):
    exigir_admin(usuario)
    return ProyectoDAO.listar()


def empleados_asignados(usuario, proyecto_id):
    exigir_admin(usuario)
    if ProyectoDAO.buscar_por_id(proyecto_id) is None:
        raise ValueError("No existe un proyecto con ese ID.")
    return ProyectoDAO.listar_empleados(proyecto_id)


def crear_proyecto(usuario, nombre):
    exigir_admin(usuario)
    return ProyectoDAO.insertar(Proyecto(nombre))


def asignar_empleado(usuario, proyecto_id, empleado_id):
    exigir_admin(usuario)
    obtener_proyecto_abierto(proyecto_id)
    if EmpleadoDAO.buscar_por_id(empleado_id) is None:
        raise ValueError("No existe un empleado con ese ID.")
    if ProyectoDAO.esta_asignado(proyecto_id, empleado_id):
        raise ValueError("El empleado ya está asignado a ese proyecto.")
    ProyectoDAO.asignar_empleado(proyecto_id, empleado_id)


# ---------- proceso existente: registrar horas (empleado) ----------
def registrar_horas(usuario, proyecto_id, fecha, horas, descripcion):
    exigir_sesion(usuario)
    proyecto = obtener_proyecto_abierto(proyecto_id)
    # Siempre se usa el empleado de la sesión: nadie registra horas por otro
    if not ProyectoDAO.esta_asignado(proyecto.id, usuario.empleado_id):
        raise PermissionError("No estás asignado a ese proyecto.")
    registro = RegistroTiempo(usuario.empleado_id, proyecto.id, fecha, horas, descripcion)
    return RegistroTiempoDAO.insertar(registro)


def mis_registros(usuario):
    exigir_sesion(usuario)
    return RegistroTiempoDAO.listar_por_empleado(usuario.empleado_id)


def mis_proyectos(usuario):
    exigir_sesion(usuario)
    return [p for p in ProyectoDAO.listar()
            if ProyectoDAO.esta_asignado(p.id, usuario.empleado_id)]


# ---------- proceso nuevo 1: revisión de horas ----------
def listar_pendientes(usuario, proyecto_id):
    exigir_admin(usuario)
    if ProyectoDAO.buscar_por_id(proyecto_id) is None:
        raise ValueError("No existe un proyecto con ese ID.")
    return RegistroTiempoDAO.listar_por_proyecto(proyecto_id, RegistroTiempo.PENDIENTE)


def _revisar(usuario, registro_id):
    exigir_admin(usuario)
    registro = obtener_registro(registro_id)
    obtener_proyecto_abierto(registro.proyecto_id)
    if registro.empleado_id == usuario.empleado_id:
        raise PermissionError("No puedes revisar tus propios registros.")
    return registro


def aprobar_registro(usuario, registro_id):
    registro = _revisar(usuario, registro_id)
    registro.aprobar(usuario.id)  # el dominio exige que esté pendiente y guarda revisor y fecha
    RegistroTiempoDAO.actualizar(registro)
    return registro


def rechazar_registro(usuario, registro_id, motivo):
    registro = _revisar(usuario, registro_id)
    registro.rechazar(motivo, usuario.id)  # exige motivo y estado pendiente; guarda revisor y fecha
    RegistroTiempoDAO.actualizar(registro)
    return registro


def corregir_registro(usuario, registro_id, fecha, horas, descripcion):
    exigir_sesion(usuario)
    registro = obtener_registro(registro_id)
    if registro.empleado_id != usuario.empleado_id:
        raise PermissionError("Solo puedes corregir tus propios registros.")
    obtener_proyecto_abierto(registro.proyecto_id)
    registro.corregir(fecha, horas, descripcion)  # aprobado -> error; vuelve a pendiente
    RegistroTiempoDAO.actualizar(registro)
    return registro


# ---------- proceso nuevo 2: cierre del proyecto ----------
def resumen_proyecto(usuario, proyecto_id):
    exigir_admin(usuario)
    proyecto = ProyectoDAO.buscar_por_id(proyecto_id)
    if proyecto is None:
        raise ValueError("No existe un proyecto con ese ID.")
    filas = RegistroTiempoDAO.resumen_aprobadas(proyecto_id)
    total = sum(horas for _, _, horas in filas)
    return proyecto, filas, total


def cerrar_proyecto(usuario, proyecto_id):
    exigir_admin(usuario)
    proyecto = obtener_proyecto_abierto(proyecto_id)
    pendientes = RegistroTiempoDAO.contar_pendientes(proyecto.id)
    if pendientes > 0:
        raise ValueError(f"No se puede cerrar: hay {pendientes} registro(s) pendiente(s).")
    proyecto.cerrar()
    ProyectoDAO.actualizar_estado(proyecto)
    return resumen_proyecto(usuario, proyecto.id)