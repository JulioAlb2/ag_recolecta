from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from domain.entities.algoritmo_genetico.cromosoma import Cromosoma
from domain.entities.algoritmo_genetico.resultado_fitness import ResultadoFitness
from domain.enums import ModoOptimizacion


@dataclass(slots=True)
class SolucionOptimizada:
    cromosoma: Cromosoma
    fitness: ResultadoFitness
    matriz_version: int
    generaciones_ejecutadas: int
    modo: ModoOptimizacion
    calculada_en: datetime = field(default_factory=datetime.utcnow)

    @property
    def costo_total_estimado(self) -> float:
        return self.fitness.fitness
