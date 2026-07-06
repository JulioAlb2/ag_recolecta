from domain.constants import DEPOSITO_ID
from domain.enums import FuenteCosto
from services.costos import ConstructorMatriz
from services.costos.satellite.analizador_tramo_satelital import AnalizadorTramoSatelital
from services.costos.satellite.config_satelite import ConfigSatelite
from tests.conftest import instancia_demo


def test_matriz_completa():
    instancia = instancia_demo(4)
    matriz = ConstructorMatriz().construir(instancia)

    assert matriz.tamano == 5
    assert matriz.completitud() == 1.0
    assert matriz.obtener(DEPOSITO_ID, "P1").distancia_m > 0


def test_matriz_usa_capa_satelital_por_defecto():
    instancia = instancia_demo(2)
    matriz = ConstructorMatriz().construir(instancia)
    arista = matriz.obtener(DEPOSITO_ID, "P1")

    assert arista.fuente == FuenteCosto.SATELITE
    assert arista.pendiente_promedio >= 0.0


def test_matriz_fallback_euclidiano_si_satelite_desactivado():
    config = ConfigSatelite(
        srtm_geotiff=None,
        landcover_geotiff=None,
        muestras_por_segmento=12,
        usar_estimacion_sin_raster=False,
    )
    instancia = instancia_demo(2)
    matriz = ConstructorMatriz(config_satelite=config).construir(instancia)

    assert matriz.obtener(DEPOSITO_ID, "P1").fuente == FuenteCosto.EUCLIDIANO


def test_analizador_calcula_pendiente():
    instancia = instancia_demo(2)
    deposito = instancia.deposito
    punto = instancia.puntos_activos[0]

    analizador = AnalizadorTramoSatelital()
    resultado = analizador.analizar(
        deposito.coordenada,
        punto.coordenada,
        deposito.zona,
        punto.zona,
    )

    assert resultado.fuente == FuenteCosto.SATELITE
    assert resultado.distancia_m > 0
    assert resultado.muestras >= 2
