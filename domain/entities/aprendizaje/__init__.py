"""Aprendizaje dinámico a partir de trazas GPS reales."""

from domain.entities.aprendizaje.calibracion_terreno import CalibracionTerreno
from domain.entities.aprendizaje.coordenada_gps import CoordenadaGPS
from domain.entities.aprendizaje.registro_tracks import RegistroTracks
from domain.entities.aprendizaje.track_segmento import TrackSegmento

__all__ = ["CalibracionTerreno", "CoordenadaGPS", "RegistroTracks", "TrackSegmento"]
