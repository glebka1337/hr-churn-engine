from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.infra.db import get_db
from src.infra.cache import RedisCacheService
from src.repositories.analytics import SqlAlchemyAnalyticsRepository
from src.services.analytics import AnalyticsService
from src.core.interfaces.services import IAnalyticsService

async def get_analytics_service(session: AsyncSession = Depends(get_db)) -> IAnalyticsService:
    repo = SqlAlchemyAnalyticsRepository(session)
    cache = RedisCacheService()
    return AnalyticsService(repo, cache)
