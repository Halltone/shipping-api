from contextlib import asynccontextmanager
from fastapi import FastAPI
from adapters.inbound.http.api import get_servicio, router
from composition import get_servicio_envio, inicializar_repositorio


@asynccontextmanager
async def lifespan(app: FastAPI):
    inicializar_repositorio()
    yield


app = FastAPI(title="shipping API", version="1.0.0", lifespan=lifespan)
app.include_router(router)
app.dependency_overrides[get_servicio] = get_servicio_envio
