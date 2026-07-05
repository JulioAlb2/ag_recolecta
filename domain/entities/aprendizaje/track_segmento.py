from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from domain.entities.aprendizaje.coordenada_gps import CoordenadaGPS
from domain.enums import FuenteCosto


@dataclass(slots=True)
class TrackSegmento:
    origen_id: str
    destino_id: str
    distancia_real_m: float
    duracion_seg: float
    camion_id: str
    conductor_id: int | None = None
    combustible_litros: float | None = None
    traza: list[CoordenadaGPS] = field(default_factory=list)
    completado_en: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.distancia_real_m < 0:
            raise ValueError("distancia_real_m no puede ser negativa")
        if self.duracion_seg < 0:
            raise ValueError("duracion_seg no puede ser negativa")

    @property
    def velocidad_promedio_ms(self) -> float:
        if self.duracion_seg == 0:
            return 0.0
        return self.distancia_real_m / self.duracion_seg

    @property
    def fuente_costo(self) -> FuenteCosto:
        return FuenteCosto.GPS
