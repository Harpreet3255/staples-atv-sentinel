from fastapi import FastAPI
from app.api.routes import scanner

app = FastAPI(
    title="Staples ATV Sentinel API",
    description="Backend for receiving UPC scans and fetching live Staples.ca data for ATV boost.",
    version="1.0.0"
)

app.include_router(scanner.router, prefix="/api/v1", tags=["scans"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the Staples ATV Sentinel API"}
