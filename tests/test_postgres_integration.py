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


@pytest.mark.skipif(
    not os.getenv("RUN_POSTGRES_TESTS"),
    reason="Define RUN_POSTGRES_TESTS=1 para ejecutar pruebas de integración con PostgreSQL",
)
def test_postgres_permite_leer_envio_guardado_mayor_a_1000():
    repo = RepositorioPostgres()
    repo.inicializar_esquema()

    # Inserta un envío histórico de 5000 kg directamente en la tabla
    with repo.db.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO envios (peso, tipo_de_envio, costo_total) VALUES (%s, %s, %s) RETURNING id;",
                (5000.0, "nacional", Decimal("10000.00")),
            )
            id_historico = cur.fetchone()[0]

    try:
        todos = repo.listar_todos()
        historico = next((e for e in todos if e.id == id_historico), None)
        assert historico is not None
        assert historico.peso == 5000.0
        assert historico.tipo_de_envio == "nacional"
        assert historico.costo_total == Decimal("10000.00")
    finally:
        # Limpia solo el registro creado por esta prueba
        with repo.db.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM envios WHERE id = %s;", (id_historico,))
