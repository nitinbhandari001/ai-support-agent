"""Seed the database with sample support tickets."""
from __future__ import annotations
import argparse
from typing import Any


def seed_customers(count: int = 10) -> list[str]:
    """Create sample customers. Returns list of customer IDs."""
    raise NotImplementedError("TODO")


def seed_tickets(customer_ids: list[str], count: int = 20) -> None:
    """Create sample tickets assigned to customers."""
    raise NotImplementedError("TODO")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--customers", type=int, default=10)
    parser.add_argument("--tickets", type=int, default=20)
    args = parser.parse_args()
    ids = seed_customers(args.customers)
    seed_tickets(ids, args.tickets)
    print(f"Seeded {args.customers} customers, {args.tickets} tickets.")


if __name__ == "__main__":
    main()
