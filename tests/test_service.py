import pytest
from domain.models import Envio
from application.ports.outbound import RepositorioEnvios
from application.services.shipment_service import ServicioEnvio


class RepositorioEnMemoria(RepositorioEnvios):
    def __init__(self):
        self.envios: list[Envio] = []

    def guardar(self, envio: Envio) -> Envio:
        envio.id = len(self.envios) + 1
        self.envios.append(envio)
        return envio

    def listar_todos(self) -> list[Envio]:
        return self.envios

def test_servicio_crear_y_listar():
    repo = RepositorioEnMemoria()
    servicio = ServicioEnvio(repo)

    creado = servicio.crear_envio(4.0, "nacional")
    assert creado.id == 1
    assert creado.costo_total == 8.0
    assert len(servicio.obtener_envios()) == 1

def test_servicio_peso_invalido():
    repo = RepositorioEnMemoria()
    servicio = ServicioEnvio(repo)

    with pytest.raises(ValueError):
        servicio.crear_envio(0, "nacional")