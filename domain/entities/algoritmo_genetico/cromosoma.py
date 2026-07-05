from __future__ import annotations

from dataclasses import dataclass, field

from domain.entities.algoritmo_genetico.ruta_camion import RutaCamion


@dataclass(slots=True)
class Cromosoma:
    rutas: list[RutaCamion] = field(default_factory=list)
    generacion: int = 0

    @property
    def camiones_usados(self) -> int:
        return sum(1 for r in self.rutas if not r.esta_vacia)

    def todos_los_puntos(self) -> list[str]:
        puntos: list[str] = []
        for ruta in self.rutas:
            puntos.extend(ruta.puntos_visita)
        return puntos

    def puntos_asignados(self) -> set[str]:
        return set(self.todos_los_puntos())

    def carga_camion(self, camion_id: str, demandas: dict[str, float]) -> float:
        for ruta in self.rutas:
            if ruta.camion_id == camion_id:
                return sum(demandas.get(p, 0.0) for p in ruta.puntos_visita)
        return 0.0

    def cubre_todos(self, puntos_requeridos: set[str]) -> bool:
        return self.puntos_asignados() == puntos_requeridos

    def tiene_duplicados(self) -> bool:
        visitados = self.todos_los_puntos()
        return len(visitados) != len(set(visitados))
