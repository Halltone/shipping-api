from domain.models import Envio, normalizar_tipo_envio, validar_peso
from application.ports.inbound import ServicioEnvioPort
from application.ports.outbound import RepositorioEnvios
from domain.strategies import EnvioFactory


class ServicioEnvio(ServicioEnvioPort):
    def __init__(self, repositorio: RepositorioEnvios):
        self.repositorio = repositorio

    def crear_envio(self, peso: float, tipo_de_envio: str) -> Envio:
        peso_validado = validar_peso(peso)
        tipo_normalizado = normalizar_tipo_envio(tipo_de_envio)

        estrategia = EnvioFactory.crear(tipo_normalizado)
        costo_total = estrategia.calcular_envio(peso_validado)

        nuevo_envio = Envio(
            peso=peso_validado,
            tipo_de_envio=tipo_normalizado,
            costo_total=costo_total,
        )
        return self.repositorio.guardar(nuevo_envio)

    def obtener_envios(self) -> list[Envio]:
        return self.repositorio.listar_todos()
