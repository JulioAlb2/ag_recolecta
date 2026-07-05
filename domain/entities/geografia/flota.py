from __future__ import annotations

from dataclasses import dataclass, field

from domain.entities.geografia.camion import Camion


@dataclass(slots=True)
class Flota:
    camiones: list[Camion] = field(default_factory=list)

    def __post_init__(self) -> None:
        ids = [c.id for c in self.camiones]
        if len(ids) != len(set(ids)):
            raise ValueError("IDs de camión duplicados en la flota")

    @property
    def cantidad(self) -> int:
        return len(self.camiones)

    @property
    def capacidad_total_kg(self) -> float:
        return sum(c.capacidad_kg for c in self.camiones if c.disponible)

    def camiones_disponibles(self) -> list[Camion]:
        return [c for c in self.camiones if c.disponible]

    def obtener(self, camion_id: str) -> Camion:
        for camion in self.camiones:
            if camion.id == camion_id:
                return camion
        raise KeyError(f"Camión no encontrado: {camion_id}")
