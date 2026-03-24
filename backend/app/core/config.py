from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "T-Invest Pro Backend"
    debug: bool = False

    database_url: str = "postgresql+psycopg2://postgres:postgres@db:5432/trading"
    ml_service_url: str = "http://ml_service:8010"
    cors_origins: str = "http://localhost:5173"

    trading_mode: str = "sandbox"
    tinkoff_api_token: str = ""
    tinkoff_broker_account_id: str = ""
    allow_margin_trading: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
