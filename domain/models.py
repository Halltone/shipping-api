class Envio: 
    def __init__(self, peso: float, tipo_de_envio: str, costo_total: float, id: int | None = None):
        self.id = id
        self.peso = peso
        self.tipo_de_envio = tipo_de_envio
        self.costo_total = costo_total