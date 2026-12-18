import copy
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main  # noqa: E402

_PRISTINE = copy.deepcopy(main.MOCK_DATABASE)


class FakeMBTA:
    """Stands in for the live MBTA V3 API so tests run offline."""

    def __init__(self):
        self.calls = []

    async def get_predictions(self, **kw):
        self.calls.append(("predictions", kw))
        return {
            "data": [
                {"type": "prediction", "attributes": {"arrival_time": None, "departure_time": None, "status": "Approaching"},
                 "relationships": {"route": {"data": {"id": "Red"}}, "stop": {"data": {"id": "place-pktrm"}}}},
            ],
            "included": [
                {"type": "route", "id": "Red", "attributes": {"long_name": "Red Line"}},
                {"type": "stop", "id": "place-pktrm", "attributes": {"name": "Park Street"}},
            ],
        }

    async def get_alerts(self, **kw):
        self.calls.append(("alerts", kw))
        return {"data": []}

    async def get_routes(self, **kw):
        self.calls.append(("routes", kw))
        return {"data": [{"id": "Red", "attributes": {"long_name": "Red Line", "type": 1}},
                         {"id": "Orange", "attributes": {"long_name": "Orange Line", "type": 1}}]}


@pytest.fixture
def client(monkeypatch):
    main.MOCK_DATABASE.clear()
    main.MOCK_DATABASE.update(copy.deepcopy(_PRISTINE))
    fake = FakeMBTA()
    monkeypatch.setattr(main, "mbta_client", fake)
    with TestClient(main.app) as c:
        c.fake_mbta = fake
        yield c
