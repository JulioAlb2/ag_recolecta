"""Orquestación de jobs expuesta vía HTTP."""

from __future__ import annotations

from api.mappers.optimizacion_mapper import (
    a_configuracion_ag,
    a_incidencia,
    a_instancia_vrp,
    a_job_estado_response,
    a_optimizar_response,
    a_registro_incidencias,
)
from api.schemas.optimizacion import (
    IncidenciaEntrada,
    JobEstadoResponse,
    OptimizarRequest,
    OptimizarResponse,
)
from domain.entities.algoritmo_genetico.job_optimizacion import JobOptimizacion
from services.optimizacion import OptimizadorRutas


class JobNoEncontradoError(Exception):
    pass


class OptimizacionApiService:
    def __init__(self) -> None:
        self._optimizador = OptimizadorRutas()
        self._jobs: dict[str, JobOptimizacion] = {}

    def optimizar(self, request: OptimizarRequest) -> OptimizarResponse:
        instancia = a_instancia_vrp(request)
        configuracion = a_configuracion_ag(request.configuracion)
        incidencias = a_registro_incidencias(request.incidencias)

        job = self._optimizador.crear_job(
            instancia=instancia,
            configuracion=configuracion,
            incidencias=incidencias,
            ruta_id_backend=request.ruta_id_backend,
        )
        self._optimizador.construir_matriz(job)
        solucion = self._optimizador.ejecutar_ag(job)
        self._jobs[job.id] = job
        return a_optimizar_response(job, solucion)

    def refinar(self, job_id: str, incidencia: IncidenciaEntrada) -> OptimizarResponse:
        job = self._obtener_job(job_id)
        solucion = self._optimizador.refinar_por_incidencia(job, a_incidencia(incidencia))
        return a_optimizar_response(job, solucion)

    def obtener_estado(self, job_id: str) -> JobEstadoResponse:
        job = self._obtener_job(job_id)
        return a_job_estado_response(job)

    def _obtener_job(self, job_id: str) -> JobOptimizacion:
        job = self._jobs.get(job_id)
        if job is None:
            raise JobNoEncontradoError(f"Job no encontrado: {job_id}")
        return job
