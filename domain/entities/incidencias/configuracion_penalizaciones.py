from __future__ import annotations

from dataclasses import dataclass

from domain.constants import (
    PENALIZACION_BASURA_NO_RECOGIBLE,
    PENALIZACION_CAPACIDAD_POR_KG,
    PENALIZACION_MANTENIMIENTO,
    PENALIZACION_VELORIO,
)
from domain.enums import TipoIncidencia


@dataclass(frozen=True, slots=True)
class ConfiguracionPenalizaciones:
    velorio: float = PENALIZACION_VELORIO
    mantenimiento: float = PENALIZACION_MANTENIMIENTO
    basura_no_recogible: float = PENALIZACION_BASURA_NO_RECOGIBLE
    capacidad_por_kg: float = PENALIZACION_CAPACIDAD_POR_KG

    def por_tipo(self, tipo: TipoIncidencia) -> float:
        return {
            TipoIncidencia.VELORIO: self.velorio,
            TipoIncidencia.MANTENIMIENTO: self.mantenimiento,
            TipoIncidencia.BASURA_NO_RECOGIBLE: self.basura_no_recogible,
        }[tipo]

    @classmethod
    def por_defecto(cls) -> ConfiguracionPenalizaciones:
        return cls()
