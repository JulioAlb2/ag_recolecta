from services.optimizacion import OptimizadorRutas
from tests.conftest import configuracion_rapida, instancia_demo


def test_optimizacion_completa():
    optimizador = OptimizadorRutas(semilla_ag=42)
    instancia = instancia_demo(5)
    config = configuracion_rapida()

    job, solucion = optimizador.optimizar(instancia, config)

    assert job.matriz is not None
    assert job.mejor_solucion is not None
    assert len(solucion.cromosoma.todos_los_puntos()) == 5
    assert solucion.fitness.puntos_sin_cubrir == 0
    assert solucion.fitness.fitness > 0


def test_refinamiento_por_incidencia():
    optimizador = OptimizadorRutas(semilla_ag=42)
    instancia = instancia_demo(4)
    config = configuracion_rapida()
    job, _ = optimizador.optimizar(instancia, config)

    from datetime import datetime

    from domain.entities.incidencias import Incidencia
    from domain.enums import TipoIncidencia

    incidencia = Incidencia(
        id="INC-1",
        tipo=TipoIncidencia.VELORIO,
        lat=16.626,
        lon=-93.099,
        reportada_en=datetime.utcnow(),
        punto_id="P2",
    )

    solucion = optimizador.refinar_por_incidencia(job, incidencia)
    assert solucion.fitness.penalizaciones_total >= 0
    assert job.generacion_actual > 0
