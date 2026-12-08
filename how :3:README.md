# Enterprise-credit-risk-analytics

# Enterprise Credit Risk Analytics Platform

An end-to-end banking credit risk analytics platform.

## Objectives

- Customer and loan portfolio analytics
- Credit default prediction
- Probability of Default (PD)
- Loss Given Default (LGD)
- Exposure at Default (EAD)
- Expected Credit Loss (ECL)
- Non-Performing Loan (NPL) monitoring
- Risk reporting and visualization

## Technology Stack

- Python 3.12
- Pandas and NumPy
- PostgreSQL
- Scikit-learn
- SQLAlchemy
- Pytest
- Ruff
- Power BI

## Project Structure

```text
config/
data/
src/credit_risk/
tests/
notebooks/
sql/
reports/
docs/
```

## Installation

```bash
python -m pip install -e ".[dev]"
```

## Testing

```bash
python -m pytest -v
```

## Code Quality

```bash
python -m ruff check .
```

