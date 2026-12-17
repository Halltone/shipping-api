from decimal import Decimal
import math
import pytest

from domain.models import Envio, PESO_MAXIMO, normalizar_tipo_envio, validar_peso
from domain.strategies import EnvioFactory, EnvioInternacional, EnvioNacional


def test_validar_peso_casos_limite():
    assert validar_peso(0.5) == 0.5
    assert validar_peso(PESO_MAXIMO) == PESO_MAXIMO

    for invalido in (0, -1.0, math.nan, math.inf, -math.inf, PESO_MAXIMO + 0.01, True):
        with pytest.raises(ValueError):
            validar_peso(invalido)


def test_normalizar_tipo_envio():
    assert normalizar_tipo_envio("  NaCiOnAl ") == "nacional"
    assert normalizar_tipo_envio("INTERNACIONAL") == "internacional"

    with pytest.raises(ValueError):
        normalizar_tipo_envio("espacial")


def test_costo_decimal_round_half_up_y_no_cero():
    nacional = EnvioNacional()
    internacional = EnvioInternacional()

    # 1.005 * 2 = 2.010 -> 2.01
    assert nacional.calcular_envio(1.005) == Decimal("2.01")
    # 0.0025 * 2 = 0.005 -> 0.01 (ROUND_HALF_UP)
    assert nacional.calcular_envio(0.0025) == Decimal("0.01")
    # 0.002 * 2 = 0.004 -> 0.00 -> debe fallar
    with pytest.raises(ValueError):
        nacional.calcular_envio(0.002)

    assert internacional.calcular_envio(1.235) == Decimal("12.35")
    assert isinstance(EnvioFactory.crear("nacional"), EnvioNacional)


def test_envio_rechaza_costo_cero():
    with pytest.raises(ValueError):
        Envio(peso=1.0, tipo_de_envio="nacional", costo_total=Decimal("0.00"))


def test_envio_limite_creacion_y_reconstruccion():
    envio_limite = Envio(peso=1000.0, tipo_de_envio="nacional", costo_total=Decimal("2000.00"))
    assert envio_limite.peso == 1000.0

    with pytest.raises(ValueError):
        Envio(peso=1000.01, tipo_de_envio="nacional", costo_total=Decimal("2000.02"))

    envio_historico = Envio.reconstruir(
        id=99,
        peso=5000.0,
        tipo_de_envio="internacional",
        costo_total=Decimal("50000.00"),
    )
    assert envio_historico.id == 99
    assert envio_historico.peso == 5000.0
    assert envio_historico.costo_total == Decimal("50000.00")
