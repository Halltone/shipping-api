from decimal import Decimal
import os
import pytest

from adapters.outbound.postgres.postgres_repository import RepositorioPostgres
from domain.models import Envio


@pytest.mark.skipif(
    not os.getenv("RUN_POSTGRES_TESTS"),
    reason="Define RUN_POSTGRES_TESTS=1 para ejecutar pruebas de integración con PostgreSQL",
)
def test_postgres_repository_roundtrip():
    repo = RepositorioPostgres()
    repo.inicializar_esquema()

    envio = Envio(peso=2.5, tipo_de_envio="  Nacional ", costo_total=Decimal("5.00"))
    guardado = repo.guardar(envio)
    assert guardado.id is not None

    todos = repo.listar_todos()
    encontrado = next((e for e in todos if e.id == guardado.id), None)
    assert encontrado is not None
    assert encontrado.peso == 2.5
    assert encontrado.tipo_de_envio == "nacional"
    assert encontrado.costo_total == Decimal("5.00")
