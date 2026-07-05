from __future__ import annotations

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, field_validator, model_validator

from domain.enums import TipoIncidencia, TipoPunto, ZonaGeografica


class CoordenadaEntrada(BaseModel):
    lat: Annotated[float, Field(ge=-90, le=90)]
    lon: Annotated[float, Field(ge=-180, le=180)]


class DepositoEntrada(BaseModel):
    id: str = "DEPOT"
    coordenada: CoordenadaEntrada
    nombre: str = "Base de operaciones"
    zona: ZonaGeografica = ZonaGeografica.SUCHIAPA


class PuntoRecoleccionEntrada(BaseModel):
    id: str
    coordenada: CoordenadaEntrada
    basura_kg_estimada: Annotated[float, Field(ge=0)]
    tipo: TipoPunto = TipoPunto.RESIDENCIAL
    zona: ZonaGeografica = ZonaGeografica.SUCHIAPA
    activo: bool = True
    nombre: str | None = None
    punto_id_backend: int | None = None


class CamionEntrada(BaseModel):
    id: str
    capacidad_kg: Annotated[float, Field(gt=0)]
    placa: str | None = None
    camion_id_backend: int | None = None


class PesosObjetivoEntrada(BaseModel):
    combustible: Annotated[float, Field(ge=0, le=1)]
    llantas: Annotated[float, Field(ge=0, le=1)]

    @model_validator(mode="after")
    def validar_suma(self) -> PesosObjetivoEntrada:
        total = self.combustible + self.llantas
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"combustible + llantas debe ser 1.0 (recibido: {total})")
        return self


class ConfiguracionAGEntrada(BaseModel):
    pesos: PesosObjetivoEntrada | None = None
    poblacion: Annotated[int, Field(ge=2, le=500)] | None = None
    generaciones: Annotated[int, Field(ge=1, le=5000)] | None = None
    generaciones_refinamiento: Annotated[int, Field(ge=1, le=2000)] | None = None
    elite_porcentaje: Annotated[float, Field(gt=0, lt=1)] | None = None
    tasa_mutacion: Annotated[float, Field(ge=0, le=1)] | None = None
    tasa_crossover: Annotated[float, Field(ge=0, le=1)] | None = None
    semilla: int | None = None


class IncidenciaEntrada(BaseModel):
    id: str
    tipo: TipoIncidencia
    lat: Annotated[float, Field(ge=-90, le=90)]
    lon: Annotated[float, Field(ge=-180, le=180)]
    reportada_en: datetime | None = None
    conductor_id: int | None = None
    punto_id: str | None = None
    descripcion: str = ""
    radio_m: Annotated[float, Field(ge=0)] = 0.0
    incidencia_id_backend: int | None = None


class OptimizarRequest(BaseModel):
    deposito: DepositoEntrada
    puntos: Annotated[list[PuntoRecoleccionEntrada], Field(min_length=1)]
    camiones: Annotated[list[CamionEntrada], Field(min_length=1)]
    configuracion: ConfiguracionAGEntrada | None = None
    incidencias: list[IncidenciaEntrada] = Field(default_factory=list)
    ruta_id_backend: int | None = None

    @field_validator("puntos")
    @classmethod
    def ids_unicos(cls, puntos: list[PuntoRecoleccionEntrada]) -> list[PuntoRecoleccionEntrada]:
        ids = [p.id for p in puntos]
        if len(ids) != len(set(ids)):
            raise ValueError("Los puntos deben tener IDs únicos")
        return puntos


class RefinarRequest(BaseModel):
    job_id: str
    incidencia: IncidenciaEntrada


class PuntoRutaSalida(BaseModel):
    id: str
    lat: float
    lon: float
    orden: int
    nombre: str | None = None
    camion_id: str


class RutaCamionSalida(BaseModel):
    camion_id: str
    puntos: list[PuntoRutaSalida]


class FitnessSalida(BaseModel):
    fitness: float
    combustible_total: float
    llantas_total: float
    penalizaciones_total: float
    es_factible: bool
    puntos_sin_cubrir: int
    exceso_capacidad_kg: float


class OptimizarResponse(BaseModel):
    job_id: str
    estado: str
    modo: str
    ruta_id_backend: int | None
    matriz_version: int
    generaciones_ejecutadas: int
    rutas: list[RutaCamionSalida]
    json_ruta: list[dict]
    fitness: FitnessSalida


class JobEstadoResponse(BaseModel):
    job_id: str
    estado: str
    modo: str
    generacion_actual: int
    ruta_id_backend: int | None
    tiene_solucion: bool
    mensaje_error: str | None = None
