from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from api.schemas.optimizacion import JobEstadoResponse, OptimizarRequest, OptimizarResponse, RefinarRequest
from api.services.optimizacion_api_service import JobNoEncontradoError, OptimizacionApiService

router = APIRouter(prefix="/optimizar", tags=["Optimización"])

_service = OptimizacionApiService()


def get_service() -> OptimizacionApiService:
    return _service


@router.post(
    "",
    response_model=OptimizarResponse,
    summary="Optimizar rutas con AG",
    description=(
        "Construye la matriz de costos, ejecuta el Algoritmo Genético "
        "y devuelve el orden de visita por camión junto con `json_ruta` "
        "compatible con el backend Recolecta."
    ),
)
def optimizar(request: OptimizarRequest) -> OptimizarResponse:
    try:
        return get_service().optimizar(request)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en optimización: {exc}",
        ) from exc


@router.post(
    "/refinar",
    response_model=OptimizarResponse,
    summary="Refinar rutas tras una incidencia",
    description="Registra una incidencia y re-ejecuta el AG en caliente desde la mejor solución previa.",
)
def refinar(request: RefinarRequest) -> OptimizarResponse:
    try:
        return get_service().refinar(request.job_id, request.incidencia)
    except JobNoEncontradoError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en refinamiento: {exc}",
        ) from exc


@router.get(
    "/{job_id}",
    response_model=JobEstadoResponse,
    summary="Consultar estado de un job",
    description="Devuelve el estado actual de un job de optimización previamente ejecutado.",
)
def obtener_job(job_id: str) -> JobEstadoResponse:
    try:
        return get_service().obtener_estado(job_id)
    except JobNoEncontradoError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
