"""Enumeraciones del dominio de optimización de rutas."""

from __future__ import annotations

from enum import Enum


class ZonaGeografica(str, Enum):
    """Comunidades de operación en Chiapas."""

    SUCHIAPA = "suchiapa"
    LAS_PALMAS = "las_palmas"
    PACU = "pacu"


class TipoPunto(str, Enum):
    """Tipo estimado de punto de recolección (sin datos de calle)."""

    RESIDENCIAL = "residencial"
    COMERCIAL = "comercial"
    ESCUELA = "escuela"


class FuentePunto(str, Enum):
    """Origen del registro del punto."""

    CIUDADANO = "ciudadano"
    ADMIN = "admin"
    INFERIDO = "inferido"


class TipoTerreno(str, Enum):
    """Cobertura de suelo predominante en un tramo."""

    URBANO = "urbano"
    RURAL = "rural"
    BOSQUE = "bosque"
    AGUA = "agua"


class FuenteCosto(str, Enum):
    """
    Fuente de la estimación de costo entre dos nodos.
    Prioridad en cascada: GPS > OSRM/externo > satélite > euclidiano.
    """

    GPS = "gps"
    OSRM = "osrm"
    MAPBOX = "mapbox"
    GOOGLE = "google"
    SATELITE = "satellite"
    EUCLIDIANO = "euclidean"


class TipoIncidencia(str, Enum):
    """Incidencias reportadas por conductores que afectan la optimización."""

    VELORIO = "velorio"
    MANTENIMIENTO = "mantenimiento"
    BASURA_NO_RECOGIBLE = "basura_no_recogible"


class EstadoJob(str, Enum):
    """Estados del ciclo de vida de un job de optimización."""

    PENDIENTE = "pendiente"
    CONSTRUYENDO_MATRIZ = "construyendo_matriz"
    EJECUTANDO_AG = "ejecutando_ag"
    REFINANDO = "refinando"
    COMPLETADO = "completado"
    ERROR = "error"
    CANCELADO = "cancelado"


class ModoOptimizacion(str, Enum):
    """Modo de ejecución del algoritmo genético."""

    INICIAL = "inicial"
    REFINAMIENTO = "refinamiento"
