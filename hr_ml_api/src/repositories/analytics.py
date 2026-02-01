from typing import List
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.interfaces.analytics import IAnalyticsRepository
from src.schemas.analytics import DepartmentAttritionMetric

from src.core.config import settings

class SqlAlchemyAnalyticsRepository(IAnalyticsRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_department_metrics(self) -> List[DepartmentAttritionMetric]:
        query = text(f"SELECT * FROM {settings.DBT_SCHEMA_MARTS}.department_attrition_metrics")
        result = await self.session.execute(query)
        rows = result.mappings().all()
        return [DepartmentAttritionMetric(**row) for row in rows]
