from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["servicio"] == "microservicio-estudiantes"

def test_crud_completo_estudiantes():
    # 1. Crear estudiante
    nuevo = {
        "codigo": "U2026001",
        "nombres": "Carlos",
        "apellidos": "Mendoza",
        "correo": "cmendoza@xyz.edu.pe",
        "carrera": "Ingeniería de Sistemas"
    }
    res_post = client.post("/api/estudiantes", json=nuevo)
    assert res_post.status_code == 201
    est_id = res_post.json()["id"]

    # 2. Listar estudiantes
    res_get = client.get("/api/estudiantes")
    assert res_get.status_code == 200
    assert len(res_get.json()) >= 1

    # 3. Consultar por ID
    res_id = client.get(f"/api/estudiantes/{est_id}")
    assert res_id.status_code == 200
    assert res_id.json()["codigo"] == "U2026001"

    # 4. Actualizar estudiante
    actualizado = {**nuevo, "carrera": "Ingeniería de Software"}
    res_put = client.put(f"/api/estudiantes/{est_id}", json=actualizado)
    assert res_put.status_code == 200
    assert res_put.json()["carrera"] == "Ingeniería de Software"

    # 5. Eliminar estudiante
    res_del = client.delete(f"/api/estudiantes/{est_id}")
    assert res_del.status_code == 200
