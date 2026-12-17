from presentacion.comun import ejecutar
from presentacion.menu_departamento import menu_departamentos
from presentacion.menu_empleado import menu_empleados
from presentacion.menu_horas import menu_empleado_sesion
from presentacion.menu_indicadores import actualizar_uf, ver_uf
from presentacion.menu_proyectos import menu_proyectos, menu_revision
from presentacion.menu_reportes import menu_reportes
from presentacion.menu_usuario import crear_cuenta
from servicios.permisos import exigir_admin, exigir_sesion


def abrir_menu_heredado(usuario, menu):
    # Los menús de unidades anteriores no reciben al usuario: el permiso se revisa al entrar
    exigir_admin(usuario)
    menu()


def menu_administrador(usuario):
    while True:
        print(f"\n=== ECOTECH · {usuario.nombre_usuario} (administrador) ===")
        print("1. Empleados\n2. Departamentos\n3. Reportes")
        print("4. Proyectos, resumen y cierre\n5. Revisión de horas\n6. Crear cuenta de usuario")
        print("7. Ver UF guardada\n8. Actualizar UF desde la API\n0. Cerrar sesión")
        opcion = input("Opción: ").strip()

        if opcion == "1":
            ejecutar(abrir_menu_heredado, usuario, menu_empleados)
        elif opcion == "2":
            ejecutar(abrir_menu_heredado, usuario, menu_departamentos)
        elif opcion == "3":
            ejecutar(abrir_menu_heredado, usuario, menu_reportes)
        elif opcion == "4":
            ejecutar(menu_proyectos, usuario)
        elif opcion == "5":
            ejecutar(menu_revision, usuario)
        elif opcion == "6":
            ejecutar(crear_cuenta, usuario)
        elif opcion == "7":
            ejecutar(ver_uf, usuario)
        elif opcion == "8":
            ejecutar(actualizar_uf, usuario)
        elif opcion == "0":
            break
        else:
            print("Elige una opción del 0 al 8.")


def menu_principal(usuario_actual):
    exigir_sesion(usuario_actual)
    if usuario_actual.es_admin:
        menu_administrador(usuario_actual)
    else:
        menu_empleado_sesion(usuario_actual)
    print("Sesión cerrada.")    