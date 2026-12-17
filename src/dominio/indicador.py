from datetime import date


class Indicador:
    CODIGOS = ("uf",)

    def __init__(self, codigo, fecha, valor):
        self.codigo = codigo
        self.fecha = fecha
        self.valor = valor

    @property
    def codigo(self):
        return self._codigo

    @codigo.setter
    def codigo(self, valor):
        if not isinstance(valor, str) or valor.strip().lower() not in Indicador.CODIGOS:
            raise ValueError("Código de indicador no válido.")
        self._codigo = valor.strip().lower()

    @property
    def fecha(self):
        return self._fecha

    @fecha.setter
    def fecha(self, valor):
        # Se guarda como texto AAAA-MM-DD. Acepta también "2026-01-05T03:00:00.000Z"
        if not isinstance(valor, str):
            raise ValueError("La fecha del indicador debe ser texto AAAA-MM-DD.")
        try:
            self._fecha = date.fromisoformat(valor.strip()[:10]).isoformat()
        except ValueError:
            raise ValueError("Fecha de indicador no válida.") from None

    @property
    def valor(self):
        return self._valor

    @valor.setter
    def valor(self, numero):
        # bool se rechaza aparte: en Python True también cuenta como int
        if isinstance(numero, bool) or not isinstance(numero, (int, float)) or numero <= 0:
            raise ValueError("El valor del indicador debe ser un número positivo.")
        self._valor = float(numero)

    def __str__(self):
        return f"{self.codigo.upper()} al {self.fecha}: ${self.valor:,.2f}"