from __future__ import annotations

from dataclasses import dataclass, field

from domain.entities.aprendizaje.track_segmento import TrackSegmento


@dataclass(slots=True)
class RegistroTracks:
    segmentos: list[TrackSegmento] = field(default_factory=list)

    def agregar(self, segmento: TrackSegmento) -> None:
        self.segmentos.append(segmento)

    def por_par(self, origen_id: str, destino_id: str) -> list[TrackSegmento]:
        return [
            s
            for s in self.segmentos
            if s.origen_id == origen_id and s.destino_id == destino_id
        ]

    def tiene_datos_suficientes(self, origen_id: str, destino_id: str, minimo: int = 3) -> bool:
        return len(self.por_par(origen_id, destino_id)) >= minimo

    def distancia_promedio(self, origen_id: str, destino_id: str) -> float | None:
        tramos = self.por_par(origen_id, destino_id)
        if not tramos:
            return None
        return sum(t.distancia_real_m for t in tramos) / len(tramos)

    def duracion_promedio(self, origen_id: str, destino_id: str) -> float | None:
        tramos = self.por_par(origen_id, destino_id)
        if not tramos:
            return None
        return sum(t.duracion_seg for t in tramos) / len(tramos)
