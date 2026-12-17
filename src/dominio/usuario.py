class Usuario:
    MIN_USUARIO = 3
    MAX_USUARIO = 40
    MIN_CLAVE = 6
    ROL_ADMIN = "admin"
    ROL_EMPLEADO = "empleado"
    ROLES = (ROL_ADMIN, ROL_EMPLEADO)

    def __init__(self, nombre_usuario, password_hash, empleado_id, rol=ROL_EMPLEADO, id=None):
        if type(empleado_id) is not int or empleado_id <= 0:
            raise ValueError("El ID del empleado debe ser positivo.")
        self.id = id
        self.empleado_id = empleado_id
        self.nombre_usuario = self.normalizar_usuario(nombre_usuario)
        self.password_hash = password_hash
        self.rol = rol

    @property
    def rol(self):
        return self._rol

    @rol.setter
    def rol(self, valor):
        if valor not in Usuario.ROLES:
            raise ValueError("Rol inválido: usa 'admin' o 'empleado'.")
        self._rol = valor

    @property
    def es_admin(self):
        return self.rol == Usuario.ROL_ADMIN

    @classmethod
    def normalizar_usuario(cls, nombre):
        if not isinstance(nombre, str):
            raise TypeError("El usuario debe ser texto.")
        nombre = nombre.strip().lower()
        if not cls.MIN_USUARIO <= len(nombre) <= cls.MAX_USUARIO:
            raise ValueError("El usuario debe tener entre 3 y 40 caracteres.")
        if not all(c.isascii() and (c.isalnum() or c == "_") for c in nombre):
            raise ValueError("Use letras ASCII, números o guion bajo.")
        return nombre

    @classmethod
    def validar_clave(cls, clave):
        if not isinstance(clave, str):
            raise TypeError("La contraseña debe ser texto.")
        if len(clave) < cls.MIN_CLAVE:
            raise ValueError(f"Use al menos {cls.MIN_CLAVE} caracteres.")
        return clave