from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from app.models import TelemetryIn, TelemetryRecord

app = FastAPI(title="Vehicle Telemetry Platform")

latest: dict[str, TelemetryRecord] = {}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/telemetry", response_model=TelemetryRecord, status_code=201)
def post_telemetry(data: TelemetryIn):
    record = TelemetryRecord(**data.model_dump(), received_at=datetime.now(timezone.utc))
    latest[data.vin] = record
    return record


@app.get("/vehicles")
def list_vehicles():
    return sorted(latest.keys())


@app.get("/vehicles/{vin}/latest", response_model=TelemetryRecord)
def get_latest(vin: str):
    if vin not in latest:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return latest[vin]
#comment for file

@app.delete("/vehicles/{vin}", status_code=204)
def delete_vehicle(vin: str):
    if vin not in latest:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    del latest[vin]
