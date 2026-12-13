"""Create or refresh the demo account in the deployed database, from your own computer.

    python -m scripts.seed_deployed_demo

It asks for the database URL (the same value you gave Render as DATABASE_URL). Nothing is saved:
the URL is not echoed, written to disk or left in your shell history. Running it again replaces the
demo account only, which also moves its 60 days of history up to today.
"""

import os
import sys
from getpass import getpass
from urllib.parse import urlsplit


def main() -> None:
    url = os.environ.get("DEPLOY_DATABASE_URL") or getpass("Paste the database URL (it stays hidden), then Enter: ")
    url = url.strip().strip("\"'")
    if not url.startswith(("postgres://", "postgresql://", "postgresql+psycopg://")):
        sys.exit("That is not a PostgreSQL URL. It should start with postgresql://")
    if "[YOUR-PASSWORD]" in url:
        sys.exit("Replace [YOUR-PASSWORD] in the URL with your database password first.")

    # Set before the app is imported, so it wins over backend/.env.
    os.environ["DATABASE_URL"] = url
    from sqlalchemy import inspect
    from sqlalchemy.exc import SQLAlchemyError

    from app.db import SessionLocal, engine
    from app.services.catalog import seed_ingredients, seed_starter_catalog
    from scripts.seed_demo_user import EMAIL, PASSWORD, seed_demo

    print(f"Connecting to {urlsplit(url).hostname} ...")
    try:
        if not inspect(engine).has_table("users"):
            sys.exit("The tables are not there yet. Wait for Render's first deploy to finish, then try again.")
        with SessionLocal() as db:
            seed_ingredients(db)
            seed_starter_catalog(db)
            print("Creating 60 days of demo history (up to a minute or two over the internet) ...")
            seed_demo(db)
    except SQLAlchemyError as error:
        # The message can contain the URL, so only the kind of failure is shown.
        sys.exit(f"Could not finish: {type(error).__name__}. Check the password and that you used the "
                 "Session pooler URL.")
    print(f"Done. Demo login: {EMAIL} / {PASSWORD}")


if __name__ == "__main__":
    main()
