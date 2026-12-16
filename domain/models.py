from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import math

PESO_MAXIMO = 1000.0
TIPOS_ENVIO_VALIDOS = ("nacional", "internacional")


def validar_peso(peso: float) -> float:
    if isinstance(peso, bool) or not isinstance(peso, (int, float)):
        raise ValueError("El peso debe ser un número válido")
    if not math.isfinite(peso):
        raise ValueError("El peso debe ser un número finito")
    if peso <= 0:
        raise ValueError("El peso debe ser mayor a 0")
    if peso > PESO_MAXIMO:
        raise ValueError(f"El peso no puede superar el máximo permitido ({PESO_MAXIMO} kg)")
    return float(peso)


def normalizar_tipo_envio(tipo_de_envio: str) -> str:
    if not isinstance(tipo_de_envio, str):
        raise ValueError("El tipo de envío debe ser una cadena de texto")
    tipo_normalizado = tipo_de_envio.strip().lower()
    if tipo_normalizado not in TIPOS_ENVIO_VALIDOS:
        raise ValueError(f"Tipo de envio no valido : {tipo_de_envio}")
    return tipo_normalizado


def validar_costo(costo_total: Decimal | float | int | str) -> Decimal:
    try:
        costo = costo_total if isinstance(costo_total, Decimal) else Decimal(str(costo_total))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("El costo total debe ser un número decimal válido") from exc
    if not costo.is_finite():
        raise ValueError("El costo total debe ser un número finito")
    costo = costo.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if costo <= Decimal("0.00"):
        raise ValueError("El costo total debe ser mayor a 0.00")
    return costo


class Envio:
    def __init__(
        self,
        peso: float,
        tipo_de_envio: str,
        costo_total: Decimal | float | int | str,
        id: int | None = None,
    ):
        self.id = id
        self.peso = validar_peso(peso)
        self.tipo_de_envio = normalizar_tipo_envio(tipo_de_envio)
        self.costo_total = validar_costo(costo_total)
