import pytest

from app.routes import chat as chat_route
from app.services import chat_safety
from app.services.ai import AIError
from app.services.ai.mock import MOCK_PREFIX, MockProvider
from tests.test_insights_api import seed_history


class Recorder(MockProvider):
    def __init__(self, fail=False):
        self.calls, self.fail = [], fail

    def chat(self, system, turns):
        self.calls.append((system, turns))
        if self.fail:
            raise AIError("The AI service is busy. Try again in a minute.")
        return super().chat(system, turns)


@pytest.fixture
def provider(monkeypatch):
    recorder = Recorder()
    monkeypatch.setattr(chat_route, "get_provider", lambda: recorder)
    return recorder


def ask(client, headers, message, history=()):
    return client.post("/chat", json={"message": message, "history": list(history)}, headers=headers)


def test_requires_login(client):
    assert client.post("/chat", json={"message": "hi"}).status_code == 401


def test_mock_reply_is_labelled(client, alice):
    body = ask(client, alice[0], "Why did I break out this week?").json()
    assert body["reply"].startswith(MOCK_PREFIX) and body["is_demo"] and body["safety"] is None


def test_context_is_built_on_the_server(client, alice, db, provider):
    headers, user_id = alice
    client.put("/profile", json={"name": "Alice Secretname", "skin_types": ["oily"], "city": "Pune"}, headers=headers)
    seed_history(db, user_id)
    client.post("/insights/recompute", headers=headers)
    body = ask(client, headers, "Why did I break out?").json()

    system = provider.calls[0][0]
    for expected in ("Skin type: oily", "Night Cream", "flare days:", "high confidence", "never claim"):
        assert expected.lower() in system.lower()
    for private in ("alice@example.com", "Secretname", "Pune"):
        assert private not in system
    assert "Night Cream" in body["reply"]  # the demo reply surfaces the patterns


def test_only_your_own_data_reaches_the_model(client, alice, bob, db, provider):
    seed_history(db, alice[1])
    ask(client, bob[0], "What is on my shelf?")
    assert "Night Cream" not in provider.calls[0][0]


def test_history_is_trimmed_to_start_with_the_user(client, alice, provider):
    history = [{"role": r, "content": f"turn {i}"} for i, r in enumerate(["user", "assistant"] * 8)]
    ask(client, alice[0], "and now?", history[1:])
    turns = provider.calls[0][1]
    assert turns[0].role == "user" and turns[-1].content == "and now?" and len(turns) <= 11


@pytest.mark.parametrize("message", [
    "My lips are swollen after the new mask", "swelling all over my face", "I can't breathe properly",
    "my throat feels tight",
])
def test_urgent_signs_skip_the_model(client, alice, provider, message):
    body = ask(client, alice[0], message).json()
    assert body["safety"]["level"] == "urgent" and body["reply"] is None
    assert provider.calls == []


@pytest.mark.parametrize("message", [
    "I have hives on my neck", "a painful cyst on my chin", "the rash is spreading", "my eyelids are red and itchy",
])
def test_concerning_signs_add_a_notice(client, alice, provider, message):
    body = ask(client, alice[0], message).json()
    assert body["safety"]["level"] == "see_dermatologist" and body["reply"]


@pytest.mark.parametrize("message", [
    "Which eye cream type suits me?", "Is my routine too harsh?", "What should I patch-test first?",
])
def test_ordinary_questions_have_no_notice(message):
    assert chat_safety.check(message) is None


def test_provider_failure(client, alice, monkeypatch):
    monkeypatch.setattr(chat_route, "get_provider", lambda: Recorder(fail=True))
    assert ask(client, alice[0], "hello").json()["error"]["code"] == "ai_unavailable"
    # the safety notice still gets through
    assert ask(client, alice[0], "painful cyst").json()["safety"]["level"] == "see_dermatologist"


def test_input_limits(client, alice):
    assert ask(client, alice[0], "   ").status_code == 422
    assert ask(client, alice[0], "x" * 1001).status_code == 422
