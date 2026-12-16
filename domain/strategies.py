from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP


def _cuantizar_costo(valor: Decimal) -> Decimal:
    costo = valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if costo <= Decimal("0.00"):
        raise ValueError("El costo total debe ser mayor a 0.00")
    return costo


class EstrategiaEnvio(ABC):
    @abstractmethod
    def calcular_envio(self, peso: float) -> Decimal: ...


class EnvioNacional(EstrategiaEnvio):
    def calcular_envio(self, peso: float) -> Decimal:
        return _cuantizar_costo(Decimal(str(peso)) * Decimal("2"))


class EnvioInternacional(EstrategiaEnvio):
    def calcular_envio(self, peso: float) -> Decimal:
        return _cuantizar_costo(Decimal(str(peso)) * Decimal("10"))


class EnvioFactory:
    @staticmethod
    def crear(tipo_de_envio: str) -> EstrategiaEnvio:
        tipos: dict[str, type[EstrategiaEnvio]] = {
            "nacional": EnvioNacional,
            "internacional": EnvioInternacional,
        }

        clase = tipos.get(tipo_de_envio.strip().lower())
        if clase is None:
            raise ValueError(f"Tipo de envio no valido : {tipo_de_envio}")
        return clase()
