from unittest.mock import MagicMock

import pytest

from api.blueprints.ws import handle_inventory_ws, inventory_ws
from services.ws_hub import ConnectionHub, hub


class FakeWs:
    def __init__(self, messages: list[str | None]) -> None:
        self._messages = list(messages)
        self.sent: list[str] = []
        self.closed: tuple[int | None, str | None] | None = None

    def send(self, message: str) -> None:
        self.sent.append(message)

    def receive(self) -> str | None:
        if not self._messages:
            return None
        return self._messages.pop(0)

    def close(self, reason: int | None = None, message: str | None = None) -> None:
        self.closed = (reason, message)


@pytest.fixture(autouse=True)
def clean_hub():
    hub.active.clear()
    yield
    hub.active.clear()


@pytest.mark.unit
def test_ws_ping_and_disconnect():
    ws = FakeWs(['{"action":"ping"}', None])
    inventory_ws(ws)
    assert any('inventory-ws-ready' in item for item in ws.sent)
    assert any('pong' in item for item in ws.sent)
    assert ws not in hub.active


@pytest.mark.unit
def test_ws_invalid_json():
    ws = FakeWs(['{bad-json'])
    handle_inventory_ws(ws)
    assert ws.closed == (1008, 'Invalid JSON')


@pytest.mark.unit
def test_ws_unsupported_action():
    ws = FakeWs(['{"action":"nope"}'])
    handle_inventory_ws(ws)
    assert ws.closed == (1008, 'Unsupported action')


@pytest.mark.unit
def test_ws_non_dict_payload():
    ws = FakeWs(['[1,2,3]'])
    handle_inventory_ws(ws)
    assert ws.closed == (1008, 'Unsupported action')


@pytest.mark.unit
def test_connection_hub_broadcast_and_stale():
    local_hub = ConnectionHub()
    good = MagicMock()
    bad = MagicMock()
    bad.send.side_effect = RuntimeError('gone')
    local_hub.connect(good)
    local_hub.connect(bad)
    local_hub.broadcast({'type': 'stock_changed', 'sku': 'A'})
    good.send.assert_called_once()
    assert bad not in local_hub.active
    assert good in local_hub.active
    local_hub.disconnect(good)
    local_hub.disconnect(good)
    assert good not in local_hub.active
