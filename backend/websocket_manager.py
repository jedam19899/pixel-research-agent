"""
FILE 2: backend/websocket_manager.py — The Real-Time Broadcaster
================================================================
This file manages the list of all connected browser clients and
provides a simple broadcast() function to send messages to all of them.

Think of it like a PA system in a school:
  - manager.connect()    → a student walks into the room
  - manager.disconnect() → a student leaves the room
  - manager.broadcast()  → the principal makes an announcement to EVERYONE
  - websocket.send_json() → a private message to ONE student

CONCEPTS INTRODUCED:
  - A "connection manager" pattern (standard in WebSocket apps)
  - Python lists as a live registry of connected clients
  - try/except inside a broadcast (one bad connection shouldn't kill the rest)
"""

from fastapi import WebSocket
import json


class ConnectionManager:
    """
    Manages all active WebSocket connections.
    A single global instance of this class is shared across the entire app.
    """

    def __init__(self):
        # This list holds every browser tab currently connected
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accepts a new connection and registers it."""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """Removes a connection when the browser disconnects."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        """
        Sends a message to ALL connected clients simultaneously.
        Used by the agent pipeline to animate ALL open browser windows at once.
        """
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                # If one client crashes, skip it — don't kill the whole broadcast
                self.disconnect(connection)

    async def send_agent_event(self, agent: str, action: str, message: str, extra: dict = None):
        """
        Convenience wrapper that formats a standard agent event payload.
        Called by each agent as it transitions through states.

        Payload shape (what the Phaser.js frontend will receive):
        {
            "type":    "agent_event",
            "agent":   "researcher" | "writer" | "judge",
            "action":  "searching" | "writing" | "grading" | "rejected" | "complete",
            "message": "The text that appears in the sprite's speech bubble",
            "extra":   { ...any additional data like scores, citations... }
        }
        """
        payload = {
            "type": "agent_event",
            "agent": agent,
            "action": action,
            "message": message,
            "extra": extra or {}
        }
        await self.broadcast(payload)


# =====================================================================
# GLOBAL SINGLETON INSTANCE
# =====================================================================
# This single instance is imported by main.py and all agent files.
# Because Python caches imports, everyone shares the SAME object —
# meaning the agents and main.py all use the same connection list.

manager = ConnectionManager()
