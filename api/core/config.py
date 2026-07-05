from __future__ import annotations

import os

APP_TITLE = "AG Recolecta API"
APP_DESCRIPTION = (
    "Microservicio de optimización de rutas con Algoritmo Genético "
    "para recolección de residuos en Suchiapa, Chiapas."
)
APP_VERSION = "0.1.0"
APP_HOST = os.getenv("AG_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("AG_PORT", "8001"))
