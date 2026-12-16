import pytest
from domain.models import Envio
from application.ports.outbound import RepositorioEnvios
from domain.strategies import EnvioFactory, EnvioNacional, EnvioInternacional


def test_factory_y_strategies():
    nacional = EnvioFactory.crear("nacional")
    internacional = EnvioFactory.crear("internacional")

    assert isinstance(nacional, EnvioNacional)
    assert isinstance(internacional, EnvioInternacional)
    assert nacional.calcular_envio(5.0) == 10.0
    assert internacional.calcular_envio(5.0) == 50.0


def test_factory_tipo_invalido():
    with pytest.raises(ValueError):
        EnvioFactory.crear("espacial")


def test_puerto_repositorio_exige_metodos_abstractos():
    class RepositorioIncompleto(RepositorioEnvios):
        def guardar(self, envio: Envio) -> Envio:
            return envio

    with pytest.raises(TypeError):
        RepositorioIncompleto()  # type: ignore[abstract]