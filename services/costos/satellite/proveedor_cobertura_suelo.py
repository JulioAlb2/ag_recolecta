"""Proveedores de cobertura de suelo (land cover raster o estimación por zona)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections import Counter
from pathlib import Path

from domain.entities.geografia.coordenada import Coordenada
from domain.enums import TipoTerreno, ZonaGeografica
from services.costos.calculo_distancia_geografica import tipo_terreno_por_zona
from services.costos.satellite.config_satelite import ConfigSatelite

# Esri Land Cover 10m (2023) — códigos simplificados → TipoTerreno
ESRI_LANDCOVER_A_TERRAIN: dict[int, TipoTerreno] = {
    1: TipoTerreno.URBANO,
    2: TipoTerreno.URBANO,
    4: TipoTerreno.URBANO,
    5: TipoTerreno.RURAL,
    6: TipoTerreno.RURAL,
    7: TipoTerreno.RURAL,
    8: TipoTerreno.RURAL,
    9: TipoTerreno.RURAL,
    10: TipoTerreno.RURAL,
    11: TipoTerreno.BOSQUE,
    12: TipoTerreno.BOSQUE,
    13: TipoTerreno.RURAL,
    14: TipoTerreno.AGUA,
    15: TipoTerreno.RURAL,
    16: TipoTerreno.RURAL,
    17: TipoTerreno.RURAL,
}

ORDEN_TERRENO = {
    TipoTerreno.URBANO: 1,
    TipoTerreno.RURAL: 2,
    TipoTerreno.BOSQUE: 3,
    TipoTerreno.AGUA: 4,
}


class ProveedorCoberturaSuelo(ABC):
    @abstractmethod
    def tipo_terreno(self, coordenada: Coordenada) -> TipoTerreno:
        pass

    @property
    def disponible(self) -> bool:
        return True


class ProveedorCoberturaPorZona(ProveedorCoberturaSuelo):
    """
    Estima cobertura predominante según zona geográfica y coordenadas.
    Usado cuando no hay raster Esri/Sentinel disponible.
    """

    def __init__(self, zona_referencia: ZonaGeografica) -> None:
        self.zona_referencia = zona_referencia

    def tipo_terreno(self, coordenada: Coordenada) -> TipoTerreno:
        base = tipo_terreno_por_zona(self.zona_referencia)

        if self.zona_referencia == ZonaGeografica.SUCHIAPA:
            return base

        # Zonas rurales con variación local (bosque/agua en microzonas)
        lat_frac = abs(coordenada.lat * 1000) % 10
        lon_frac = abs(coordenada.lon * 1000) % 10

        if lat_frac > 7 and lon_frac > 7:
            return TipoTerreno.BOSQUE
        if lat_frac < 1 and lon_frac < 1:
            return TipoTerreno.AGUA

        return TipoTerreno.RURAL


class ProveedorCoberturaRaster(ProveedorCoberturaSuelo):
    """Lee cobertura de suelo desde GeoTIFF (Esri Land Cover u otro)."""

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

    def tipo_terreno(self, coordenada: Coordenada) -> TipoTerreno:
        ds = self._abrir()
        row, col = ds.index(coordenada.lon, coordenada.lat)
        codigo = int(ds.read(1, window=((row, row + 1), (col, col + 1)))[0, 0])
        return ESRI_LANDCOVER_A_TERRAIN.get(codigo, TipoTerreno.RURAL)


def crear_proveedor_cobertura(
    config: ConfigSatelite,
    zona_origen: ZonaGeografica,
    zona_destino: ZonaGeografica,
) -> ProveedorCoberturaSuelo:
    if config.tiene_raster_landcover:
        proveedor = ProveedorCoberturaRaster(config.landcover_geotiff)  # type: ignore[arg-type]
        if proveedor.disponible:
            return proveedor

    zona = zona_origen if ORDEN_TERRENO[tipo_terreno_por_zona(zona_origen)] >= ORDEN_TERRENO[
        tipo_terreno_por_zona(zona_destino)
    ] else zona_destino
    return ProveedorCoberturaPorZona(zona)


def tipo_terreno_predominante(tipos: list[TipoTerreno]) -> TipoTerreno:
    """Moda del tramo; ante empate usa el terreno más restrictivo (mayor costo)."""
    if not tipos:
        return TipoTerreno.RURAL

    conteo = Counter(tipos)
    max_freq = max(conteo.values())
    candidatos = [t for t, n in conteo.items() if n == max_freq]
    return max(candidatos, key=lambda t: ORDEN_TERRENO[t])
