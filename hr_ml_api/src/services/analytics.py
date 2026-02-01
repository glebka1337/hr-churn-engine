import logging
from typing import List
from src.core.interfaces.analytics import IAnalyticsRepository
from src.core.interfaces.cache import ICache
from src.core.interfaces.services import IAnalyticsService
from src.core.exceptions import InfrastructureError
from src.schemas.analytics import DepartmentAttritionMetric

logger = logging.getLogger(__name__)

CACHE_KEY_DEPT_METRICS = "analytics:department_metrics"
CACHE_TTL = 300  # 5 minutes

class AnalyticsService(IAnalyticsService):
    def __init__(self, repo: IAnalyticsRepository, cache: ICache):
        self.repo = repo
        self.cache = cache

    async def get_department_metrics(self) -> List[DepartmentAttritionMetric]:
        # Try cache
        try:
            cached_data = await self.cache.get(CACHE_KEY_DEPT_METRICS)
            if cached_data:
                logger.info("Serving department metrics from cache")
                return [DepartmentAttritionMetric(**item) for item in cached_data]
        except Exception as e:
            logger.warning(f"Cache get failed: {e}")
            # We don't raise here, just proceed to DB

        # Fetch from DB
        try:
            metrics = await self.repo.get_department_metrics()
        except Exception as e:
            logger.error(f"Database query failed: {e}")
            raise InfrastructureError(f"Failed to fetch analytics data: {e}")
        
        # Set cache
        try:
            # Pydantic v2 dump
            data_to_cache = [m.model_dump() for m in metrics]
            await self.cache.set(CACHE_KEY_DEPT_METRICS, data_to_cache, ttl=CACHE_TTL)
        except Exception as e:
            logger.warning(f"Cache set failed: {e}")
            
        return metrics