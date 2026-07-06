from domain.constants import DEPOSITO_ID
from services.costos import ConstructorMatriz
from tests.conftest import instancia_demo


def test_matriz_completa():
    instancia = instancia_demo(4)
    matriz = ConstructorMatriz().construir(instancia)

    assert matriz.tamano == 5
    assert matriz.completitud() == 1.0
    assert matriz.obtener(DEPOSITO_ID, "P1").distancia_m > 0
