from contextlib import asynccontextmanager
from fastapi import FastAPI
import logging
from src.core.config import settings
from src.services.s3 import S3Service
from src.services.ml import ml_service
from src.core.interfaces.storage import IStorageService
from src.infra.redis import init_redis_pool, close_redis_pool, get_redis_client
from src.infra.db import check_db_health, close_db_connections

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logger.info("Starting services...")
        
        await init_redis_pool()
        
        if not await check_db_health():
            raise ConnectionError("Postgres is not reachable!")
            
        redis = await get_redis_client()
        try:
            await redis.ping()
        except Exception:
            raise ConnectionError("Redis is not reachable!")
            
        logger.info("Infra (DB + Redis) is healthy.")

        s3: IStorageService = S3Service()
        metadata = s3.download_model(settings.LOCAL_MODEL_PATH)
        
        ml_service.metadata = metadata # type: ignore
        ml_service.load_model(settings.LOCAL_MODEL_PATH)
        
        logger.info("System initialized successfully")
        
    except Exception as e:
        logger.critical(f"Startup failed: {e}")
        raise e
        
    yield
    
    logger.info("Shutting down...")
    await close_redis_pool()
    await close_db_connections()