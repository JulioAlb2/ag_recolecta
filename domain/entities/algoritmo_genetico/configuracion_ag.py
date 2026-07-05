from __future__ import annotations

from dataclasses import dataclass, field

from domain.constants import (
    ELITE_PORCENTAJE_DEFAULT,
    GENERACIONES_INICIAL_DEFAULT,
    GENERACIONES_REFINAMIENTO_DEFAULT,
    POBLACION_DEFAULT,
    TASA_CROSSOVER_DEFAULT,
    TASA_MUTACION_DEFAULT,
)
from domain.entities.algoritmo_genetico.pesos_objetivo import PesosObjetivo
from domain.enums import ModoOptimizacion


@dataclass(slots=True)
class ConfiguracionAG:
    pesos: PesosObjetivo = field(default_factory=PesosObjetivo.equilibrado)
    poblacion: int = POBLACION_DEFAULT
    generaciones: int = GENERACIONES_INICIAL_DEFAULT
    generaciones_refinamiento: int = GENERACIONES_REFINAMIENTO_DEFAULT
    elite_porcentaje: float = ELITE_PORCENTAJE_DEFAULT
    tasa_mutacion: float = TASA_MUTACION_DEFAULT
    tasa_crossover: float = TASA_CROSSOVER_DEFAULT
    semilla: int | None = None

    def __post_init__(self) -> None:
        if self.poblacion < 2:
            raise ValueError("poblacion debe ser al menos 2")
        if self.generaciones < 1:
            raise ValueError("generaciones debe ser al menos 1")
        if not (0.0 < self.elite_porcentaje < 1.0):
            raise ValueError("elite_porcentaje debe estar entre 0 y 1")
        if not (0.0 <= self.tasa_mutacion <= 1.0):
            raise ValueError("tasa_mutacion debe estar entre 0 y 1")
        if not (0.0 <= self.tasa_crossover <= 1.0):
            raise ValueError("tasa_crossover debe estar entre 0 y 1")

    @property
    def tamano_elite(self) -> int:
        return max(1, int(self.poblacion * self.elite_porcentaje))

    def generaciones_para_modo(self, modo: ModoOptimizacion) -> int:
        if modo == ModoOptimizacion.REFINAMIENTO:
            return self.generaciones_refinamiento
        return self.generaciones
