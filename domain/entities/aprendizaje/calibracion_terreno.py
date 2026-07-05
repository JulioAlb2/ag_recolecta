from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(slots=True)
class CalibracionTerreno:
    zona_id: str
    tipo_terreno_id: str
    factor_observado: float
    muestras: int = 1
    actualizado_en: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.factor_observado <= 0:
            raise ValueError("factor_observado debe ser positivo")
        if self.muestras < 1:
            raise ValueError("muestras debe ser al menos 1")

    def fusionar(self, nuevo_factor: float) -> CalibracionTerreno:
        total = self.factor_observado * self.muestras + nuevo_factor
        return CalibracionTerreno(
            zona_id=self.zona_id,
            tipo_terreno_id=self.tipo_terreno_id,
            factor_observado=total / (self.muestras + 1),
            muestras=self.muestras + 1,
        )
