from typing import Any
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.airport_digital_twin.bootstrap.container import get_demo_use_case

app = FastAPI(title="Airport Digital Twin")

# 1. Primero configuramos la seguridad (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], # Permite a React conectarse
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Luego definimos las rutas
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.post("/api/v1/simulations/demo")
def run_demo() -> dict[str, Any]:
    uc = get_demo_use_case()
    return uc.execute()