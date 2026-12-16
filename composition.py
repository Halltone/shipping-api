from application.ports.inbound import ServicioEnvioPort
from application.services.shipment_service import ServicioEnvio
from adapters.outbound.postgres.postgres_repository import RepositorioPostgres


def get_servicio_envio() -> ServicioEnvioPort:
    repositorio = RepositorioPostgres()
    return ServicioEnvio(repositorio)


def inicializar_repositorio() -> None:
    RepositorioPostgres().inicializar_esquema()
