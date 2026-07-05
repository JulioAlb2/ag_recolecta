from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PesosObjetivo:
    combustible: float
    llantas: float

    def __post_init__(self) -> None:
        if self.combustible < 0 or self.llantas < 0:
            raise ValueError("Los pesos no pueden ser negativos")
        if not math.isclose(self.combustible + self.llantas, 1.0, rel_tol=1e-9):
            raise ValueError(
                f"Los pesos deben sumar 1.0 (recibido: {self.combustible + self.llantas})"
            )

    @classmethod
    def equilibrado(cls) -> PesosObjetivo:
        return cls(combustible=0.5, llantas=0.5)

    @classmethod
    def priorizar_combustible(cls, w1: float = 0.7) -> PesosObjetivo:
        return cls(combustible=w1, llantas=1.0 - w1)
