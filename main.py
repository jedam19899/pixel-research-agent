"""
FILE 1: main.py — The Application Entry Point
==============================================
This is the front door of the entire Pixel Research Agent system.
It does three jobs:
  1. Starts the FastAPI web server (serves the pixel game UI)
  2. Manages WebSocket connections (the live intercom to the frontend)
  3. Exposes an HTTP endpoint to kick off a research pipeline run

CONCEPTS INTRODUCED:
  - FastAPI: A modern Python web framework for building APIs
  - @app.get / @app.websocket: "Route decorators" — they tell FastAPI
    which URL path triggers which Python function
  - WebSocket: A persistent 2-way connection (unlike HTTP which is 1-shot)
  - StaticFiles: Serving HTML/JS/CSS files directly from FastAPI
  - uvicorn: The ASGI server that actually runs FastAPI (like a race car engine)
"""

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

load_dotenv()

# =====================================================================
# THE APP LIFESPAN (Startup & Shutdown Logic)
# =====================================================================
# The lifespan function runs ONCE when the server boots up and once
# when it shuts down. It's where we initialize shared resources.

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs setup code at startup and cleanup code at shutdown."""
    print("[BOOT] Pixel Research Agent booting up...")
    # GAP 1: Initialize the database (call create_tables from backend/database.py)
    from backend.database import create_tables, initialize_database
    db_conn = initialize_database()
    create_tables(db_conn)
    db_conn.close()
    print("[READY] Server ready! Visit http://localhost:8000")
    yield  # Everything above 'yield' runs at startup; below runs at shutdown
    print("[SHUTDOWN] Pixel Research Agent shutting down.")


# =====================================================================
# THE FASTAPI APP INSTANCE
# =====================================================================
app = FastAPI(
    title="Pixel Research Agent",
    description="A multi-agent AI research system with a Pokémon-style pixel frontend.",
    lifespan=lifespan
)


# =====================================================================
# SERVE THE PIXEL GAME FRONTEND (Static Files)
# =====================================================================
# This single line tells FastAPI: "if someone requests a file from
# /static/..., go find it in the local static/ folder and return it."
# This is how our index.html, Phaser.js, and sprite images get served.

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# =====================================================================
# HTTP ROUTES
# =====================================================================

@app.get("/")
async def serve_game():
    """
    When a browser visits http://localhost:8000, return the pixel game page.
    FileResponse sends the HTML file directly to the browser.
    """
    index_path = os.path.join(STATIC_DIR, "index.html")
    return FileResponse(index_path)


@app.get("/health")
async def health_check():
    """Simple health check endpoint to confirm the server is alive."""
    return {"status": "ok", "message": "Pixel Research Agent is running!"}


# =====================================================================
# WEBSOCKET ROUTE — THE REAL-TIME INTERCOM
# =====================================================================
# A WebSocket connection is different from a normal HTTP request.
# HTTP: Browser asks → Server answers → Connection closes. (Like a text message)
# WebSocket: Browser connects → Connection stays open FOREVER → both sides
#            can send messages at any time.  (Like a phone call)
#
# When the pixel frontend opens this connection, we can stream
# every agent's thoughts directly to the sprites in real-time.

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Manages the WebSocket connection lifecycle for one browser client.

    FLOW:
      1. Browser connects → we accept() and register it
      2. Browser sends a research topic → we start the agent pipeline
      3. Pipeline broadcasts events → sprites animate in real-time
      4. Pipeline finishes → connection stays open for the next run
      5. Browser closes tab → WebSocketDisconnect exception → we clean up
    """
    from backend.websocket_manager import manager

    await manager.connect(websocket)
    print(f"[WS] New pixel client connected! Total: {len(manager.active_connections)}")

    try:
        while True:
            # Wait for the browser to send a research topic
            data = await websocket.receive_json()
            topic = data.get("topic", "").strip()

            if not topic:
                await websocket.send_json({"type": "error", "message": "Topic cannot be empty."})
                continue

            print(f"[RESEARCH] Research request received: '{topic}'")

            # GAP 2: Kick off the research pipeline
            from orchestrator.pipeline import run_research_pipeline
            await run_research_pipeline(topic, manager)

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print(f"[WS] Client disconnected. Total: {len(manager.active_connections)}")


# =====================================================================
# APPLICATION ENTRY POINT
# =====================================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # Auto-restarts server when you save any Python file
    )
