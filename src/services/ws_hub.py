"""In-memory websocket connection hub."""

import json

from simple_websocket import Server as WebSocketServer


class ConnectionHub:
    """Track active websocket connections and broadcast messages."""

    def __init__(self) -> None:
        """Initialize an empty connection list."""
        self.active: list[WebSocketServer] = []

    def connect(self, websocket: WebSocketServer) -> None:
        """Register a connected websocket.

        Args:
            websocket: Active websocket connection.
        """
        self.active.append(websocket)

    def disconnect(self, websocket: WebSocketServer) -> None:
        """Unregister a websocket when present.

        Args:
            websocket: Connection to remove.
        """
        if websocket in self.active:
            self.active.remove(websocket)

    def broadcast(self, payload: dict[str, object]) -> None:
        """Send a JSON payload to all active connections.

        Args:
            payload: Event dictionary to serialize.
        """
        message = json.dumps(payload, default=str)
        stale: list[WebSocketServer] = []
        for connection in self.active:
            try:
                connection.send(message)
            except Exception:
                stale.append(connection)
        for connection in stale:
            self.disconnect(connection)


hub = ConnectionHub()
