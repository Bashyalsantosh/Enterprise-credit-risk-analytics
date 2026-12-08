# Enterprise Credit Risk Analytics Platform

An end-to-end banking credit risk analytics platform.

## Objectives

- Customer and loan portfolio analytics
- Probability of Default (PD)
- Loss Given Default (LGD)
- Exposure at Default (EAD)
- Expected Credit Loss (ECL)
- Non-Performing Loan (NPL) monitoring
- Credit default prediction
- Enterprise risk reporting

## Technology

- Python 3.12
- Pandas and NumPy
- PostgreSQL
- Scikit-learn
- SQLAlchemy
- Pytest
- Ruff
- Power BI

## Installation

```bash
python -m pip install -e ".[dev]"
python -m pytest -v

## Step 6.11: Create Python Environment

```bash
rm -rf .venv

/usr/bin/python3.12 -m venv .venv

source .venv/bin/activate
python --version
which python

ls -l pyproject.toml README.md
python -m pip install --upgrade pip

python -m pip install -e ".[dev]"
python -c "import numpy, pandas, scipy, sklearn, sqlalchemy; print('CORE IMPORTS: PASS')"

python -m pytest --version

python -m ruff --version

python -m pip show enterprise-credit-risk-analytics

python -m ruff check .
pwd
mkdir -p config src/credit_risk/core tests/unit/core
touch src/credit_risk/core/__init__.py
cat > .env.example <<'EOF'
APP_NAME=Enterprise Credit Risk Analytics
APP_ENV=development
DEBUG=false
LOG_LEVEL=INFO

DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=credit_risk_db
DATABASE_USER=credit_risk_user
DATABASE_PASSWORD=change_me

RANDOM_SEED=42
