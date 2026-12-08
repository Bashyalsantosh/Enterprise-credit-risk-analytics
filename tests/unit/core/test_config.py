from credit_risk.core.config import ApplicationSettings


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
