from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from application.ports.inbound import ServicioEnvioPort

router = APIRouter()


class EnvioRequest(BaseModel):
    peso: float
    tipo_de_envio: str


class EnvioResponse(BaseModel):
    id: int | None
    peso: float
    tipo_de_envio: str
    costo_total: float


def get_servicio() -> ServicioEnvioPort:
    raise NotImplementedError("Dependencia ServicioEnvioPort no configurada")


@router.post("/envios", response_model=EnvioResponse, status_code=201)
def crear_envio(
    datos: EnvioRequest,
    servicio: ServicioEnvioPort = Depends(get_servicio),
):
    try:
        envio = servicio.crear_envio(datos.peso, datos.tipo_de_envio)
        return EnvioResponse(
            id=envio.id,
            peso=envio.peso,
            tipo_de_envio=envio.tipo_de_envio,
            costo_total=float(envio.costo_total),
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/envios", response_model=list[EnvioResponse])
def listar_envios(servicio: ServicioEnvioPort = Depends(get_servicio)):
    envios = servicio.obtener_envios()
    return [
        EnvioResponse(
            id=e.id,
            peso=e.peso,
            tipo_de_envio=e.tipo_de_envio,
            costo_total=float(e.costo_total),
        )
        for e in envios
    ]