from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def _payload_demo():
    return {
        "deposito": {
            "id": "DEPOT",
            "coordenada": {"lat": 16.6257, "lon": -93.0997},
            "zona": "suchiapa",
        },
        "puntos": [
            {
                "id": "P1",
                "coordenada": {"lat": 16.6267, "lon": -93.0987},
                "basura_kg_estimada": 120,
            },
            {
                "id": "P2",
                "coordenada": {"lat": 16.6247, "lon": -93.1007},
                "basura_kg_estimada": 150,
            },
            {
                "id": "P3",
                "coordenada": {"lat": 16.6277, "lon": -93.1017},
                "basura_kg_estimada": 90,
            },
        ],
        "camiones": [{"id": "C1", "capacidad_kg": 1000}],
        "configuracion": {
            "poblacion": 20,
            "generaciones": 10,
            "generaciones_refinamiento": 5,
            "semilla": 42,
        },
    }


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_optimizar_endpoint():
    response = client.post("/optimizar", json=_payload_demo())
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"]
    assert len(data["json_ruta"]) == 3
    assert data["fitness"]["puntos_sin_cubrir"] == 0


def test_refinar_endpoint():
    optimizar = client.post("/optimizar", json=_payload_demo()).json()
    job_id = optimizar["job_id"]

    refinar = client.post(
        "/optimizar/refinar",
        json={
            "job_id": job_id,
            "incidencia": {
                "id": "INC-1",
                "tipo": "velorio",
                "lat": 16.626,
                "lon": -93.099,
                "punto_id": "P2",
            },
        },
    )
    assert refinar.status_code == 200
    assert refinar.json()["job_id"] == job_id


def test_job_estado_endpoint():
    optimizar = client.post("/optimizar", json=_payload_demo()).json()
    response = client.get(f"/optimizar/{optimizar['job_id']}")
    assert response.status_code == 200
    assert response.json()["tiene_solucion"] is True
