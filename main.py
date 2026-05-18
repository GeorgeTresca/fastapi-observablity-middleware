from fastapi import FastAPI
from middleware import ObservabilityMiddleware

app = FastAPI(
    title="Telemetry Engine",
    description="A pure backend components project featuring hierarchical logging schemas."
)

app.add_middleware(ObservabilityMiddleware)

@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/api/v1/items")
async def get_items(category: str = "all"):
    return {"category": category, "data": ["item_1", "item_2"]}

@app.get("/api/v1/simulate-error")
async def simulate_error():

    raise ConnectionRefusedError("The upstream cluster database failed to acknowledge handshake protocol.")