from abc import ABC, abstractmethod
from models import Envio

class RepositorioEnvios(ABC):
    @abstractmethod
    def guardar(self, envio: Envio) -> Envio: ...

    def listar_todos(self) -> list[Envio]: ...