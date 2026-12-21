from datetime import datetime

from pydantic import BaseModel, Field


class TelemetryIn(BaseModel):
    vin: str = Field(min_length=5, max_length=17)
    speed_kmh: float = Field(ge=0, le=350)
    engine_temp_c: float = Field(ge=-40, le=150)
    battery_v: float = Field(ge=0, le=20)


class TelemetryRecord(TelemetryIn):
    received_at: datetime
