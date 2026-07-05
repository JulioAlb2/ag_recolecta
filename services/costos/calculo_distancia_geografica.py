"""Cálculo de distancias y factores geográficos para la matriz de costos."""

from __future__ import annotations

import math

from domain.constants import MULTIPLICADOR_DISTANCIA_ZONA
from domain.entities.geografia.coordenada import Coordenada
from domain.enums import TipoTerreno, ZonaGeografica

EARTH_RADIUS_M = 6_371_000.0


def haversine_m(a: Coordenada, b: Coordenada) -> float:
    lat1, lon1 = math.radians(a.lat), math.radians(a.lon)
    lat2, lon2 = math.radians(b.lat), math.radians(b.lon)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def multiplicador_zona(zona_a: ZonaGeografica, zona_b: ZonaGeografica) -> float:
    """Usa el peor multiplicador entre ambas zonas (tramo conservador)."""
    return max(MULTIPLICADOR_DISTANCIA_ZONA[zona_a], MULTIPLICADOR_DISTANCIA_ZONA[zona_b])


def tipo_terreno_por_zona(zona: ZonaGeografica) -> TipoTerreno:
    if zona == ZonaGeografica.SUCHIAPA:
        return TipoTerreno.URBANO
    return TipoTerreno.RURAL
