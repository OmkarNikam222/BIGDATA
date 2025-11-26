from pydantic import BaseSettings

class Settings(BaseSettings):
    COSMOS_ENDPOINT: str
    COSMOS_KEY: str
    COSMOS_DB: str = "bigdata-db"
    COSMOS_CONTAINER_RAW: str = "rawdata"
    COSMOS_CONTAINER_CLEAN: str = "cleandata"
    COSMOS_CONTAINER_AGG: str = "aggdata"

    class Config:
        env_file = ".env"

settings = Settings()
