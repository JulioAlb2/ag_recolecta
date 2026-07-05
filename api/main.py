from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.core.config import APP_DESCRIPTION, APP_TITLE, APP_VERSION
from api.routers.optimizacion import router as optimizacion_router

app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    summary="Microservicio de optimización de rutas con Algoritmo Genético.",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    openapi_tags=[
        {"name": "Salud", "description": "Verificación del estado del microservicio."},
        {"name": "Optimización", "description": "Optimización y refinamiento de rutas CVRP."},
    ],
    servers=[
        {"url": "http://127.0.0.1:8001", "description": "Servidor local"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Salud"], summary="Health check")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "ag-recolecta"}


app.include_router(optimizacion_router)
