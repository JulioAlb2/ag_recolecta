from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from domain.entities.geografia.deposito import Deposito
from domain.entities.geografia.flota import Flota
from domain.entities.geografia.punto_recoleccion import PuntoRecoleccion


@dataclass(slots=True)
class InstanciaVRP:
    deposito: Deposito
    puntos: list[PuntoRecoleccion]
    flota: Flota
    creado_en: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        ids = [p.id for p in self.puntos]
        if len(ids) != len(set(ids)):
            raise ValueError("IDs de punto duplicados en la instancia")
        if self.deposito.id in ids:
            raise ValueError("El depósito no puede coincidir con un punto de recolección")

    @property
    def puntos_activos(self) -> list[PuntoRecoleccion]:
        return [p for p in self.puntos if p.activo]

    @property
    def demanda_total_kg(self) -> float:
        return sum(p.demanda_kg for p in self.puntos_activos)

    @property
    def es_factible_por_capacidad(self) -> bool:
        return self.demanda_total_kg <= self.flota.capacidad_total_kg

    def indice_nodos(self) -> list[str]:
        return [self.deposito.id, *[p.id for p in self.puntos_activos]]

    def obtener_punto(self, punto_id: str) -> PuntoRecoleccion:
        for punto in self.puntos:
            if punto.id == punto_id:
                return punto
        raise KeyError(f"Punto no encontrado: {punto_id}")

    def mapa_demandas(self) -> dict[str, float]:
        return {p.id: p.demanda_kg for p in self.puntos_activos}
