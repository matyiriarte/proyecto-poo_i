# src/dominio/registro_tiempo.py
from datetime import date, datetime


class RegistroTiempo:
    PENDIENTE = "pendiente"
    APROBADO = "aprobado"
    RECHAZADO = "rechazado"
    ESTADOS = (PENDIENTE, APROBADO, RECHAZADO)
    MAX_HORAS = 24
    MIN_DESCRIPCION = 3
    MAX_DESCRIPCION = 200
    MIN_MOTIVO = 5
    MAX_MOTIVO = 200

    def __init__(self, empleado_id, proyecto_id, fecha, horas, descripcion,
                 estado=PENDIENTE, motivo_rechazo=None, revisado_por=None,
                 fecha_revision=None, id=None):
        self.id = id
        self.empleado_id = self.validar_id(empleado_id, "empleado")
        self.proyecto_id = self.validar_id(proyecto_id, "proyecto")
        self.fecha = fecha
        self.horas = horas
        self.descripcion = descripcion
        if estado not in RegistroTiempo.ESTADOS:
            raise ValueError("Estado inválido.")
        self._estado = estado
        self._motivo_rechazo = motivo_rechazo
        # Última decisión: quién la tomó (id del usuario) y cuándo
        self._revisado_por = revisado_por
        self._fecha_revision = fecha_revision

    # ---------- validaciones ----------
    @staticmethod
    def validar_id(valor, nombre):
        if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
            raise ValueError(f"El id de {nombre} debe ser un entero positivo.")
        return valor

    @staticmethod
    def validar_fecha(valor):
        if isinstance(valor, date):
            valor = valor.isoformat()
        if not isinstance(valor, str):
            raise ValueError("La fecha debe ser texto con formato AAAA-MM-DD.")
        valor = valor.strip()
        try:
            fecha = date.fromisoformat(valor)
        except ValueError:
            raise ValueError("Fecha inválida. Usa el formato AAAA-MM-DD.")
        if fecha > date.today():
            raise ValueError("No se pueden registrar horas en una fecha futura.")
        return valor

    @staticmethod
    def validar_horas(valor):
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise ValueError("Las horas deben ser un número.")
        if not (0 < valor <= RegistroTiempo.MAX_HORAS):
            raise ValueError("Las horas deben ser mayores que 0 y como máximo 24.")
        return float(valor)

    @staticmethod
    def validar_texto(valor, minimo, maximo, campo):
        if not isinstance(valor, str):
            raise ValueError(f"{campo} debe ser texto.")
        valor = valor.strip()
        if not (minimo <= len(valor) <= maximo):
            raise ValueError(f"{campo} debe tener entre {minimo} y {maximo} caracteres.")
        return valor

    # ---------- propiedades ----------
    @property
    def fecha(self):
        return self._fecha

    @fecha.setter
    def fecha(self, valor):
        self._fecha = self.validar_fecha(valor)

    @property
    def horas(self):
        return self._horas

    @horas.setter
    def horas(self, valor):
        self._horas = self.validar_horas(valor)

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        self._descripcion = self.validar_texto(
            valor, self.MIN_DESCRIPCION, self.MAX_DESCRIPCION, "La descripción")

    @property
    def estado(self):
        # Solo lectura: el estado cambia únicamente con aprobar, rechazar o corregir
        return self._estado

    @property
    def motivo_rechazo(self):
        return self._motivo_rechazo

    @property
    def revisado_por(self):
        return self._revisado_por

    @property
    def fecha_revision(self):
        return self._fecha_revision

    def _registrar_revision(self, revisor_id):
        self._revisado_por = self.validar_id(revisor_id, "revisor")
        self._fecha_revision = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ---------- reglas del negocio ----------
    def aprobar(self, revisor_id):
        if self.estado != RegistroTiempo.PENDIENTE:
            raise ValueError("Solo se pueden aprobar registros pendientes.")
        self._registrar_revision(revisor_id)
        self._estado = RegistroTiempo.APROBADO
        self._motivo_rechazo = None

    def rechazar(self, motivo, revisor_id):
        if self.estado != RegistroTiempo.PENDIENTE:
            raise ValueError("Solo se pueden rechazar registros pendientes.")
        motivo = self.validar_texto(motivo, self.MIN_MOTIVO, self.MAX_MOTIVO, "El motivo del rechazo")
        self._registrar_revision(revisor_id)
        self._motivo_rechazo = motivo
        self._estado = RegistroTiempo.RECHAZADO

    def corregir(self, fecha, horas, descripcion):
        if self.estado == RegistroTiempo.APROBADO:
            raise ValueError("Un registro aprobado no se puede modificar.")
        if self.estado != RegistroTiempo.RECHAZADO:
            raise ValueError("Solo se pueden corregir registros rechazados.")
        self.fecha = fecha
        self.horas = horas
        self.descripcion = descripcion
        self._estado = RegistroTiempo.PENDIENTE  # vuelve a revisión

    def mostrar_datos(self):
        texto = f"#{self.id} {self.fecha} · {self.horas:g} h · {self.descripcion} [{self.estado}]"
        if self.estado == RegistroTiempo.RECHAZADO:
            texto += f" Motivo: {self.motivo_rechazo}"
        return texto