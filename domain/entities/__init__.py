"""Entidades del dominio del Algoritmo Genético."""

from domain.entities.algoritmo_genetico import (
    ConfiguracionAG,
    Cromosoma,
    EvaluadorFitness,
    JobOptimizacion,
    PesosObjetivo,
    ResultadoFitness,
    RutaCamion,
    SolucionOptimizada,
)
from domain.entities.aprendizaje import (
    CalibracionTerreno,
    CoordenadaGPS,
    RegistroTracks,
    TrackSegmento,
)
from domain.entities.costos import CostoArista, MatrizCostos
from domain.entities.geografia import (
    Camion,
    Coordenada,
    Deposito,
    Flota,
    InstanciaVRP,
    PuntoRecoleccion,
)
from domain.entities.incidencias import (
    ConfiguracionPenalizaciones,
    Incidencia,
    RegistroIncidencias,
)

__all__ = [
    "CalibracionTerreno",
    "Camion",
    "ConfiguracionAG",
    "ConfiguracionPenalizaciones",
    "Coordenada",
    "CoordenadaGPS",
    "CostoArista",
    "Cromosoma",
    "Deposito",
    "EvaluadorFitness",
    "Flota",
    "Incidencia",
    "InstanciaVRP",
    "JobOptimizacion",
    "MatrizCostos",
    "PesosObjetivo",
    "PuntoRecoleccion",
    "RegistroIncidencias",
    "RegistroTracks",
    "ResultadoFitness",
    "RutaCamion",
    "SolucionOptimizada",
    "TrackSegmento",
]
