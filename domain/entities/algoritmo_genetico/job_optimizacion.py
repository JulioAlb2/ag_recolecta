from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from domain.entities.algoritmo_genetico.configuracion_ag import ConfiguracionAG
from domain.entities.algoritmo_genetico.cromosoma import Cromosoma
from domain.entities.algoritmo_genetico.solucion_optimizada import SolucionOptimizada
from domain.entities.costos import MatrizCostos
from domain.entities.geografia import InstanciaVRP
from domain.entities.incidencias import RegistroIncidencias
from domain.enums import EstadoJob, ModoOptimizacion


@dataclass(slots=True)
class JobOptimizacion:
    instancia: InstanciaVRP
    configuracion: ConfiguracionAG
    matriz: MatrizCostos | None = None
    incidencias: RegistroIncidencias = field(default_factory=RegistroIncidencias)
    modo: ModoOptimizacion = ModoOptimizacion.INICIAL
    estado: EstadoJob = EstadoJob.PENDIENTE
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    ruta_id_backend: int | None = None
    generacion_actual: int = 0
    mejor_solucion: SolucionOptimizada | None = None
    semilla_cromosoma: Cromosoma | None = None
    creado_en: datetime = field(default_factory=datetime.utcnow)
    actualizado_en: datetime = field(default_factory=datetime.utcnow)
    mensaje_error: str | None = None

    def marcar_estado(self, estado: EstadoJob) -> None:
        self.estado = estado
        self.actualizado_en = datetime.utcnow()

    def registrar_mejor(self, solucion: SolucionOptimizada) -> None:
        if (
            self.mejor_solucion is None
            or solucion.fitness.fitness < self.mejor_solucion.fitness.fitness
        ):
            self.mejor_solucion = solucion
            self.semilla_cromosoma = solucion.cromosoma
        self.actualizado_en = datetime.utcnow()

    def preparar_refinamiento(self) -> None:
        if self.mejor_solucion is None:
            raise RuntimeError("No hay solución previa para refinar")
        self.modo = ModoOptimizacion.REFINAMIENTO
        self.generacion_actual = 0
        self.marcar_estado(EstadoJob.REFINANDO)

    @property
    def listo_para_ag(self) -> bool:
        return (
            self.matriz is not None
            and self.matriz.completitud() >= 1.0
            and self.estado in (EstadoJob.PENDIENTE, EstadoJob.REFINANDO)
        )
