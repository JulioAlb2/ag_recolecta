"""Operadores genéticos (crossover, mutación, selección) para el CVRP."""

from __future__ import annotations

import random
from copy import deepcopy

from domain.entities.algoritmo_genetico.cromosoma import Cromosoma
from domain.entities.algoritmo_genetico.ruta_camion import RutaCamion
from domain.entities.algoritmo_genetico.resultado_fitness import ResultadoFitness
from domain.entities.geografia import InstanciaVRP


def cromosoma_a_permutacion(cromosoma: Cromosoma) -> list[str]:
    return cromosoma.todos_los_puntos()


def permutacion_a_cromosoma(permutacion: list[str], instancia: InstanciaVRP) -> Cromosoma:
    camiones = instancia.flota.camiones_disponibles()
    if not camiones:
        raise ValueError("La flota no tiene camiones disponibles")

    demandas = instancia.mapa_demandas()
    rutas: list[RutaCamion] = []
    idx_camion = 0
    carga = 0.0
    ruta_actual = RutaCamion(camion_id=camiones[idx_camion].id)

    for punto_id in permutacion:
        demanda = demandas[punto_id]
        capacidad = camiones[idx_camion].capacidad_kg

        if carga + demanda > capacidad and ruta_actual.secuencia:
            rutas.append(ruta_actual)
            idx_camion = min(idx_camion + 1, len(camiones) - 1)
            carga = 0.0
            ruta_actual = RutaCamion(camion_id=camiones[idx_camion].id)

        ruta_actual.secuencia.append(punto_id)
        carga += demanda

    rutas.append(ruta_actual)

    ids_con_ruta = {r.camion_id for r in rutas}
    for camion in camiones:
        if camion.id not in ids_con_ruta:
            rutas.append(RutaCamion(camion_id=camion.id))

    return Cromosoma(rutas=rutas)


def torneo(
    poblacion: list[Cromosoma],
    fitnesses: list[ResultadoFitness],
    k: int,
    rng: random.Random,
) -> Cromosoma:
    indices = rng.sample(range(len(poblacion)), k=min(k, len(poblacion)))
    mejor_idx = min(indices, key=lambda i: fitnesses[i].fitness)
    return deepcopy(poblacion[mejor_idx])


def ox_crossover(
    permutacion_a: list[str],
    permutacion_b: list[str],
    rng: random.Random,
) -> list[str]:
    n = len(permutacion_a)
    if n <= 2:
        return permutacion_a[:]

    inicio, fin = sorted(rng.sample(range(n), 2))
    hijo: list[str | None] = [None] * n
    segmento = permutacion_a[inicio : fin + 1]
    hijo[inicio : fin + 1] = segmento
    usados = set(segmento)

    posiciones = list(range(fin + 1, n)) + list(range(0, inicio))
    restantes = [p for p in permutacion_b if p not in usados]
    for pos, punto in zip(posiciones, restantes):
        hijo[pos] = punto

    return [p for p in hijo if p is not None]


def crossover(
    padre_a: Cromosoma,
    padre_b: Cromosoma,
    instancia: InstanciaVRP,
    rng: random.Random,
) -> tuple[Cromosoma, Cromosoma]:
    perm_a = cromosoma_a_permutacion(padre_a)
    perm_b = cromosoma_a_permutacion(padre_b)
    puntos = list(instancia.mapa_demandas().keys())

    if len(perm_a) != len(puntos) or len(perm_b) != len(puntos):
        perm_a = puntos[:]
        rng.shuffle(perm_a)
        perm_b = puntos[:]
        rng.shuffle(perm_b)

    hijo_perm = ox_crossover(perm_a, perm_b, rng)
    hijo2_perm = ox_crossover(perm_b, perm_a, rng)
    return (
        permutacion_a_cromosoma(hijo_perm, instancia),
        permutacion_a_cromosoma(hijo2_perm, instancia),
    )


def mutar(
    cromosoma: Cromosoma,
    instancia: InstanciaVRP,
    rng: random.Random,
) -> Cromosoma:
    perm = cromosoma_a_permutacion(cromosoma)
    if len(perm) < 2:
        return deepcopy(cromosoma)

    op = rng.choice(("swap", "invert", "shuffle"))
    i, j = rng.sample(range(len(perm)), 2)

    if op == "swap":
        perm[i], perm[j] = perm[j], perm[i]
    elif op == "invert":
        if i > j:
            i, j = j, i
        perm[i : j + 1] = reversed(perm[i : j + 1])
    else:
        rng.shuffle(perm)

    return permutacion_a_cromosoma(perm, instancia)
