VALID = {"vin": "WVWZZZ1JZXW000001", "speed_kmh": 72.5, "engine_temp_c": 90, "battery_v": 12.6}

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_post_telemetry_returns_201_and_record(client):
    response = client.post("/telemetry", json=VALID)
    assert response.status_code == 201
    body = response.json()
    assert body["vin"] == VALID["vin"]
    assert "received_at" in body


def test_latest_returns_last_reading(client):
    client.post("/telemetry", json=VALID)
    client.post("/telemetry", json={**VALID, "speed_kmh": 80.0})
    response = client.get(f"/vehicles/{VALID['vin']}/latest")
    assert response.status_code == 200
    assert response.json()["speed_kmh"] == 80.0


def test_unknown_vehicle_returns_404(client):
    response = client.get("/vehicles/NIEMA/latest")
    assert response.status_code == 404
    assert response.json()["detail"] == "Vehicle not found"


def test_negative_speed_returns_422(client):
    response = client.post("/telemetry", json={**VALID, "speed_kmh": -5})
    assert response.status_code == 422


def test_vehicles_list_is_empty_at_start(client):
    assert client.get("/vehicles").json() == []

def test_delete_veh_vin(client):
    # 1. Dodaj wpis
    post_response = client.post("/telemetry", json=VALID)
    assert post_response.status_code == 201

    # 2. Usuń pojazd i sprawdź zwracany kod (zazwyczaj 200 lub 204)
    delete_response = client.delete(f"/vehicles/{VALID['vin']}")
    assert delete_response.status_code == 204

    # 3. Upewnij się, że wpis faktycznie zniknął
    get_response = client.get(f"/vehicles/{VALID['vin']}/latest")
    assert get_response.status_code == 404

def test_delete_uncorrect_vin(client):
    # 1. Dodaj wpis
    post_response = client.post("/telemetry", json=VALID)
    assert post_response.status_code == 201
    # 2 Spróbuj usunąć nieistniejący
    delete_response = client.delete(f"/vehicles/WVWZZZ1JZXW000002")
    assert delete_response.status_code == 404