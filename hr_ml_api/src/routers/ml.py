from fastapi import APIRouter, HTTPException
from src.schemas.prediction import EmployeeFeatures, PredictionResponse
from src.services.ml import ml_service
import logging
logger = logging.getLogger(__name__)
router = APIRouter(tags=["ML"])

@router.post("/predict", response_model=PredictionResponse)
def predict_churn(features: EmployeeFeatures):
    try:
        return ml_service.predict(features)
    except RuntimeError as e:
        logger.error(f"Prediction failed (Model readiness): {e}")
        raise HTTPException(status_code=503, detail="Model not ready")
    except ValueError as e:
        logger.warning(f"Prediction failed (Value Error): {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Unexpected prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal prediction error")