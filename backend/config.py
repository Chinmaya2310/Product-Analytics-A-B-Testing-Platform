from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://analytics_user:analytics_pass@localhost:5432/analytics_db"
    SECRET_KEY: str = "dev-secret-key"
    DEBUG: bool = True
    APP_ENV: str = "development"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
