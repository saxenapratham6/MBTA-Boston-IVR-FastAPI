"""Play a scripted phone call against the real API, in-process.

    python demo/simulate_call.py            # prints the call
    python demo/simulate_call.py --json     # prints each turn with the tool call and raw response

Every agent line is built from what the server actually returned (the `message_for_ivr`
and `*_spoken` fields), so this doubles as an end-to-end check of the voice flow.
Transit answers use a small offline sample so the demo runs without network access.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main  # noqa: E402


class OfflineMBTA:
    async def get_predictions(self, **_):
        mk = lambda status: {"attributes": {"status": status},  # noqa: E731
                             "relationships": {"route": {"data": {"id": "Red"}}, "stop": {"data": {"id": "place-pktrm"}}}}
        return {"data": [mk("arriving in 2 minutes"), mk("arriving in 9 minutes")],
                "included": [{"type": "route", "id": "Red", "attributes": {"long_name": "Red Line"}},
                             {"type": "stop", "id": "place-pktrm", "attributes": {"name": "Park Street"}}]}

    async def get_alerts(self, **_):
        return {"data": []}


CALLER = "6175550123"  # Jamie Chen: bought a card two weeks ago, never activated it


def run() -> list[dict]:
    main.mbta_client = OfflineMBTA()
    c = TestClient(main.app)
    turns: list[dict] = []

    def tool(path: str, body: dict) -> dict:
        r = c.post(path, json=body)
        r.raise_for_status()
        return r.json()

    def say(who: str, text: str, call: tuple[str, dict, dict] | None = None):
        turns.append({"who": who, "text": text, **({"tool": call[0], "request": call[1], "response": call[2]} if call else {})})

    say("system", f"Incoming call from {main.format_phone_for_speech(CALLER)}")
    req = {"Phone": CALLER}
    who = tool("/users/lookup", req)
    first = who["name"].split()[0]
    hint = who["insights"][0] if who["insights"] else ""
    say("agent", f"Hi, is this {who['name']}? {hint}", ("/users/lookup", req, who))
    say("caller", "Yes. Can you turn my card on?")
    req = {"Phone": CALLER, "confirm": True}
    act = tool("/users/activate-card", req)
    say("agent", act["message_for_ivr"], ("/users/activate-card", req, act))
    say("caller", "When's the next Red Line at Park Street?")
    req = {"stop": "Park Street", "route": "Red Line", "limit": 2}
    pred = tool("/mbta/predictions", req)
    say("agent", pred["message_for_ivr"], ("/mbta/predictions", req, pred))
    say("caller", "Any delays?")
    req = {"route": "Red Line"}
    alerts = tool("/mbta/alerts", req)
    say("agent", f"{alerts['message_for_ivr']} Have a good trip, {first}!", ("/mbta/alerts", req, alerts))
    return turns


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    turns = run()
    if args.json:
        for t in turns:
            t.get("response", {}).pop("raw_data", None)
            t.get("response", {}).pop("predictions", None)
        print(json.dumps(turns, indent=2))
    else:
        for t in turns:
            tag = {"agent": "AGENT ", "caller": "CALLER", "system": "  ... "}[t["who"]]
            line = f"{tag}  {t['text']}"
            if "tool" in t:
                line = f"        -> POST {t['tool']}\n" + line
            print(line)
