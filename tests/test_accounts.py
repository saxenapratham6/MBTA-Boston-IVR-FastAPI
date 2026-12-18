"""Account flows the voice agent drives: lookup, verify, fund, activate, register."""
import main


def test_health(client):
    assert client.get("/health").json()["status"] == "healthy"


def test_lookup_registered_caller_gets_spoken_fields(client):
    r = client.post("/users/lookup", json={"Phone": "9998887777"}).json()
    assert r["registered"] is True
    assert r["name"] == "Sarah Smith"
    assert r["phone_spoken"] == "999, 888, 7777"
    assert r["balance_spoken"] == "150 dollars"
    assert any("Monthly pass" in i for i in r["insights"])


def test_lookup_unknown_caller_gets_ivr_prompt(client):
    r = client.post("/users/lookup", json={"Phone": "0000000000"}).json()
    assert r["registered"] is False
    assert "transit ID" in r["message_for_ivr"]


def test_suspended_account_is_flagged(client):
    r = client.post("/users/lookup", json={"Phone": "6175550142"}).json()
    assert r["is_suspended"] is True


def test_currency_is_spoken_exactly():
    # 450.75 used to be read as "74 cents" because of float truncation.
    assert main.format_currency_for_speech(450.75) == "450 dollars and 75 cents"
    assert main.format_currency_for_speech(0.29) == "0 dollars and 29 cents"
    assert main.format_currency_for_speech(32) == "32 dollars"


def test_verify_account_rejects_wrong_pin(client):
    r = client.post("/users/verify-account",
                    json={"Phone": "9998887777", "account_number": "ACC-2024-001", "aac": "0000"}).json()
    assert r["verified"] is False


def test_add_funds_updates_balance(client):
    r = client.post("/users/add-funds",
                    json={"Phone": "9998887777", "amount": 50, "payment_method_id": "pm_visa_001"}).json()
    assert r["success"] is True
    assert r["new_balance"] == 200.0
    again = client.post("/users/lookup", json={"Phone": "9998887777"}).json()
    assert again["card_balance"] == 200.0


def test_expired_payment_method_is_refused(client):
    r = client.post("/users/add-funds",
                    json={"Phone": "6175550199", "amount": 10, "payment_method_id": "pm_visa_expired"}).json()
    assert r.get("success") is not True


def test_activate_card_is_a_real_state_change(client):
    first = client.post("/users/activate-card", json={"Phone": "6175550123", "confirm": True}).json()
    assert first["success"] is True and first["new_status"] == "activated"
    second = client.post("/users/activate-card", json={"Phone": "6175550123", "confirm": True}).json()
    assert second["already_active"] is True


def test_history_rejects_unknown_type(client):
    assert client.post("/users/history", json={"Phone": "9998887777", "history_type": "x"}).status_code == 400


def test_register_new_phone_after_verification(client):
    r = client.post("/users/register-phone", json={
        "new_phone": "6175550100", "account_number": "ACC-2024-001", "transit_id": "TID-5551234", "aac": "1234"}).json()
    assert r["success"] is True
    assert client.post("/users/lookup", json={"Phone": "6175550100"}).json()["name"] == "Sarah Smith"
