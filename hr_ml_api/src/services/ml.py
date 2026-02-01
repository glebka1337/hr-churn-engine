import pickle
import pandas as pd
import logging
from typing import Dict, Any, Optional
from src.core.config import settings
from src.schemas.prediction import EmployeeFeatures, PredictionResponse
from src.core.interfaces.ml import IMLService

logger = logging.getLogger(__name__)

class MLService(IMLService):
    def __init__(self):
        self._model = None
        self._metadata: Dict[str, Any] = {}

    @property
    def metadata(self) -> Dict[str, Any]:
        return self._metadata

    @metadata.setter
    def metadata(self, value: Dict[str, Any]):
        self._metadata = value

    def load_model(self, path: str = settings.LOCAL_MODEL_PATH) -> None:
        try:
            with open(path, 'rb') as f:
                self._model = pickle.load(f)
            logger.info("Model loaded into memory successfully")
        except Exception as e:
            logger.critical(f"Failed to load model from {path}: {e}")
            raise e

    def predict(self, features: EmployeeFeatures) -> PredictionResponse:
        if not self._model:
            raise RuntimeError("Model is not loaded")
        
        input_data = features.model_dump(by_alias=False)
        
        df = pd.DataFrame([input_data])
        
        if hasattr(self._model, 'feature_names_in_'):
            expected_cols = self._model.feature_names_in_
            missing_cols = set(expected_cols) - set(df.columns)
            if missing_cols:
                raise ValueError(f"Missing columns: {missing_cols}")
            
            df = df[expected_cols]
        
        prediction = self._model.predict(df)[0]
        probability = self._model.predict_proba(df)[0][1]
        
        return PredictionResponse(
            is_attrition=int(prediction),
            probability=float(probability),
            model_version=self._metadata.get("created_at", "unknown")
        )

ml_service: IMLService = MLService()