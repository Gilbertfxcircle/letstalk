from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Ride Link Africa API"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    token_exp_minutes: int = 1440
    database_url: str = "postgresql+psycopg2://postgres:postgres@db:5432/ridelink"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
