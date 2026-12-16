from abc import ABC, abstractmethod
from domain.models import Envio


class ServicioEnvioPort(ABC):
    @abstractmethod
    def crear_envio(self, peso: float, tipo_de_envio: str) -> Envio: ...

    @abstractmethod
    def obtener_envios(self) -> list[Envio]: ...
