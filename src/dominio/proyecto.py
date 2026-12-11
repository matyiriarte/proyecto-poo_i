class Proyecto:
    MIN_NOMBRE = 2
    MAX_NOMBRE = 80
    ACTIVO = "activo"
    CERRADO = "cerrado"
    ESTADOS = (ACTIVO, CERRADO)

    def __init__(self, nombre, estado=ACTIVO, id=None):
        self.id = id
        self.nombre = nombre
        self.estado = estado

    @staticmethod
    def validar_nombre(nombre):
        if not isinstance(nombre, str):
            raise ValueError("El nombre debe ser texto.")
        nombre = nombre.strip()
        if not (Proyecto.MIN_NOMBRE <= len(nombre) <= Proyecto.MAX_NOMBRE):
            raise ValueError("El nombre debe tener entre 2 y 80 caracteres.")
        return nombre

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = self.validar_nombre(valor)

    @property
    def estado(self):
        return self._estado

    @estado.setter
    def estado(self, valor):
        if valor not in Proyecto.ESTADOS:
            raise ValueError("Estado inválido: usa 'activo' o 'cerrado'.")
        self._estado = valor

    @property
    def esta_cerrado(self):
        return self.estado == Proyecto.CERRADO

    def verificar_abierto(self):
        if self.esta_cerrado:
            raise ValueError("El proyecto está cerrado: no admite cambios.")

    def cerrar(self):
        self.verificar_abierto()
        self.estado = Proyecto.CERRADO