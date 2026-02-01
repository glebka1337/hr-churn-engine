from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Glebka Core API"
    
    S3_ENDPOINT_URL: str
    S3_ACCESS_KEY: str
    S3_SECRET_KEY: str
    S3_BUCKET_NAME: str = "hr-data"
    MODEL_PATH_S3: str = "models/prod/churn_model_latest.pkl"
    LOCAL_MODEL_PATH: str = "/tmp/churn_model.pkl"

    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int = 5432
    HR_DB_NAME: str
    DBT_SCHEMA_MARTS: str = "hr_marts"
    
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 5

    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.HR_DB_NAME}"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings() # type: ignore