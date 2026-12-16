from fastapi.testclient import TestClient
from adapters.outbound.postgres.database import DatabaseConnection
from adapters.inbound.http.api import get_servicio
from application.services.shipment_service import ServicioEnvio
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