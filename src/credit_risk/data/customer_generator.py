
from __future__ import annotations

import numpy as np
import pandas as pd


def generate_customers(
    count: int = 1000,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate reproducible synthetic banking customers."""

    if count <= 0:
        raise ValueError("Customer count must be greater than zero")

    rng = np.random.default_rng(seed)

    customer_ids = [
        f"CUST{i:06d}" for i in range(1, count + 1)
    ]

    ages = rng.integers(21, 66, size=count)

    incomes = rng.integers(
        20000,
        300001,
        size=count,
    )

    employment_types = rng.choice(
        ["Salaried", "Self-employed", "Business"],
        size=count,
        p=[0.60, 0.25, 0.15],
    )

    cities = rng.choice(
        ["Kathmandu", "Pokhara", "Lalitpur", "Biratnagar"],
        size=count,
    )

    customers = pd.DataFrame(
        {
            "customer_id": customer_ids,
            "age": ages,
            "monthly_income": incomes,
            "employment_type": employment_types,
            "city": cities,
        }
    )

    return customers
