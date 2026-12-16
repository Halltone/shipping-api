from fastapi import FastAPI
from adapters.inbound.http.api import router

app = FastAPI(title="shipping API", version="1.0.0")
app.include_router(router)