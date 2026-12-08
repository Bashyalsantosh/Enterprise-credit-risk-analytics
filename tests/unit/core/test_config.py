from credit_risk.core.config import (
    ApplicationSettings,
    load_yaml_config,
)


def test_application_settings_defaults():
    settings = ApplicationSettings()

    assert settings.app_env == "development"
    assert settings.random_seed == 42
    assert settings.debug is False


def test_database_settings_defaults():
    settings = ApplicationSettings()

    assert settings.database.host == "localhost"
    assert settings.database.port == 5432
    assert settings.database.name == "credit_risk_db"


def test_yaml_configuration():
    config = load_yaml_config()

    assert config["application"]["name"] == "Enterprise Credit Risk Analytics"
    assert config["data"]["customer_count"] == 1000
    assert config["data"]["loan_count"] == 5000
    assert config["risk"]["npl_days_past_due"] == 90
