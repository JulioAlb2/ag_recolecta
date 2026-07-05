"""Conversión entre schemas HTTP y entidades de dominio."""

from __future__ import annotations

from datetime import UTC, datetime

from api.schemas.optimizacion import (
    ConfiguracionAGEntrada,
    FitnessSalida,
    IncidenciaEntrada,
    JobEstadoResponse,
    OptimizarRequest,
    OptimizarResponse,
    PuntoRutaSalida,
    RutaCamionSalida,
)
from domain.constants import DEPOSITO_ID
from domain.entities.algoritmo_genetico.configuracion_ag import ConfiguracionAG
from domain.entities.algoritmo_genetico.job_optimizacion import JobOptimizacion
from domain.entities.algoritmo_genetico.pesos_objetivo import PesosObjetivo
from domain.entities.algoritmo_genetico.solucion_optimizada import SolucionOptimizada
from domain.entities.geografia.camion import Camion
from domain.entities.geografia.coordenada import Coordenada
from domain.entities.geografia.deposito import Deposito
from domain.entities.geografia.flota import Flota
from domain.entities.geografia.instancia_vrp import InstanciaVRP
from domain.entities.geografia.punto_recoleccion import PuntoRecoleccion
from domain.entities.incidencias import Incidencia, RegistroIncidencias


def a_instancia_vrp(request: OptimizarRequest) -> InstanciaVRP:
    deposito_data = request.deposito
    deposito = Deposito(
        id=deposito_data.id or DEPOSITO_ID,
        coordenada=Coordenada(
            lat=deposito_data.coordenada.lat,
            lon=deposito_data.coordenada.lon,
        ),
        nombre=deposito_data.nombre,
        zona=deposito_data.zona,
    )
    puntos = [
        PuntoRecoleccion(
            id=p.id,
            coordenada=Coordenada(lat=p.coordenada.lat, lon=p.coordenada.lon),
            basura_kg_estimada=p.basura_kg_estimada,
            tipo=p.tipo,
            zona=p.zona,
            activo=p.activo,
            nombre=p.nombre,
            punto_id_backend=p.punto_id_backend,
        )
        for p in request.puntos
    ]
    camiones = [
        Camion(
            id=c.id,
            capacidad_kg=c.capacidad_kg,
            placa=c.placa,
            camion_id_backend=c.camion_id_backend,
        )
        for c in request.camiones
    ]
    return InstanciaVRP(deposito=deposito, puntos=puntos, flota=Flota(camiones=camiones))


def a_configuracion_ag(data: ConfiguracionAGEntrada | None) -> ConfiguracionAG:
    if data is None:
        return ConfiguracionAG()

    kwargs: dict = {}
    if data.pesos is not None:
        kwargs["pesos"] = PesosObjetivo(
            combustible=data.pesos.combustible,
            llantas=data.pesos.llantas,
        )
    if data.poblacion is not None:
        kwargs["poblacion"] = data.poblacion
    if data.generaciones is not None:
        kwargs["generaciones"] = data.generaciones
    if data.generaciones_refinamiento is not None:
        kwargs["generaciones_refinamiento"] = data.generaciones_refinamiento
    if data.elite_porcentaje is not None:
        kwargs["elite_porcentaje"] = data.elite_porcentaje
    if data.tasa_mutacion is not None:
        kwargs["tasa_mutacion"] = data.tasa_mutacion
    if data.tasa_crossover is not None:
        kwargs["tasa_crossover"] = data.tasa_crossover
    if data.semilla is not None:
        kwargs["semilla"] = data.semilla
    return ConfiguracionAG(**kwargs)


def a_registro_incidencias(incidencias: list[IncidenciaEntrada]) -> RegistroIncidencias:
    registro = RegistroIncidencias()
    for item in incidencias:
        registro.agregar(a_incidencia(item))
    return registro


def a_incidencia(data: IncidenciaEntrada) -> Incidencia:
    return Incidencia(
        id=data.id,
        tipo=data.tipo,
        lat=data.lat,
        lon=data.lon,
        reportada_en=data.reportada_en or datetime.now(UTC),
        conductor_id=data.conductor_id,
        punto_id=data.punto_id,
        descripcion=data.descripcion,
        radio_m=data.radio_m,
        incidencia_id_backend=data.incidencia_id_backend,
    )


def a_optimizar_response(job: JobOptimizacion, solucion: SolucionOptimizada) -> OptimizarResponse:
    instancia = job.instancia
    rutas_salida: list[RutaCamionSalida] = []
    json_ruta: list[dict] = []
    orden_global = 1

    for ruta in solucion.cromosoma.rutas:
        if ruta.esta_vacia:
            continue

        puntos_ruta: list[PuntoRutaSalida] = []
        for punto_id in ruta.puntos_visita:
            punto = instancia.obtener_punto(punto_id)
            salida = PuntoRutaSalida(
                id=punto.id,
                lat=punto.coordenada.lat,
                lon=punto.coordenada.lon,
                orden=orden_global,
                nombre=punto.nombre,
                camion_id=ruta.camion_id,
            )
            puntos_ruta.append(salida)
            json_ruta.append(
                {
                    "id": punto.id,
                    "lat": punto.coordenada.lat,
                    "lng": punto.coordenada.lon,
                    "orden": orden_global,
                    "nombre": punto.nombre or punto.id,
                    "camion_id": ruta.camion_id,
                }
            )
            orden_global += 1

        rutas_salida.append(RutaCamionSalida(camion_id=ruta.camion_id, puntos=puntos_ruta))

    fitness = FitnessSalida(
        fitness=solucion.fitness.fitness,
        combustible_total=solucion.fitness.combustible_total,
        llantas_total=solucion.fitness.llantas_total,
        penalizaciones_total=solucion.fitness.penalizaciones_total,
        es_factible=solucion.fitness.es_factible,
        puntos_sin_cubrir=solucion.fitness.puntos_sin_cubrir,
        exceso_capacidad_kg=solucion.fitness.exceso_capacidad_kg,
    )

    return OptimizarResponse(
        job_id=job.id,
        estado=job.estado.value,
        modo=solucion.modo.value,
        ruta_id_backend=job.ruta_id_backend,
        matriz_version=solucion.matriz_version,
        generaciones_ejecutadas=solucion.generaciones_ejecutadas,
        rutas=rutas_salida,
        json_ruta=json_ruta,
        fitness=fitness,
    )


def a_job_estado_response(job: JobOptimizacion) -> JobEstadoResponse:
    return JobEstadoResponse(
        job_id=job.id,
        estado=job.estado.value,
        modo=job.modo.value,
        generacion_actual=job.generacion_actual,
        ruta_id_backend=job.ruta_id_backend,
        tiene_solucion=job.mejor_solucion is not None,
        mensaje_error=job.mensaje_error,
    )
