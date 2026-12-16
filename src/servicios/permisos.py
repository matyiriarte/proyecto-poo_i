from dominio.usuario import Usuario


def exigir_sesion(usuario):
    if not isinstance(usuario, Usuario) or usuario.id is None:
        raise PermissionError("Inicia sesión para continuar.")


def exigir_admin(usuario):
    exigir_sesion(usuario)
    if not usuario.es_admin:
        raise PermissionError("Solo el administrador puede realizar esta operación.")