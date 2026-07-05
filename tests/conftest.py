"""Fixtures compartidos para tests."""

from __future__ import annotations

from domain.constants import DEPOSITO_ID
from domain.entities.algoritmo_genetico.configuracion_ag import ConfiguracionAG
from domain.entities.geografia.camion import Camion
from domain.entities.geografia.coordenada import Coordenada
from domain.entities.geografia.deposito import Deposito
from domain.entities.geografia.flota import Flota
from domain.entities.geografia.instancia_vrp import InstanciaVRP
from domain.entities.geografia.punto_recoleccion import PuntoRecoleccion
from domain.enums import ZonaGeografica

# Coordenadas aproximadas en Suchiapa, Chiapas
BASE = Coordenada(lat=16.6257, lon=-93.0997)


def instancia_demo(num_puntos: int = 6) -> InstanciaVRP:
    deposito = Deposito(id=DEPOSITO_ID, coordenada=BASE, zona=ZonaGeografica.SUCHIAPA)
    puntos = [
        PuntoRecoleccion(
            id=f"P{i}",
            coordenada=Coordenada(lat=BASE.lat + 0.001 * i, lon=BASE.lon + 0.001 * i),
            basura_kg_estimada=100.0 + i * 10,
            zona=ZonaGeografica.SUCHIAPA,
        )
        for i in range(1, num_puntos + 1)
    ]
    flota = Flota(camiones=[Camion(id="C1", capacidad_kg=1000.0)])
    return InstanciaVRP(deposito=deposito, puntos=puntos, flota=flota)


def configuracion_rapida() -> ConfiguracionAG:
    return ConfiguracionAG(poblacion=20, generaciones=15, generaciones_refinamiento=10, semilla=42)
