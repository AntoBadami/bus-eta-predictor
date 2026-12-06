def test_direction_id_invalido_devuelve_422(client):
    r = client.post("/api/eta", json={"vehicle_id": "x", "direction_id": 5, "stop_id": "y"})
    assert r.status_code == 422


def test_vehicle_id_vacio_devuelve_422(client):
    r = client.post("/api/eta", json={"vehicle_id": "", "direction_id": 0, "stop_id": "y"})
    assert r.status_code == 422


def test_direction_invalida_en_get_devuelve_422(client):
    assert client.get("/api/vehicles?direction=5").status_code == 422
    assert client.get("/api/stops?direction=5").status_code == 422