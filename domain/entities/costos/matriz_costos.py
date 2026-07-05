from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from domain.entities.costos.costo_arista import CostoArista


@dataclass(slots=True)
class MatrizCostos:
    nodos: list[str]
    aristas: dict[tuple[str, str], CostoArista] = field(default_factory=dict)
    generada_en: datetime = field(default_factory=datetime.utcnow)
    version: int = 1

    def __post_init__(self) -> None:
        if not self.nodos:
            raise ValueError("La matriz requiere al menos un nodo (depósito)")
        if len(self.nodos) != len(set(self.nodos)):
            raise ValueError("IDs de nodo duplicados en la matriz")

    @property
    def tamano(self) -> int:
        return len(self.nodos)

    def indice(self, nodo_id: str) -> int:
        try:
            return self.nodos.index(nodo_id)
        except ValueError as exc:
            raise KeyError(f"Nodo no presente en matriz: {nodo_id}") from exc

    def obtener(self, origen_id: str, destino_id: str) -> CostoArista:
        clave = (origen_id, destino_id)
        if clave not in self.aristas:
            raise KeyError(f"Arista no calculada: {origen_id} → {destino_id}")
        return self.aristas[clave]

    def establecer(self, arista: CostoArista) -> None:
        if arista.origen_id not in self.nodos or arista.destino_id not in self.nodos:
            raise ValueError("Origen o destino no pertenecen a la matriz")
        self.aristas[(arista.origen_id, arista.destino_id)] = arista

    def actualizar_arista(self, arista: CostoArista) -> None:
        self.establecer(arista)
        self.version += 1

    def actualizar_lote(self, aristas: list[CostoArista]) -> None:
        for arista in aristas:
            self.establecer(arista)
        self.version += 1

    def costo_combustible(self, origen_id: str, destino_id: str) -> float:
        return self.obtener(origen_id, destino_id).combustible

    def costo_llantas(self, origen_id: str, destino_id: str) -> float:
        return self.obtener(origen_id, destino_id).llantas

    def completitud(self) -> float:
        n = self.tamano
        if n <= 1:
            return 1.0
        esperados = n * (n - 1)
        presentes = sum(
            1
            for i in self.nodos
            for j in self.nodos
            if i != j and (i, j) in self.aristas
        )
        return presentes / esperados

    def pares_faltantes(self) -> list[tuple[str, str]]:
        return [
            (i, j)
            for i in self.nodos
            for j in self.nodos
            if i != j and (i, j) not in self.aristas
        ]
