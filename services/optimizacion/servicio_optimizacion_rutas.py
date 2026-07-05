"""Orquestación del flujo completo de optimización de rutas."""

from __future__ import annotations

from domain.entities.algoritmo_genetico.configuracion_ag import ConfiguracionAG
from domain.entities.algoritmo_genetico.job_optimizacion import JobOptimizacion
from domain.entities.algoritmo_genetico.solucion_optimizada import SolucionOptimizada
from domain.entities.aprendizaje import RegistroTracks
from domain.entities.geografia import InstanciaVRP
from domain.entities.incidencias import Incidencia, RegistroIncidencias
from domain.enums import EstadoJob
from services.algoritmo_genetico.motor_algoritmo_genetico import MotorAG
from services.costos.constructor_matriz_costos import ConstructorMatriz


class OptimizadorRutas:
    """Coordina construcción de matriz, AG y refinamiento por incidencias."""

    def __init__(
        self,
        tracks: RegistroTracks | None = None,
        semilla_ag: int | None = None,
    ) -> None:
        self.constructor = ConstructorMatriz(tracks)
        self.motor = MotorAG(semilla=semilla_ag)

    def crear_job(
        self,
        instancia: InstanciaVRP,
        configuracion: ConfiguracionAG | None = None,
        incidencias: RegistroIncidencias | None = None,
        ruta_id_backend: int | None = None,
    ) -> JobOptimizacion:
        return JobOptimizacion(
            instancia=instancia,
            configuracion=configuracion or ConfiguracionAG(),
            incidencias=incidencias or RegistroIncidencias(),
            ruta_id_backend=ruta_id_backend,
        )

    def construir_matriz(self, job: JobOptimizacion) -> JobOptimizacion:
        job.marcar_estado(EstadoJob.CONSTRUYENDO_MATRIZ)
        try:
            job.matriz = self.constructor.construir(job.instancia)
            job.marcar_estado(EstadoJob.PENDIENTE)
        except Exception as exc:
            job.mensaje_error = str(exc)
            job.marcar_estado(EstadoJob.ERROR)
            raise
        return job

    def ejecutar_ag(self, job: JobOptimizacion) -> SolucionOptimizada:
        if job.matriz is None:
            self.construir_matriz(job)

        if not job.listo_para_ag:
            raise RuntimeError(f"Job no listo para AG (estado={job.estado.value})")

        job.marcar_estado(EstadoJob.EJECUTANDO_AG)
        try:
            solucion = self.motor.ejecutar(job)
            job.marcar_estado(EstadoJob.COMPLETADO)
            return solucion
        except Exception as exc:
            job.mensaje_error = str(exc)
            job.marcar_estado(EstadoJob.ERROR)
            raise

    def optimizar(
        self,
        instancia: InstanciaVRP,
        configuracion: ConfiguracionAG | None = None,
        incidencias: RegistroIncidencias | None = None,
    ) -> tuple[JobOptimizacion, SolucionOptimizada]:
        job = self.crear_job(instancia, configuracion, incidencias)
        self.construir_matriz(job)
        solucion = self.ejecutar_ag(job)
        return job, solucion

    def registrar_incidencia(
        self,
        job: JobOptimizacion,
        incidencia: Incidencia,
    ) -> JobOptimizacion:
        job.incidencias.agregar(incidencia)

        if job.matriz is not None and incidencia.punto_id is not None:
            pares = self._pares_afectados(job, incidencia.punto_id)
            self.constructor.actualizar_pares(job.matriz, job.instancia, pares)

        return job

    def refinar(self, job: JobOptimizacion) -> SolucionOptimizada:
        job.preparar_refinamiento()
        return self.ejecutar_ag(job)

    def refinar_por_incidencia(
        self,
        job: JobOptimizacion,
        incidencia: Incidencia,
    ) -> SolucionOptimizada:
        self.registrar_incidencia(job, incidencia)
        return self.refinar(job)

    @staticmethod
    def _pares_afectados(job: JobOptimizacion, punto_id: str) -> list[tuple[str, str]]:
        if job.matriz is None:
            return []
        nodos = job.matriz.nodos
        pares: list[tuple[str, str]] = []
        for nodo in nodos:
            if nodo != punto_id:
                pares.append((nodo, punto_id))
                pares.append((punto_id, nodo))
        return pares
