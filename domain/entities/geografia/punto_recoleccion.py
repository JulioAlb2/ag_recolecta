from __future__ import annotations

from dataclasses import dataclass

from domain.entities.geografia.coordenada import Coordenada
from domain.enums import FuentePunto, TipoPunto, ZonaGeografica


@dataclass(slots=True)
class PuntoRecoleccion:
    id: str
    coordenada: Coordenada
    basura_kg_estimada: float
    tipo: TipoPunto = TipoPunto.RESIDENCIAL
    zona: ZonaGeografica = ZonaGeografica.SUCHIAPA
    activo: bool = True
    fuente: FuentePunto = FuentePunto.CIUDADANO
    nombre: str | None = None
    punto_id_backend: int | None = None
    ruta_id_backend: int | None = None

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("El id del punto no puede estar vacío")
        if self.basura_kg_estimada < 0:
            raise ValueError("basura_kg_estimada no puede ser negativa")

    @property
    def demanda_kg(self) -> float:
        return self.basura_kg_estimada
