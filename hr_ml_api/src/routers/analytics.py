from fastapi import APIRouter, Depends
from typing import List
from src.dependencies import get_analytics_service
from src.core.interfaces.services import IAnalyticsService
from src.schemas.analytics import DepartmentAttritionMetric

router = APIRouter(tags=["Analytics"])

@router.get("/stats/departments", response_model=List[DepartmentAttritionMetric])
async def get_department_stats(
    service: IAnalyticsService = Depends(get_analytics_service)
):
    return await service.get_department_metrics()
