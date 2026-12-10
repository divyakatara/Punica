"""Load the curated ingredient list.  Run from backend/:  python -m scripts.seed_ingredients"""

from app.db import SessionLocal
from app.services.catalog import load_seed, seed_ingredients

if __name__ == "__main__":
    with SessionLocal() as db:
        added = seed_ingredients(db)
    print(f"{len(load_seed())} curated ingredients ({added} new).")
