from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from src.core.lifespan import lifespan
from src.routers import ml, analytics
from src.core.exceptions import InfrastructureError, ServiceError

app = FastAPI(
    title="HR Churn Prediction API",
    version="1.0.0",
    lifespan=lifespan
)

@app.exception_handler(InfrastructureError)
async def infrastructure_exception_handler(request: Request, exc: InfrastructureError):
    return JSONResponse(
        status_code=503,
        content={"detail": "Service temporarily unavailable", "error": str(exc)},
    )

@app.exception_handler(ServiceError)
async def service_exception_handler(request: Request, exc: ServiceError):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal service error", "error": str(exc)},
    )

app.include_router(ml.router, prefix="/api/v1/ml")
app.include_router(analytics.router, prefix="/api/v1/analytics")

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "glebka-core"}