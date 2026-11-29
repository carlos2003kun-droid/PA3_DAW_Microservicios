from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["servicio"] == "microservicio-cursos"

def test_crud_completo_cursos():
    # 1. Crear curso
    nuevo = {
        "codigo": "DAW-301",
        "nombre": "Desarrollo de Aplicaciones Web",
        "creditos": 4,
        "docente": "Ing. Roberto Paredes"
    }
    res_post = client.post("/api/cursos", json=nuevo)
    assert res_post.status_code == 201
    curso_id = res_post.json()["id"]

    # 2. Listar cursos
    res_get = client.get("/api/cursos")
    assert res_get.status_code == 200
    assert len(res_get.json()) >= 1

    # 3. Consultar por ID
    res_id = client.get(f"/api/cursos/{curso_id}")
    assert res_id.status_code == 200
    assert res_id.json()["codigo"] == "DAW-301"

    # 4. Actualizar curso
    actualizado = {**nuevo, "creditos": 5}
    res_put = client.put(f"/api/cursos/{curso_id}", json=actualizado)
    assert res_put.status_code == 200
    assert res_put.json()["creditos"] == 5

    # 5. Eliminar curso
    res_del = client.delete(f"/api/cursos/{curso_id}")
    assert res_del.status_code == 200
