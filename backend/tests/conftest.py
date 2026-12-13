import os

# Set before the app is imported so tests never read a developer's real settings.
os.environ.update(DATABASE_URL="sqlite://", JWT_SECRET="test-secret-that-is-long-enough-for-hs256-signing",
                  AI_PROVIDER="mock", VAPID_PUBLIC_KEY="", VAPID_PRIVATE_KEY="", SCHEDULER_ENABLED="false")

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool, StaticPool

from app.db import Base, get_db, make_engine
from app.main import app
from app.models import Product, UserProduct


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Any test that tries to reach the internet fails; external calls must be mocked."""

    def blocked(self, request):
        raise httpx.ConnectError(f"Network blocked in tests: {request.url}", request=request)

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", blocked)


@pytest.fixture
def session_factory():
    url = os.environ.get("TEST_DATABASE_URL")
    if url:
        engine = make_engine(url, poolclass=NullPool)
        Base.metadata.drop_all(engine)  # a throwaway database: every test starts empty
    else:
        engine = make_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, expire_on_commit=False)
    engine.dispose()


@pytest.fixture
def db(session_factory):
    with session_factory() as session:
        yield session


@pytest.fixture
def client(session_factory):
    def override():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def signup(client, email="a@example.com", password="correct-horse"):
    response = client.post("/auth/signup", json={"email": email, "password": password})
    assert response.status_code == 201, response.text
    body = response.json()
    return {"Authorization": f"Bearer {body['access_token']}"}, body["user"]["id"]


@pytest.fixture
def alice(client):
    return signup(client, "alice@example.com")


@pytest.fixture
def bob(client):
    return signup(client, "bob@example.com")


def shelve(db, user_id, name="Serum"):
    """Put a bare product on a user's shelf and return its id."""
    product = Product(name=name, source="manual", contributed_by=user_id)
    db.add(product)
    db.flush()
    db.add(UserProduct(user_id=user_id, product_id=product.id))
    db.commit()
    return product.id
