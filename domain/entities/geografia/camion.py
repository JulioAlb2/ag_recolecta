from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Camion:
    id: str
    capacidad_kg: float
    placa: str | None = None
    camion_id_backend: int | None = None
    disponible: bool = True

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("El id del camión no puede estar vacío")
        if self.capacidad_kg <= 0:
            raise ValueError("capacidad_kg debe ser mayor que cero")
