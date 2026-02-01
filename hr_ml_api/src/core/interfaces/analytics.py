from abc import ABC, abstractmethod
from typing import List
from src.schemas.analytics import DepartmentAttritionMetric

class IAnalyticsRepository(ABC):
    @abstractmethod
    async def get_department_metrics(self) -> List[DepartmentAttritionMetric]:
        pass
