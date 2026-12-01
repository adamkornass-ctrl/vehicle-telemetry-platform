from fastapi import FastAPI

app = FastAPI(title="Vehicle Telemetry Platform")


@app.get("/health")
def health():
    return {"status": "ok"}
