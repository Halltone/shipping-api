from decimal import Decimal
from fastapi.testclient import TestClient
from adapters.outbound.postgres.database import DatabaseConnection
from adapters.inbound.http.api import get_servicio
from application.services.shipment_service import ServicioEnvio
from domain.models import Envio
from tests.test_service import RepositorioEnMemoria
from main import app


def test_singleton_database():
    db1 = DatabaseConnection()
    db2 = DatabaseConnection()
    assert db1 is db2


def test_api_endpoints():
    repo_falso = RepositorioEnMemoria()
    app.dependency_overrides[get_servicio] = lambda: ServicioEnvio(repo_falso)
    try:
        client = TestClient(app)

        resp_post = client.post("/envios", json={"peso": 3.0, "tipo_de_envio": "internacional"})
        assert resp_post.status_code == 201
        assert resp_post.json()["costo_total"] == 30.0

        resp_error_peso = client.post("/envios", json={"peso": -5.0, "tipo_de_envio": "nacional"})
        assert resp_error_peso.status_code == 400

        resp_error_peso_max = client.post("/envios", json={"peso": 1000.01, "tipo_de_envio": "nacional"})
        assert resp_error_peso_max.status_code == 400

        resp_error_tipo = client.post("/envios", json={"peso": 2.0, "tipo_de_envio": "espacial"})
        assert resp_error_tipo.status_code == 400

        resp_get = client.get("/envios")
        assert resp_get.status_code == 200
        assert len(resp_get.json()) == 1
    finally:
        app.dependency_overrides.clear()


def test_api_limite_1000_al_crear_y_lectura_5000():
    repo_falso = RepositorioEnMemoria()
    # Simula un envío histórico de 5000 kg ya guardado en base de datos
    repo_falso.envios.append(
        Envio.reconstruir(
            id=1,
            peso=5000.0,
            tipo_de_envio="nacional",
            costo_total=Decimal("10000.00"),
        )
    )
    app.dependency_overrides[get_servicio] = lambda: ServicioEnvio(repo_falso)
    try:
        client = TestClient(app)

        # Crear un envío de exactamente 1000 kg funciona
        resp_ok = client.post("/envios", json={"peso": 1000.0, "tipo_de_envio": "nacional"})
        assert resp_ok.status_code == 201
        assert resp_ok.json()["peso"] == 1000.0
        assert resp_ok.json()["costo_total"] == 2000.0

        # Crear un envío de 1000.01 kg falla con 400
        resp_exceso = client.post("/envios", json={"peso": 1000.01, "tipo_de_envio": "nacional"})
        assert resp_exceso.status_code == 400

        # Listar incluye el envío guardado de 5000 kg sin fallar
        resp_get = client.get("/envios")
        assert resp_get.status_code == 200
        pesos = [item["peso"] for item in resp_get.json()]
        assert 5000.0 in pesos
        assert 1000.0 in pesos
    finally:
        app.dependency_overrides.clear()