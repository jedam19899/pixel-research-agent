"""
FILE 10: benchmark/benchmark.py — The Terminal Validation Test
==============================================================
Runs the backend state machine without WebSockets or frontend code
to prove our engine works perfectly before throwing JavaScript at it.
"""

import sys
import os
import asyncio
from dotenv import load_dotenv

# Load the .env file so the Agent API keys are populated
load_dotenv()

# Add the parent directory to Python's sys.path so we can import our modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from orchestrator.pipeline import run_research_pipeline

class DummyWebSocketManager:
    """A fake websocket manager that just prints events to terminal."""
    async def send_agent_event(self, agent: str, action: str, message: str, extra: dict = None):
        color = "\033[96m" if agent == "researcher" else "\033[93m" if agent == "writer" else "\033[95m"
        reset = "\033[0m"
        print(f"{color}[{agent.upper()}] {action.upper()} - {message}{reset}")

async def test_run():
    from backend.database import create_tables, initialize_database
    conn = initialize_database()
    create_tables(conn)
    conn.close()
    topic = "The discovery and properties of the Higgs Boson particle"
    print(f"Starting Offline Benchmark Test on Topic: {topic}")
    dummy_ws = DummyWebSocketManager()
    await run_research_pipeline(topic, dummy_ws)

if __name__ == "__main__":
    asyncio.run(test_run())
