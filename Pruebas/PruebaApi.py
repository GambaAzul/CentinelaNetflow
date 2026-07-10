from fastapi.testclient import TestClient
from Inicio import aplicacion

cliente = TestClient(aplicacion)

def test_resumen():
    respuesta = cliente.get("/api/resumen")
    assert respuesta.status_code == 200

def test_metricas():
    respuesta = cliente.get("/metricas")
    assert respuesta.status_code == 200