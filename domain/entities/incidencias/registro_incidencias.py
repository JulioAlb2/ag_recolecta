from __future__ import annotations

from dataclasses import dataclass, field

from domain.entities.incidencias.configuracion_penalizaciones import ConfiguracionPenalizaciones
from domain.entities.incidencias.incidencia import Incidencia
from domain.enums import TipoIncidencia


@dataclass(slots=True)
class RegistroIncidencias:
    incidencias: list[Incidencia] = field(default_factory=list)

    def activas(self) -> list[Incidencia]:
        return [i for i in self.incidencias if i.activa]

    def agregar(self, incidencia: Incidencia) -> None:
        self.incidencias.append(incidencia)

    def desactivar(self, incidencia_id: str) -> None:
        for inc in self.incidencias:
            if inc.id == incidencia_id:
                inc.activa = False
                return
        raise KeyError(f"Incidencia no encontrada: {incidencia_id}")

    def penalizacion_por_punto(
        self,
        punto_id: str,
        config: ConfiguracionPenalizaciones | None = None,
    ) -> float:
        cfg = config or ConfiguracionPenalizaciones.por_defecto()
        total = 0.0
        for inc in self.activas():
            if inc.afecta_punto(punto_id):
                total += inc.penalizacion_base(cfg)
        return total

    def puntos_penalizados(self) -> set[str]:
        return {
            inc.punto_id
            for inc in self.activas()
            if inc.punto_id is not None
        }

    @staticmethod
    def mapear_tipo_anomalia_app(tipo_app: str) -> TipoIncidencia:
        mapping = {
            "evento": TipoIncidencia.VELORIO,
            "calle_bloqueada": TipoIncidencia.MANTENIMIENTO,
            "basura_fuera_horario": TipoIncidencia.BASURA_NO_RECOGIBLE,
            "velorio": TipoIncidencia.VELORIO,
            "mantenimiento": TipoIncidencia.MANTENIMIENTO,
            "basura_no_recogible": TipoIncidencia.BASURA_NO_RECOGIBLE,
        }
        try:
            return mapping[tipo_app.lower()]
        except KeyError as exc:
            raise ValueError(f"Tipo de anomalía no reconocido: {tipo_app}") from exc
