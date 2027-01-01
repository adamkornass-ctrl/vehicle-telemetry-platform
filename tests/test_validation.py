import pytest

VALID = {"vin": "WVWZZZ1JZXW000001", "speed_kmh": 72.5, "engine_temp_c": 90, "battery_v": 12.6}


@pytest.mark.parametrize(
    "field, value, expected",
    [
        ("speed_kmh", -0.1, 422),
        ("speed_kmh", 0, 201),
        ("speed_kmh", 350, 201),
        ("speed_kmh", 350.1, 422),
        ("engine_temp_c", -40.1, 422),
        ("engine_temp_c", -40, 201),
        ("engine_temp_c", 150, 201),
        ("engine_temp_c", 150.1, 422),
        ("battery_v", -0.1, 422),
        ("battery_v", 0, 201),
        ("battery_v", 20, 201),
        ("battery_v", 20.1, 422),
    ],
)
def test_boundary_values(client, field, value, expected):
    response = client.post("/telemetry", json={**VALID, field: value})
    assert response.status_code == expected


@pytest.mark.parametrize(
    "vin, expected",
    [("ABCD", 422), ("ABCDE", 201), ("A" * 17, 201), ("A" * 18, 422)],
)
def test_vin_length(client, vin, expected):
    response = client.post("/telemetry", json={**VALID, "vin": vin})
    assert response.status_code == expected


def test_missing_field_returns_422(client):
    body = {key: value for key, value in VALID.items() if key != "vin"}
    assert client.post("/telemetry", json=body).status_code == 422


def test_text_instead_of_number_returns_422(client):
    response = client.post("/telemetry", json={**VALID, "speed_kmh": "abc"})
    assert response.status_code == 422