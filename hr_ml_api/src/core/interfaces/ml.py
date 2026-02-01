from abc import ABC, abstractmethod
from typing import Dict, Any
from src.schemas.prediction import EmployeeFeatures, PredictionResponse

class IMLService(ABC):
    @abstractmethod
    def load_model(self, path: str) -> None:
        """Loads the model from the specified path into memory."""
        pass

    @abstractmethod
    def predict(self, features: EmployeeFeatures) -> PredictionResponse:
        """Makes a prediction based on the provided features."""
        pass

    @property
    @abstractmethod
    def metadata(self) -> Dict[str, Any]:
        """Returns model metadata."""
        pass
