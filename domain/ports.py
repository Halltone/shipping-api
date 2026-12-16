from abc import ABC, abstractmethod
from domain.models import Envio

class RepositorioEnvios(ABC):
    @abstractmethod
    def guardar(self, envio: Envio) -> Envio: ...

    @abstractmethod
    def listar_todos(self) -> list[Envio]: ...