"""MBTA endpoints, run against a fake client so no network is needed."""


def test_predictions_need_a_stop_or_route(client):
    # Used to come back as a 500 because the 400 was swallowed by a broad except.
    assert client.post("/mbta/predictions", json={}).status_code == 400


def test_predictions_translate_names_to_ids_and_speak(client):
    r = client.post("/mbta/predictions", json={"stop": "Park Street", "route": "Red Line", "limit": 3}).json()
    kind, kw = client.fake_mbta.calls[-1]
    assert kind == "predictions"
    assert kw["stop"] == "place-pktrm" and kw["route"] == "Red"
    assert r["spoken_predictions"] == ["Red Line at Park Street is Approaching"]


def test_no_alerts_reads_as_all_clear(client):
    r = client.post("/mbta/alerts", json={"route": "Orange Line"}).json()
    assert r["count"] == 0
    assert "running normally" in r["message_for_ivr"]


def test_routes_are_listed_for_speech(client):
    r = client.post("/mbta/routes", json={"route_type": "1"}).json()
    assert r["message_for_ivr"].startswith("I found 2 subway routes")
