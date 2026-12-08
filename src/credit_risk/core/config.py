
from pathlib import Path

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class DatabaseSettings(BaseSettings):
    host: str = "localhost"
    port: int = 5432
    name: str = "credit_risk_db"
    user: str = "credit_risk_user"
    password: str = "change_me"

    model_config = SettingsConfigDict(
        env_prefix="DATABASE_",
        env_file=".env",
        extra="ignore",
    )


class ApplicationSettings(BaseSettings):
    app_name: str = "Enterprise Credit Risk Analytics"
    app_env: str = "development"
    debug: bool = False
    log_level: str = "INFO"
    random_seed: int = 42

    database: DatabaseSettings = Field(
        default_factory=DatabaseSettings
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


def load_yaml_config() -> dict:
    config_path = PROJECT_ROOT / "config" / "settings.yaml"

    with config_path.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a YAML mapping")

    return config


def get_settings() -> ApplicationSettings:
    return ApplicationSettings()
