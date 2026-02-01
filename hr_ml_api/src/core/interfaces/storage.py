from abc import ABC, abstractmethod
from typing import Dict, Any

class IStorageService(ABC):
    @abstractmethod
    def download_model(self, destination_path: str) -> Dict[str, Any]:
        """
        Downloads the model from storage to the local destination.
        Returns metadata about the model.
        """
        pass
