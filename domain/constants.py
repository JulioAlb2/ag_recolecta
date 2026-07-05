"""Constantes del modelo de costos y penalizaciones por defecto."""

from __future__ import annotations

from domain.enums import TipoIncidencia, TipoTerreno, ZonaGeografica

# Factores de terreno para combustible y llantas
FACTOR_TERRENO: dict[TipoTerreno, float] = {
    TipoTerreno.URBANO: 1.0,
    TipoTerreno.RURAL: 1.3,
    TipoTerreno.BOSQUE: 2.0,
    TipoTerreno.AGUA: 999.0,
}

# Multiplicador de distancia euclidiana por zona (brechas sin mapeo)
MULTIPLICADOR_DISTANCIA_ZONA: dict[ZonaGeografica, float] = {
    ZonaGeografica.SUCHIAPA: 1.0,
    ZonaGeografica.LAS_PALMAS: 1.4,
    ZonaGeografica.PACU: 1.6,
}

# Coeficientes del modelo de costos
COEF_PENDIENTE_COMBUSTIBLE = 0.5
COEF_PENDIENTE_LLANTAS = 0.3
COEF_GIRO_LLANTAS = 0.1

# Penalizaciones por defecto (fitness a minimizar)
PENALIZACION_VELORIO = 10_000.0
PENALIZACION_MANTENIMIENTO = 1_000.0
PENALIZACION_BASURA_NO_RECOGIBLE = 500.0
PENALIZACION_CAPACIDAD_POR_KG = 200.0

PENALIZACIONES_INCIDENCIA: dict[TipoIncidencia, float] = {
    TipoIncidencia.VELORIO: PENALIZACION_VELORIO,
    TipoIncidencia.MANTENIMIENTO: PENALIZACION_MANTENIMIENTO,
    TipoIncidencia.BASURA_NO_RECOGIBLE: PENALIZACION_BASURA_NO_RECOGIBLE,
}

# Umbral de arista intratable (agua u obstáculo permanente)
COSTO_INTRATABLE = 1_000_000.0

# Parámetros AG por defecto
POBLACION_DEFAULT = 100
GENERACIONES_INICIAL_DEFAULT = 300
GENERACIONES_REFINAMIENTO_DEFAULT = 100
ELITE_PORCENTAJE_DEFAULT = 0.10
TASA_MUTACION_DEFAULT = 0.15
TASA_CROSSOVER_DEFAULT = 0.80

# Capacidad estándar de camión recolector (kg)
CAPACIDAD_CAMION_DEFAULT_KG = 1_000.0

# ID reservado del depósito/base en el AG
DEPOSITO_ID = "DEPOT"
