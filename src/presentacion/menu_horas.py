# src/presentacion/menu_horas.py
# Opciones del empleado: su ficha, registrar horas, consultar y corregir sus registros.
from persistencia.empleado_dao import EmpleadoDAO
from presentacion.comun import (ejecutar, solicitar_descripcion, solicitar_fecha,
                                solicitar_horas)
from presentacion.menu_empleado import solicitar_id
from servicios import gestion_horas
from servicios.permisos import exigir_sesion


def mostrar_mi_ficha(usuario):
    exigir_sesion(usuario)
    # El ID sale de la sesión: el empleado no puede pedir la ficha de otra persona
    empleado = EmpleadoDAO.buscar_por_id(usuario.empleado_id)
    if empleado is None:
        print("No se encontró tu ficha de empleado.")
        return
    departamento = empleado.departamento.nombre if empleado.departamento else "Sin asignar"
    print(f"\nNombre: {empleado.nombre}\nCorreo: {empleado.correo}\nDepartamento: {departamento}")
    print(f"Usuario: {usuario.nombre_usuario} · Rol: {usuario.rol}")


def _mostrar_proyectos(proyectos):
    for proyecto in proyectos:
        print(f"{proyecto.id}: {proyecto.nombre} [{proyecto.estado}]")


def registrar_horas(usuario):
    proyectos = [p for p in gestion_horas.mis_proyectos(usuario) if not p.esta_cerrado]
    if not proyectos:
        print("No tienes proyectos activos asignados.")
        return
    _mostrar_proyectos(proyectos)
    proyecto_id = solicitar_id("ID del proyecto: ")
    fecha = solicitar_fecha()
    horas = solicitar_horas()
    descripcion = solicitar_descripcion()
    registro = gestion_horas.registrar_horas(usuario, proyecto_id, fecha, horas, descripcion)
    print(f"Registro guardado como pendiente de revisión. ID: {registro.id}")


def ver_mis_registros(usuario):
    registros = gestion_horas.mis_registros(usuario)
    if not registros:
        print("Todavía no tienes registros de horas.")
        return
    nombres = {p.id: p.nombre for p in gestion_horas.mis_proyectos(usuario)}
    for registro in registros:
        print(f"{nombres.get(registro.proyecto_id, registro.proyecto_id)} · {registro.mostrar_datos()}")
        if registro.fecha_revision:
            print(f"    Última revisión: {registro.fecha_revision}")


def corregir_registro(usuario):
    activos = {p.id for p in gestion_horas.mis_proyectos(usuario) if not p.esta_cerrado}
    rechazados = [r for r in gestion_horas.mis_registros(usuario)
                  if r.estado == "rechazado" and r.proyecto_id in activos]
    if not rechazados:
        print("No tienes registros rechazados que puedas corregir.")
        return
    for registro in rechazados:
        print(registro.mostrar_datos())
    registro_id = solicitar_id("ID del registro a corregir: ")
    # Se revisa el ID antes de pedir los datos nuevos
    if registro_id not in {r.id for r in rechazados}:
        print("Ese ID no está en la lista: solo puedes corregir tus registros rechazados "
              "de proyectos activos.")
        return
    fecha = solicitar_fecha()
    horas = solicitar_horas()
    descripcion = solicitar_descripcion()
    gestion_horas.corregir_registro(usuario, registro_id, fecha, horas, descripcion)
    print("Registro corregido y reenviado: queda pendiente de revisión.")


def menu_empleado_sesion(usuario):
    while True:
        print(f"\n=== ECOTECH · {usuario.nombre_usuario} (empleado) ===")
        print("1. Mi ficha\n2. Registrar horas\n3. Mis registros (estado y motivo)")
        print("4. Corregir registro rechazado\n0. Cerrar sesión")
        opcion = input("Opción: ").strip()

        if opcion == "1":
            ejecutar(mostrar_mi_ficha, usuario)
        elif opcion == "2":
            ejecutar(registrar_horas, usuario)
        elif opcion == "3":
            ejecutar(ver_mis_registros, usuario)
        elif opcion == "4":
            ejecutar(corregir_registro, usuario)
        elif opcion == "0":
            break
        else:
            print("Elige una opción del 0 al 4.")
            