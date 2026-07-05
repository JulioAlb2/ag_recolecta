"""Generación de la población inicial del algoritmo genético."""

from __future__ import annotations

import random
from copy import deepcopy

from domain.entities.algoritmo_genetico.configuracion_ag import ConfiguracionAG
from domain.entities.algoritmo_genetico.cromosoma import Cromosoma
from domain.entities.geografia import InstanciaVRP
from services.algoritmo_genetico.operadores_geneticos_cvrp import mutar, permutacion_a_cromosoma


def crear_permutacion_aleatoria(instancia: InstanciaVRP, rng: random.Random) -> list[str]:
    puntos = list(instancia.mapa_demandas().keys())
    rng.shuffle(puntos)
    return puntos


def crear_cromosoma_aleatorio(instancia: InstanciaVRP, rng: random.Random) -> Cromosoma:
    return permutacion_a_cromosoma(crear_permutacion_aleatoria(instancia, rng), instancia)


def crear_poblacion_inicial(
    instancia: InstanciaVRP,
    configuracion: ConfiguracionAG,
    rng: random.Random,
    semilla: Cromosoma | None = None,
) -> list[Cromosoma]:
    poblacion: list[Cromosoma] = []

    if semilla is not None:
        poblacion.append(deepcopy(semilla))
        elite_extra = max(1, configuracion.tamano_elite - 1)
        for _ in range(elite_extra):
            mutado = mutar(semilla, instancia, rng)
            poblacion.append(mutado)

    while len(poblacion) < configuracion.poblacion:
        poblacion.append(crear_cromosoma_aleatorio(instancia, rng))

    return poblacion[: configuracion.poblacion]
