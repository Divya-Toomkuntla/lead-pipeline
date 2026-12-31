import pytest

import main


@pytest.fixture(autouse=True)
def fresh_app(tmp_path, monkeypatch):
    """Each test gets an empty database and no real API keys."""
    monkeypatch.setattr(main, "DB", str(tmp_path / "test.db"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("HUBSPOT_TOKEN", raising=False)
    main.init_db()


def add_lead(email="asha@example.com"):
    return main.receive_lead(main.Lead(name="Asha", email=email, company="Acme"))


def test_new_lead_is_saved():
    assert add_lead()["status"] == "saved"
    assert len(main.list_leads()) == 1


def test_same_email_is_not_saved_twice():
    add_lead("asha@example.com")
    assert add_lead("ASHA@example.com")["status"] == "duplicate"
    assert len(main.list_leads()) == 1


def test_lead_is_kept_when_apis_are_unavailable():
    result = add_lead()
    assert result["score"] == "not scored: no API key"
    assert result["hubspot"] == "skipped: no token"


def test_retry_finishes_unfinished_leads(monkeypatch):
    add_lead()
    monkeypatch.setattr(main, "score_lead", lambda company: "warm")
    monkeypatch.setattr(main, "send_to_hubspot", lambda name, email, company: "sent")
    assert main.retry_failed() == {"retried": 1}
    assert main.retry_failed() == {"retried": 0}


def test_wrong_secret_is_refused(monkeypatch):
    monkeypatch.setenv("WEBHOOK_SECRET", "right")
    with pytest.raises(main.HTTPException):
        main.check_secret("wrong")
    main.check_secret("right")


def test_private_addresses_are_blocked():
    assert not main.is_public_url("https://127.0.0.1")
    assert not main.is_public_url("http://example.com")
