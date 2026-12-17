from dominio.proyecto import Proyecto
from persistencia.empleado_dao import EmpleadoDAO
from presentacion.comun import confirmar, ejecutar, solicitar_motivo
from presentacion.menu_empleado import solicitar_id
from servicios import gestion_horas


def listar_proyectos(usuario):
    proyectos = gestion_horas.listar_proyectos(usuario)
    if not proyectos:
        print("Todavía no hay proyectos.")
    for proyecto in proyectos:
        print(f"{proyecto.id}: {proyecto.nombre} [{proyecto.estado}]")
    return proyectos


def crear_proyecto(usuario):
    while True:
        try:
            nombre = Proyecto.validar_nombre(input("Nombre del proyecto: "))
            break
        except ValueError as error:
            print(error)
    proyecto = gestion_horas.crear_proyecto(usuario, nombre)
    print(f"Proyecto creado. ID: {proyecto.id}")


def asignar_empleado(usuario):
    if not listar_proyectos(usuario):
        return
    proyecto_id = solicitar_id("ID del proyecto: ")
    empleado_id = solicitar_id("ID del empleado: ")
    gestion_horas.asignar_empleado(usuario, proyecto_id, empleado_id)
    print("Empleado asignado al proyecto.")


def ver_asignados(usuario):
    if not listar_proyectos(usuario):
        return
    empleados = gestion_horas.empleados_asignados(usuario, solicitar_id("ID del proyecto: "))
    if not empleados:
        print("El proyecto no tiene empleados asignados.")
    for empleado in empleados:
        print(f"{empleado.id}: {empleado.nombre} - {empleado.correo}")


def ver_resumen(usuario, proyecto_id=None):
    if proyecto_id is None:
        if not listar_proyectos(usuario):
            return
        proyecto_id = solicitar_id("ID del proyecto: ")
    proyecto, filas, total = gestion_horas.resumen_proyecto(usuario, proyecto_id)
    print(f"\nResumen de horas aprobadas · {proyecto.nombre} [{proyecto.estado}]")
    if not filas:
        print("  Sin horas aprobadas.")
    for _, nombre, horas in filas:
        print(f"  {nombre}: {horas:g} h")
    print(f"  Total del proyecto: {total:g} h")


def cerrar_proyecto(usuario):
    if not listar_proyectos(usuario):
        return
    proyecto_id = solicitar_id("ID del proyecto a cerrar: ")
    if not confirmar("Al cerrar, sus registros ya no se pueden crear, corregir ni revisar. ¿Continuar?"):
        print("Cierre cancelado.")
        return
    gestion_horas.cerrar_proyecto(usuario, proyecto_id)  # rechaza el cierre si hay pendientes
    print("Proyecto cerrado.")
    ver_resumen(usuario, proyecto_id)


def menu_proyectos(usuario):
    while True:
        print("\n--- PROYECTOS ---")
        print("1. Listar\n2. Crear\n3. Asignar empleado\n4. Ver empleados asignados")
        print("5. Resumen de horas aprobadas\n6. Cerrar proyecto\n0. Volver")
        opcion = input("Opción: ").strip()
        acciones = {"1": listar_proyectos, "2": crear_proyecto, "3": asignar_empleado,
                    "4": ver_asignados, "5": ver_resumen, "6": cerrar_proyecto}
        if opcion == "0":
            break
        if opcion in acciones:
            ejecutar(acciones[opcion], usuario)
        else:
            print("Elige una opción del 0 al 6.")


# ---------- revisión de horas ----------
def _nombres_empleados():
    return {e.id: e.nombre for e in EmpleadoDAO.listar()}


def ver_pendientes(usuario, proyecto_id=None):
    if proyecto_id is None:
        if not listar_proyectos(usuario):
            return []
        proyecto_id = solicitar_id("ID del proyecto: ")
    pendientes = gestion_horas.listar_pendientes(usuario, proyecto_id)
    if not pendientes:
        print("No hay registros pendientes en ese proyecto.")
    nombres = _nombres_empleados()
    for registro in pendientes:
        print(f"{nombres.get(registro.empleado_id, registro.empleado_id)} · {registro.mostrar_datos()}")
    return pendientes


def aprobar(usuario):
    if not ver_pendientes(usuario):
        return
    registro = gestion_horas.aprobar_registro(usuario, solicitar_id("ID del registro a aprobar: "))
    print(f"Registro #{registro.id} aprobado.")


def rechazar(usuario):
    if not ver_pendientes(usuario):
        return
    registro_id = solicitar_id("ID del registro a rechazar: ")
    motivo = solicitar_motivo()
    gestion_horas.rechazar_registro(usuario, registro_id, motivo)
    print(f"Registro #{registro_id} rechazado. El empleado verá el motivo.")


def menu_revision(usuario):
    while True:
        print("\n--- REVISIÓN DE HORAS ---")
        print("1. Ver pendientes de un proyecto\n2. Aprobar registro\n3. Rechazar registro\n0. Volver")
        opcion = input("Opción: ").strip()
        acciones = {"1": ver_pendientes, "2": aprobar, "3": rechazar}
        if opcion == "0":
            break
        if opcion in acciones:
            ejecutar(acciones[opcion], usuario)
        else:
            print("Elige 0, 1, 2 o 3.")
            