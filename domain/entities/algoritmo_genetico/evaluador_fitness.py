from __future__ import annotations

import math

from domain.constants import COEF_GIRO_LLANTAS, DEPOSITO_ID
from domain.entities.algoritmo_genetico.cromosoma import Cromosoma
from domain.entities.algoritmo_genetico.resultado_fitness import ResultadoFitness
from domain.entities.algoritmo_genetico.ruta_camion import RutaCamion
from domain.entities.costos import MatrizCostos
from domain.entities.geografia import InstanciaVRP
from domain.entities.incidencias import ConfiguracionPenalizaciones, RegistroIncidencias


class EvaluadorFitness:
    def __init__(
        self,
        instancia: InstanciaVRP,
        matriz: MatrizCostos,
        peso_combustible: float,
        peso_llantas: float,
        penalizaciones: ConfiguracionPenalizaciones | None = None,
        incidencias: RegistroIncidencias | None = None,
    ) -> None:
        if not math.isclose(peso_combustible + peso_llantas, 1.0, rel_tol=1e-9):
            raise ValueError("peso_combustible + peso_llantas debe ser igual a 1")
        self.instancia = instancia
        self.matriz = matriz
        self.w1 = peso_combustible
        self.w2 = peso_llantas
        self.penalizaciones = penalizaciones or ConfiguracionPenalizaciones.por_defecto()
        self.incidencias = incidencias or RegistroIncidencias()
        self._demandas = instancia.mapa_demandas()
        self._puntos_requeridos = set(self._demandas.keys())

    def evaluar(self, cromosoma: Cromosoma) -> ResultadoFitness:
        combustible = 0.0
        llantas = 0.0
        factor_giro = 0.0
        pen_total = 0.0
        exceso_cap = 0.0

        for ruta in cromosoma.rutas:
            camion = self.instancia.flota.obtener(ruta.camion_id)
            carga = cromosoma.carga_camion(ruta.camion_id, self._demandas)
            if carga > camion.capacidad_kg:
                exceso = carga - camion.capacidad_kg
                exceso_cap += exceso
                pen_total += exceso * self.penalizaciones.capacidad_por_kg

            for origen, destino in ruta.tramos():
                arista = self.matriz.obtener(origen, destino)
                combustible += arista.combustible
                llantas += arista.llantas
                if arista.es_intratable:
                    pen_total += arista.combustible

            factor_giro += self._factor_giro_ruta(ruta)

            for punto_id in ruta.puntos_visita:
                pen_total += self.incidencias.penalizacion_por_punto(
                    punto_id, self.penalizaciones
                )

        asignados = cromosoma.puntos_asignados()
        sin_cubrir = len(self._puntos_requeridos - asignados)
        duplicados = len(cromosoma.todos_los_puntos()) - len(asignados)

        if sin_cubrir > 0:
            pen_total += sin_cubrir * self.penalizaciones.basura_no_recogible
        if duplicados > 0:
            pen_total += duplicados * self.penalizaciones.basura_no_recogible

        return ResultadoFitness(
            combustible_total=combustible,
            llantas_total=llantas,
            penalizaciones_total=pen_total,
            peso_combustible=self.w1,
            peso_llantas=self.w2,
            factor_giro_llantas=factor_giro,
            exceso_capacidad_kg=exceso_cap,
            puntos_sin_cubrir=sin_cubrir,
            puntos_duplicados=duplicados,
        )

    def _factor_giro_ruta(self, ruta: RutaCamion) -> float:
        tramos = ruta.tramos()
        if len(tramos) < 2:
            return 0.0

        extra = 0.0
        for idx in range(len(tramos) - 1):
            _, b = tramos[idx]
            b, c = tramos[idx + 1]
            if b == DEPOSITO_ID:
                continue
            if tramos[idx][0] == c:
                dist = self.matriz.obtener(tramos[idx][0], b).distancia_m
                extra += dist * COEF_GIRO_LLANTAS
        return extra
