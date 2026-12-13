VALID = {"vin": "WVWZZZ1JZXW000001", "speed_kmh": 72.5, "engine_temp_c": 90, "battery_v": 12.6}


def test_health_live(api):
    response = api.get("/health")
    assert response.ok
    assert response.json() == {"status": "ok"}


def test_post_and_read_back_live(api):
    vin = "E2ETEST0000000001"
    created = api.post("/telemetry", data={**VALID, "vin": vin})
    assert created.status == 201
    latest = api.get(f"/vehicles/{vin}/latest")
    assert latest.status == 200
    assert latest.json()["vin"] == vin


def test_invalid_reading_live(api):
    response = api.post("/telemetry", data={**VALID, "speed_kmh": -5})
    assert response.status == 422
