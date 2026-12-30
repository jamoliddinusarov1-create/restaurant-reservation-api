from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Restaurant Reservation API"
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    # Restoranlar ishlaydigan vaqt mintaqasi: bronlar bazada shu mintaqada saqlanadi
    TIMEZONE: str = "Asia/Tashkent"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()