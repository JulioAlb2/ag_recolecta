"""Configuración de la capa satelital (SRTM + cobertura de suelo)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ConfigSatelite:
    srtm_geotiff: Path | None
    landcover_geotiff: Path | None
    muestras_por_segmento: int
    usar_estimacion_sin_raster: bool

    @classmethod
    def desde_entorno(cls) -> ConfigSatelite:
        srtm = os.getenv("SRTM_GEOTIFF_PATH")
        landcover = os.getenv("LANDCOVER_GEOTIFF_PATH")
        muestras = int(os.getenv("SATELITE_MUESTRAS_SEGMENTO", "12"))
        usar_estimacion = os.getenv("SATELITE_USAR_ESTIMACION", "true").lower() in {
            "1",
            "true",
            "yes",
        }

        return cls(
            srtm_geotiff=Path(srtm) if srtm else None,
            landcover_geotiff=Path(landcover) if landcover else None,
            muestras_por_segmento=max(2, muestras),
            usar_estimacion_sin_raster=usar_estimacion,
        )

    @property
    def tiene_raster_srtm(self) -> bool:
        return self.srtm_geotiff is not None and self.srtm_geotiff.is_file()

    @property
    def tiene_raster_landcover(self) -> bool:
        return self.landcover_geotiff is not None and self.landcover_geotiff.is_file()
