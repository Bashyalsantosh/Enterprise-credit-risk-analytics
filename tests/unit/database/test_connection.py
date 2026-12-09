
from unittest.mock import MagicMock, patch

import pytest

from credit_risk.database.connection import get_db


def test_get_db_yields_session():
    mock_db = MagicMock()

    with patch(
        "credit_risk.database.connection.SessionLocal",
        return_value=mock_db,
    ):
        db_generator = get_db()
        db = next(db_generator)

        assert db is mock_db

        db_generator.close()

        mock_db.close.assert_called_once()


def test_get_db_closes_session_after_exception():
    mock_db = MagicMock()

    with patch(
        "credit_risk.database.connection.SessionLocal",
        return_value=mock_db,
    ):
        db_generator = get_db()

        db = next(db_generator)
        assert db is mock_db

        with pytest.raises(RuntimeError):
            db_generator.throw(RuntimeError("Database operation failed"))

        mock_db.close.assert_called_once()


def test_get_db_closes_session_on_normal_completion():
    mock_db = MagicMock()

    with patch(
        "credit_risk.database.connection.SessionLocal",
        return_value=mock_db,
    ):
        db_generator = get_db()

        next(db_generator)

        with pytest.raises(StopIteration):
            next(db_generator)

        mock_db.close.assert_called_once()
