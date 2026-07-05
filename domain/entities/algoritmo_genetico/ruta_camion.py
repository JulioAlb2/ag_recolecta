from __future__ import annotations

from dataclasses import dataclass, field

from domain.constants import DEPOSITO_ID


@dataclass(slots=True)
class RutaCamion:
    camion_id: str
    secuencia: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.camion_id.strip():
            raise ValueError("camion_id no puede estar vacío")

    @property
    def puntos_visita(self) -> list[str]:
        return [n for n in self.secuencia if n != DEPOSITO_ID]

    @property
    def esta_vacia(self) -> bool:
        return len(self.puntos_visita) == 0

    def tramos(self) -> list[tuple[str, str]]:
        seq = self._secuencia_normalizada()
        return list(zip(seq[:-1], seq[1:]))

    def _secuencia_normalizada(self) -> list[str]:
        if not self.secuencia:
            return [DEPOSITO_ID, DEPOSITO_ID]
        seq = list(self.secuencia)
        if seq[0] != DEPOSITO_ID:
            seq.insert(0, DEPOSITO_ID)
        if seq[-1] != DEPOSITO_ID:
            seq.append(DEPOSITO_ID)
        return seq
