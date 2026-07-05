from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from domain.entities.incidencias.configuracion_penalizaciones import ConfiguracionPenalizaciones
from domain.enums import TipoIncidencia


@dataclass(slots=True)
class Incidencia:
    id: str
    tipo: TipoIncidencia
    lat: float
    lon: float
    reportada_en: datetime
    conductor_id: int | None = None
    punto_id: str | None = None
    descripcion: str = ""
    radio_m: float = 0.0
    activa: bool = True
    incidencia_id_backend: int | None = None

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("El id de incidencia no puede estar vacío")
        if not (-90.0 <= self.lat <= 90.0):
            raise ValueError(f"Latitud fuera de rango: {self.lat}")
        if not (-180.0 <= self.lon <= 180.0):
            raise ValueError(f"Longitud fuera de rango: {self.lon}")
        if self.radio_m < 0:
            raise ValueError("radio_m no puede ser negativo")

    def penalizacion_base(self, config: ConfiguracionPenalizaciones | None = None) -> float:
        cfg = config or ConfiguracionPenalizaciones.por_defecto()
        return cfg.por_tipo(self.tipo)

    def afecta_punto(self, punto_id: str) -> bool:
        if not self.activa:
            return False
        if self.punto_id is not None:
            return self.punto_id == punto_id
        return False
