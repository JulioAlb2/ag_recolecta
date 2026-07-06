"""Proveedores de elevación (SRTM raster o estimación regional)."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from pathlib import Path

from domain.entities.geografia.coordenada import Coordenada
from services.costos.satellite.config_satelite import ConfigSatelite

# Centro aproximado de Suchiapa para estimación sin raster
SUCHIAPA_LAT = 16.6257
SUCHIAPA_LON = -93.0997
ELEVACION_BASE_M = 820.0


class ProveedorElevacion(ABC):
    @abstractmethod
    def elevacion_m(self, coordenada: Coordenada) -> float:
        pass

    @property
    def disponible(self) -> bool:
        return True


class ProveedorElevacionEstimado(ProveedorElevacion):
    """
    Modelo DEM simplificado para Chiapas cuando no hay GeoTIFF SRTM.
    Combina elevación base, gradiente regional y variación local suave.
    """

    def elevacion_m(self, coordenada: Coordenada) -> float:
        dlat = (coordenada.lat - SUCHIAPA_LAT) * 111_000
        dlon = (coordenada.lon - SUCHIAPA_LON) * 111_000 * math.cos(math.radians(SUCHIAPA_LAT))
        distancia = math.hypot(dlat, dlon)

        pendiente_regional = distancia * 0.08
        variacion = math.sin(coordenada.lat * 120.0) * math.cos(coordenada.lon * 120.0) * 35.0

        return max(0.0, ELEVACION_BASE_M + pendiente_regional + variacion)


class ProveedorElevacionSRTM(ProveedorElevacion):
    """Lee elevación desde un GeoTIFF SRTM (requiere rasterio)."""

    def __init__(self, geotiff: Path) -> None:
        self.geotiff = geotiff
        self._dataset = None

    @property
    def disponible(self) -> bool:
        return self.geotiff.is_file()

    def _abrir(self):
        if self._dataset is None:
            import rasterio

            self._dataset = rasterio.open(self.geotiff)
        return self._dataset

    def elevacion_m(self, coordenada: Coordenada) -> float:
        ds = self._abrir()
        row, col = ds.index(coordenada.lon, coordenada.lat)
        valor = float(ds.read(1, window=((row, row + 1), (col, col + 1)))[0, 0])
        if valor < -500:
            raise ValueError(f"Elevación inválida en ({coordenada.lat}, {coordenada.lon})")
        return valor


def crear_proveedor_elevacion(config: ConfigSatelite) -> ProveedorElevacion:
    if config.tiene_raster_srtm:
        proveedor = ProveedorElevacionSRTM(config.srtm_geotiff)  # type: ignore[arg-type]
        if proveedor.disponible:
            return proveedor

    if config.usar_estimacion_sin_raster:
        return ProveedorElevacionEstimado()

    raise RuntimeError("No hay proveedor de elevación disponible (SRTM ni estimación)")


def calcular_pendiente_promedio(
    coordenadas: list[Coordenada],
    elevaciones: list[float],
    distancias_horizontales_m: list[float],
) -> float:
    """
    Pendiente media |Δelev|/distancia horizontal entre muestras consecutivas.
    """
    if len(coordenadas) < 2 or len(elevaciones) < 2:
        return 0.0

    pendientes: list[float] = []
    for i in range(len(coordenadas) - 1):
        dist = distancias_horizontales_m[i] if i < len(distancias_horizontales_m) else 0.0
        if dist <= 0:
            continue
        delta_elev = abs(elevaciones[i + 1] - elevaciones[i])
        pendientes.append(delta_elev / dist)

    if not pendientes:
        return 0.0
    return sum(pendientes) / len(pendientes)
