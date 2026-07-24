"""WebSocket blueprint for inventory live events."""

import json

from flask import Blueprint, Flask
from flask_sock import Sock

from services.ws_hub import hub

bp = Blueprint('ws', __name__)
sock = Sock()


def handle_inventory_ws(ws) -> None:
    """Handle one inventory websocket connection lifecycle.

    Args:
        ws: Connected websocket object supporting send/receive/close.
    """
    hub.connect(ws)
    try:
        ws.send(json.dumps({'type': 'connected', 'message': 'inventory-ws-ready'}))
        while True:
            raw = ws.receive()
            if raw is None:
                break
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                ws.close(reason=1008, message='Invalid JSON')
                break

            action = payload.get('action') if isinstance(payload, dict) else None
            if action == 'ping':
                ws.send(json.dumps({'type': 'pong'}))
                continue

            ws.close(reason=1008, message='Unsupported action')
            break
    finally:
        hub.disconnect(ws)


def inventory_ws(ws) -> None:
    """Flask-Sock route entrypoint for ``/ws/inventory``.

    Args:
        ws: Connected websocket object.
    """
    handle_inventory_ws(ws)


sock.route('/ws/inventory')(inventory_ws)


def init_sock(app: Flask) -> None:
    """Bind flask-sock to the application.

    Args:
        app: Flask application instance.
    """
    sock.init_app(app)
