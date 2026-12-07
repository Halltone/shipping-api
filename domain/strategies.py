from abc import ABC, abstractmethod

class EstrategiaEnvio(ABC):
    @abstractmethod
    def calcular_envio(self, peso: float) -> float: ...

class EnvioNacional(EstrategiaEnvio):
    def calcular_envio(self, peso: float) -> float: 
        return peso*2
class EnvioInternacional(EstrategiaEnvio):
    def calcular_envio(self, peso: float) -> float:
        return peso*10

class EnvioFactory:
    @staticmethod
    def crear(tipo_de_envio: str) -> EstrategiaEnvio:
        tipos: dict[str, type[EstrategiaEnvio]] = {
            "nacional": EnvioNacional,
            "internacional": EnvioInternacional,
        }

        clase =  tipos.get(tipo_de_envio.strip().lower())
        if clase is None:
            raise ValueError(f"Tipo de envio no valido : {tipo_de_envio}")
        return clase()
