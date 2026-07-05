from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from domain.constants import COSTO_INTRATABLE, FACTOR_TERRENO
from domain.enums import FuenteCosto, TipoTerreno


@dataclass(slots=True)
class CostoArista:
    origen_id: str
    destino_id: str
    distancia_m: float
    pendiente_promedio: float
    factor_terreno: float
    tipo_terreno: TipoTerreno
    combustible: float
    llantas: float
    fuente: FuenteCosto
    valido: bool = True
    tiempo_seg: float | None = None
    actualizado_en: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.distancia_m < 0:
            raise ValueError("distancia_m no puede ser negativa")
        if self.pendiente_promedio < 0:
            raise ValueError("pendiente_promedio no puede ser negativa")
        if self.combustible < 0 or self.llantas < 0:
            raise ValueError("combustible y llantas no pueden ser negativos")

    @property
    def es_intratable(self) -> bool:
        return not self.valido or self.tipo_terreno == TipoTerreno.AGUA

    @classmethod
    def intratable(
        cls,
        origen_id: str,
        destino_id: str,
        fuente: FuenteCosto = FuenteCosto.SATELITE,
    ) -> CostoArista:
        return cls(
            origen_id=origen_id,
            destino_id=destino_id,
            distancia_m=0.0,
            pendiente_promedio=0.0,
            factor_terreno=FACTOR_TERRENO[TipoTerreno.AGUA],
            tipo_terreno=TipoTerreno.AGUA,
            combustible=COSTO_INTRATABLE,
            llantas=COSTO_INTRATABLE,
            fuente=fuente,
            valido=False,
        )

    @classmethod
    def calcular(
        cls,
        origen_id: str,
        destino_id: str,
        distancia_m: float,
        pendiente_promedio: float,
        tipo_terreno: TipoTerreno,
        fuente: FuenteCosto,
        *,
        tiempo_seg: float | None = None,
    ) -> CostoArista:
        from domain.constants import COEF_PENDIENTE_COMBUSTIBLE, COEF_PENDIENTE_LLANTAS

        factor = FACTOR_TERRENO[tipo_terreno]
        valido = tipo_terreno != TipoTerreno.AGUA

        if not valido:
            return cls.intratable(origen_id, destino_id, fuente)

        dist = distancia_m
        comb = dist * (1.0 + pendiente_promedio * COEF_PENDIENTE_COMBUSTIBLE) * factor
        llan = dist * (1.0 + pendiente_promedio * COEF_PENDIENTE_LLANTAS) * factor

        return cls(
            origen_id=origen_id,
            destino_id=destino_id,
            distancia_m=dist,
            pendiente_promedio=pendiente_promedio,
            factor_terreno=factor,
            tipo_terreno=tipo_terreno,
            combustible=comb,
            llantas=llan,
            fuente=fuente,
            valido=True,
            tiempo_seg=tiempo_seg,
        )
