from decimal import Decimal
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


def test_servicio_limite_peso_al_crear_y_leer_historico():
    repo = RepositorioEnMemoria()
    servicio = ServicioEnvio(repo)

    # Crear en el límite exacto (1000 kg) funciona
    creado = servicio.crear_envio(1000.0, "nacional")
    assert creado.peso == 1000.0
    assert creado.costo_total == Decimal("2000.00")

    # Crear por encima del límite (1000.01 kg) falla
    with pytest.raises(ValueError):
        servicio.crear_envio(1000.01, "nacional")

    # Un envío ya guardado de 5000 kg se puede leer
    repo.envios.append(
        Envio.reconstruir(
            id=50,
            peso=5000.0,
            tipo_de_envio="nacional",
            costo_total=Decimal("10000.00"),
        )
    )
    envios = servicio.obtener_envios()
    assert any(e.id == 50 and e.peso == 5000.0 for e in envios)