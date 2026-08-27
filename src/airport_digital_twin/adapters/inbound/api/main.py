from typing import Any
from fastapi import FastAPI

from src.airport_digital_twin.bootstrap.container import get_demo_use_case

app = FastAPI(title="Airport Digital Twin")

@app.get("/health")
def health() -> dict[str, str]: return {"status": "ok"}

@app.post("/api/v1/simulations/demo")
def run_demo() -> dict[str, Any]:
    uc = get_demo_use_case()
    return uc.execute()
