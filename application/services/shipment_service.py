from domain.models import Envio
from application.ports.inbound import ServicioEnvioPort
from application.ports.outbound import RepositorioEnvios
from domain.strategies import EnvioFactory

class ServicioEnvio(ServicioEnvioPort):
    def __init__(self, repositorio: RepositorioEnvios):
        self.repositorio = repositorio

    def crear_envio(self, peso: float, tipo_de_envio:str) -> Envio:
        if peso <= 0:
            raise ValueError(f"el peso debe ser mayor a 0")
        estrategia = EnvioFactory.crear(tipo_de_envio)

        costo_total = estrategia.calcular_envio(peso)

        nuevo_envio= Envio(peso=peso, tipo_de_envio=tipo_de_envio, costo_total=costo_total)
        
        return self.repositorio.guardar(nuevo_envio)

    def obtener_envios(self) -> list[Envio]:
        return self.repositorio.listar_todos()