import random

from locust import HttpUser, between, task


class Vehicle(HttpUser):
    wait_time = between(0.5, 2)

    def on_start(self):
        self.vin = f"LOAD{random.randint(0, 10**9):013d}"
        self.send_telemetry()

    @task(5)
    def send_telemetry(self):
        self.client.post(
            "/telemetry",
            json={
                "vin": self.vin,
                "speed_kmh": round(random.uniform(0, 130), 1),
                "engine_temp_c": round(random.uniform(70, 110), 1),
                "battery_v": round(random.uniform(12.2, 14.4), 2),
            },
        )

    @task(1)
    def read_latest(self):
        self.client.get(f"/vehicles/{self.vin}/latest", name="/vehicles/{vin}/latest")
