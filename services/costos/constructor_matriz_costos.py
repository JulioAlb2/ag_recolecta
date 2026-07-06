"""Construcción y actualización de la matriz N×N de costos."""

from __future__ import annotations

from dataclasses import dataclass

from domain.entities.aprendizaje import RegistroTracks
from domain.entities.costos import CostoArista, MatrizCostos
from domain.entities.geografia import InstanciaVRP
from domain.entities.geografia.coordenada import Coordenada
from domain.enums import FuenteCosto, TipoTerreno, ZonaGeografica
from services.costos.calculo_distancia_geografica import (
    haversine_m,
    multiplicador_zona,
    tipo_terreno_por_zona,
)
from services.costos.satellite.analizador_tramo_satelital import AnalizadorTramoSatelital
from services.costos.satellite.config_satelite import ConfigSatelite


@dataclass(frozen=True, slots=True)
class NodoGeografico:
    nodo_id: str
    coordenada: Coordenada
    zona: ZonaGeografica


class ConstructorMatriz:
    """
    Construye la matriz de costos en cascada:
      GPS aprendido > satélite (SRTM + land cover) > euclidiano (fallback secundario).
    """

    def __init__(
        self,
        tracks: RegistroTracks | None = None,
        config_satelite: ConfigSatelite | None = None,
    ) -> None:
        self.tracks = tracks or RegistroTracks()
        self.config_satelite = config_satelite or ConfigSatelite.desde_entorno()
        self._analizador_satelite = AnalizadorTramoSatelital(self.config_satelite)

    def construir(self, instancia: InstanciaVRP) -> MatrizCostos:
        nodos = self._mapa_nodos(instancia)
        ids = instancia.indice_nodos()
        matriz = MatrizCostos(nodos=ids)

        for origen_id in ids:
            for destino_id in ids:
                if origen_id == destino_id:
                    continue
                matriz.establecer(
                    self._calcular_arista(
                        nodos[origen_id],
                        nodos[destino_id],
                    )
                )
        return matriz

    def actualizar_pares(
        self,
        matriz: MatrizCostos,
        instancia: InstanciaVRP,
        pares: list[tuple[str, str]],
    ) -> MatrizCostos:
        nodos = self._mapa_nodos(instancia)
        aristas = [
            self._calcular_arista(nodos[origen_id], nodos[destino_id])
            for origen_id, destino_id in pares
            if origen_id in nodos and destino_id in nodos and origen_id != destino_id
        ]
        matriz.actualizar_lote(aristas)
        return matriz

    def _mapa_nodos(self, instancia: InstanciaVRP) -> dict[str, NodoGeografico]:
        nodos: dict[str, NodoGeografico] = {
            instancia.deposito.id: NodoGeografico(
                nodo_id=instancia.deposito.id,
                coordenada=instancia.deposito.coordenada,
                zona=instancia.deposito.zona,
            )
        }
        for punto in instancia.puntos_activos:
            nodos[punto.id] = NodoGeografico(
                nodo_id=punto.id,
                coordenada=punto.coordenada,
                zona=punto.zona,
            )
        return nodos

    def _calcular_arista(self, origen: NodoGeografico, destino: NodoGeografico) -> CostoArista:
        if self.tracks.tiene_datos_suficientes(origen.nodo_id, destino.nodo_id):
            return self._arista_desde_gps(origen, destino)

        if self._analizador_satelite.disponible:
            try:
                return self._arista_desde_satelite(origen, destino)
            except Exception:
                pass

        return self._calcular_arista_euclidiana(origen, destino)

    def _arista_desde_satelite(
        self,
        origen: NodoGeografico,
        destino: NodoGeografico,
    ) -> CostoArista:
        resultado = self._analizador_satelite.analizar(
            origen.coordenada,
            destino.coordenada,
            origen.zona,
            destino.zona,
        )
        return CostoArista.calcular(
            origen_id=origen.nodo_id,
            destino_id=destino.nodo_id,
            distancia_m=resultado.distancia_m,
            pendiente_promedio=resultado.pendiente_promedio,
            tipo_terreno=resultado.tipo_terreno,
            fuente=resultado.fuente,
        )

    def _arista_desde_gps(self, origen: NodoGeografico, destino: NodoGeografico) -> CostoArista:
        distancia = self.tracks.distancia_promedio(origen.nodo_id, destino.nodo_id)
        duracion = self.tracks.duracion_promedio(origen.nodo_id, destino.nodo_id)
        if distancia is None:
            if self._analizador_satelite.disponible:
                try:
                    return self._arista_desde_satelite(origen, destino)
                except Exception:
                    pass
            return self._calcular_arista_euclidiana(origen, destino)

        if self._analizador_satelite.disponible:
            try:
                sat = self._analizador_satelite.analizar(
                    origen.coordenada,
                    destino.coordenada,
                    origen.zona,
                    destino.zona,
                )
                tipo_terreno = sat.tipo_terreno
                pendiente = sat.pendiente_promedio
            except Exception:
                tipo_terreno = self._tipo_terreno_tramo(origen.zona, destino.zona)
                pendiente = 0.0
        else:
            tipo_terreno = self._tipo_terreno_tramo(origen.zona, destino.zona)
            pendiente = 0.0

        return CostoArista.calcular(
            origen_id=origen.nodo_id,
            destino_id=destino.nodo_id,
            distancia_m=distancia,
            pendiente_promedio=pendiente,
            tipo_terreno=tipo_terreno,
            fuente=FuenteCosto.GPS,
            tiempo_seg=duracion,
        )

    def _calcular_arista_euclidiana(
        self,
        origen: NodoGeografico,
        destino: NodoGeografico,
    ) -> CostoArista:
        distancia = haversine_m(origen.coordenada, destino.coordenada)
        distancia *= multiplicador_zona(origen.zona, destino.zona)
        tipo_terreno = self._tipo_terreno_tramo(origen.zona, destino.zona)
        return CostoArista.calcular(
            origen_id=origen.nodo_id,
            destino_id=destino.nodo_id,
            distancia_m=distancia,
            pendiente_promedio=0.0,
            tipo_terreno=tipo_terreno,
            fuente=FuenteCosto.EUCLIDIANO,
        )

    @staticmethod
    def _tipo_terreno_tramo(
        zona_origen: ZonaGeografica,
        zona_destino: ZonaGeografica,
    ) -> TipoTerreno:
        t_origen = tipo_terreno_por_zona(zona_origen)
        t_destino = tipo_terreno_por_zona(zona_destino)
        orden = {TipoTerreno.URBANO: 1, TipoTerreno.RURAL: 2, TipoTerreno.BOSQUE: 3}
        return t_origen if orden[t_origen] >= orden[t_destino] else t_destino
