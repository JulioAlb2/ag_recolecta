from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ResultadoFitness:
    combustible_total: float
    llantas_total: float
    penalizaciones_total: float
    peso_combustible: float
    peso_llantas: float
    factor_giro_llantas: float = 0.0
    exceso_capacidad_kg: float = 0.0
    puntos_sin_cubrir: int = 0
    puntos_duplicados: int = 0

    @property
    def fitness(self) -> float:
        return (
            self.peso_combustible * self.combustible_total
            + self.peso_llantas * (self.llantas_total + self.factor_giro_llantas)
            + self.penalizaciones_total
        )

    @property
    def es_factible(self) -> bool:
        return (
            self.penalizaciones_total == 0.0
            and self.puntos_sin_cubrir == 0
            and self.puntos_duplicados == 0
            and self.exceso_capacidad_kg == 0.0
        )
