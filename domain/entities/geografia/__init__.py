"""Puntos, flota e instancia del problema VRP."""

from domain.entities.geografia.camion import Camion
from domain.entities.geografia.coordenada import Coordenada
from domain.entities.geografia.deposito import Deposito
from domain.entities.geografia.flota import Flota
from domain.entities.geografia.instancia_vrp import InstanciaVRP
from domain.entities.geografia.punto_recoleccion import PuntoRecoleccion

__all__ = [
    "Camion",
    "Coordenada",
    "Deposito",
    "Flota",
    "InstanciaVRP",
    "PuntoRecoleccion",
]
