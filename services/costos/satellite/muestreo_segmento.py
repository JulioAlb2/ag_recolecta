"""Muestreo de puntos a lo largo de un tramo geodésico."""

from __future__ import annotations

from domain.entities.geografia.coordenada import Coordenada


def interpolar_segmento(
    origen: Coordenada,
    destino: Coordenada,
    muestras: int,
) -> list[Coordenada]:
    """
    Genera `muestras` coordenadas equiespaciadas incluyendo origen y destino.
    """
    if muestras < 2:
        return [origen, destino]

    puntos: list[Coordenada] = []
    for i in range(muestras):
        t = i / (muestras - 1)
        puntos.append(
            Coordenada(
                lat=origen.lat + (destino.lat - origen.lat) * t,
                lon=origen.lon + (destino.lon - origen.lon) * t,
            )
        )
    return puntos
