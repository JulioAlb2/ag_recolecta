"""Motor principal del Algoritmo Genético multi-objetivo."""

from __future__ import annotations

import random
from copy import deepcopy

from domain.entities.algoritmo_genetico.configuracion_ag import ConfiguracionAG
from domain.entities.algoritmo_genetico.cromosoma import Cromosoma
from domain.entities.algoritmo_genetico.evaluador_fitness import EvaluadorFitness
from domain.entities.algoritmo_genetico.job_optimizacion import JobOptimizacion
from domain.entities.algoritmo_genetico.resultado_fitness import ResultadoFitness
from domain.entities.algoritmo_genetico.solucion_optimizada import SolucionOptimizada
from domain.entities.costos import MatrizCostos
from domain.entities.geografia import InstanciaVRP
from domain.entities.incidencias import RegistroIncidencias
from services.algoritmo_genetico.generador_poblacion_inicial import crear_poblacion_inicial
from services.algoritmo_genetico.operadores_geneticos_cvrp import crossover, mutar, torneo


class MotorAG:
    TOUR_SIZE = 3

    def __init__(self, semilla: int | None = None) -> None:
        self.rng = random.Random(semilla)

    def ejecutar(self, job: JobOptimizacion) -> SolucionOptimizada:
        if job.matriz is None:
            raise ValueError("El job requiere una matriz de costos construida")

        config = job.configuracion
        if config.semilla is not None:
            self.rng.seed(config.semilla)

        generaciones = config.generaciones_para_modo(job.modo)
        evaluador = self._crear_evaluador(job.instancia, job.matriz, config, job.incidencias)

        poblacion = crear_poblacion_inicial(
            job.instancia,
            config,
            self.rng,
            semilla=job.semilla_cromosoma,
        )
        fitnesses = [evaluador.evaluar(c) for c in poblacion]
        mejor_idx = min(range(len(fitnesses)), key=lambda i: fitnesses[i].fitness)

        for generacion in range(generaciones):
            job.generacion_actual = generacion + 1
            nueva_poblacion: list[Cromosoma] = []

            elite_count = config.tamano_elite
            ranking = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i].fitness)
            for idx in ranking[:elite_count]:
                nueva_poblacion.append(deepcopy(poblacion[idx]))

            while len(nueva_poblacion) < config.poblacion:
                padre_a = torneo(poblacion, fitnesses, self.TOUR_SIZE, self.rng)
                padre_b = torneo(poblacion, fitnesses, self.TOUR_SIZE, self.rng)

                if self.rng.random() < config.tasa_crossover:
                    hijo_a, hijo_b = crossover(padre_a, padre_b, job.instancia, self.rng)
                else:
                    hijo_a, hijo_b = deepcopy(padre_a), deepcopy(padre_b)

                if self.rng.random() < config.tasa_mutacion:
                    hijo_a = mutar(hijo_a, job.instancia, self.rng)
                if self.rng.random() < config.tasa_mutacion:
                    hijo_b = mutar(hijo_b, job.instancia, self.rng)

                nueva_poblacion.extend([hijo_a, hijo_b])

            poblacion = nueva_poblacion[: config.poblacion]
            fitnesses = [evaluador.evaluar(c) for c in poblacion]
            gen_mejor = min(range(len(fitnesses)), key=lambda i: fitnesses[i].fitness)
            if fitnesses[gen_mejor].fitness < fitnesses[mejor_idx].fitness:
                mejor_idx = gen_mejor

        solucion = SolucionOptimizada(
            cromosoma=deepcopy(poblacion[mejor_idx]),
            fitness=fitnesses[mejor_idx],
            matriz_version=job.matriz.version,
            generaciones_ejecutadas=generaciones,
            modo=job.modo,
        )
        job.registrar_mejor(solucion)
        return solucion

    @staticmethod
    def _crear_evaluador(
        instancia: InstanciaVRP,
        matriz: MatrizCostos,
        config: ConfiguracionAG,
        incidencias: RegistroIncidencias,
    ) -> EvaluadorFitness:
        return EvaluadorFitness(
            instancia=instancia,
            matriz=matriz,
            peso_combustible=config.pesos.combustible,
            peso_llantas=config.pesos.llantas,
            incidencias=incidencias,
        )
