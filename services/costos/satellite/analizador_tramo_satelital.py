"""Análisis satelital de un tramo entre dos nodos."""

from __future__ import annotations

from dataclasses import dataclass

from domain.entities.geografia.coordenada import Coordenada
from domain.enums import FuenteCosto, TipoTerreno, ZonaGeografica
from services.costos.calculo_distancia_geografica import haversine_m, multiplicador_zona
from services.costos.satellite.config_satelite import ConfigSatelite
from services.costos.satellite.muestreo_segmento import interpolar_segmento
from services.costos.satellite.proveedor_cobertura_suelo import (
    crear_proveedor_cobertura,
    tipo_terreno_predominante,
)
from services.costos.satellite.proveedor_elevacion import (
    calcular_pendiente_promedio,
    crear_proveedor_elevacion,
)


@dataclass(frozen=True, slots=True)
class ResultadoTramoSatelital:
    distancia_m: float
    pendiente_promedio: float
    tipo_terreno: TipoTerreno
    fuente: FuenteCosto
    distancia_3d_m: float
    muestras: int


class AnalizadorTramoSatelital:
    """
    Pipeline satelital:
      1. Muestrea el segmento geodésico
      2. Consulta elevación (SRTM o estimado)
      3. Consulta cobertura de suelo (raster o por zona)
      4. Calcula pendiente y distancia 3D
    """

    def __init__(self, config: ConfigSatelite | None = None) -> None:
        self.config = config or ConfigSatelite.desde_entorno()
        try:
            self._elevacion = crear_proveedor_elevacion(self.config)
        except RuntimeError:
            self._elevacion = None

    @property
    def disponible(self) -> bool:
        return self._elevacion is not None

    def analizar(
        self,
        origen: Coordenada,
        destino: Coordenada,
        zona_origen: ZonaGeografica,
        zona_destino: ZonaGeografica,
    ) -> ResultadoTramoSatelital:
        if self._elevacion is None:
            raise RuntimeError("Capa satelital no disponible")

        muestras = interpolar_segmento(origen, destino, self.config.muestras_por_segmento)
        elevaciones = [self._elevacion.elevacion_m(p) for p in muestras]

        cobertura = crear_proveedor_cobertura(self.config, zona_origen, zona_destino)
        tipos = [cobertura.tipo_terreno(p) for p in muestras]
        tipo_terreno = tipo_terreno_predominante(tipos)

        distancias_horiz: list[float] = []
        distancia_3d = 0.0
        for i in range(len(muestras) - 1):
            horiz = haversine_m(muestras[i], muestras[i + 1])
            distancias_horiz.append(horiz)
            delta_elev = elevaciones[i + 1] - elevaciones[i]
            distancia_3d += (horiz**2 + delta_elev**2) ** 0.5

        pendiente = calcular_pendiente_promedio(muestras, elevaciones, distancias_horiz)

        distancia_horizontal = haversine_m(origen, destino)
        distancia_horizontal *= multiplicador_zona(zona_origen, zona_destino)

        # Distancia efectiva: mayor entre horizontal ajustada y recorrido 3D
        distancia_efectiva = max(distancia_horizontal, distancia_3d)

        fuente = FuenteCosto.SATELITE
        if self.config.tiene_raster_srtm or self.config.tiene_raster_landcover:
            fuente = FuenteCosto.SATELITE
        elif self.config.usar_estimacion_sin_raster:
            fuente = FuenteCosto.SATELITE

        return ResultadoTramoSatelital(
            distancia_m=distancia_efectiva,
            pendiente_promedio=pendiente,
            tipo_terreno=tipo_terreno,
            fuente=fuente,
            distancia_3d_m=distancia_3d,
            muestras=len(muestras),
        )
