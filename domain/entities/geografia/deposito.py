from __future__ import annotations

from dataclasses import dataclass

from domain.entities.geografia.coordenada import Coordenada
from domain.enums import ZonaGeografica


@dataclass(frozen=True, slots=True)
class Deposito:
    id: str
    coordenada: Coordenada
    nombre: str = "Base de operaciones"
    zona: ZonaGeografica = ZonaGeografica.SUCHIAPA

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("El id del depósito no puede estar vacío")
