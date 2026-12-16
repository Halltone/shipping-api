from fastapi import FastAPI
from adapters.inbound.http.api import get_servicio, router
from composition import get_servicio_envio

app = FastAPI(title="shipping API", version="1.0.0")
app.include_router(router)
app.dependency_overrides[get_servicio] = get_servicio_envio