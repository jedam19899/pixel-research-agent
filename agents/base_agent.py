"""
FILE 5: agents/base_agent.py — The Shared Agent Blueprint
==========================================================
This is the BASE CLASS that all three agents (Researcher, Writer, Judge) inherit from.

WHY A BASE CLASS?
  Without this, each agent file would duplicate the same boilerplate:
    - Load the system prompt from prompts.yaml
    - Set up the LLM client
    - Broadcast WebSocket events
    - Handle retries on API failures
  With BaseAgent, we write that logic ONCE here and all three agents use it for free.

OOP VOCABULARY (new concepts introduced here):
  class Foo:                 → defines a new class (a blueprint for objects)
  class Bar(Foo):            → Bar INHERITS everything Foo has
  def __init__(self, ...)    → the constructor runs when you do Bar(...)
  super().__init__(...)      → call the PARENT class's __init__ first
  self.x = x                → store x as an attribute on THIS object instance
  async def run(self, ...)   → a method every child class MUST override

CONCEPTS INTRODUCED:
  - Abstract base class pattern (a blueprint with required method stubs)
  - async/await (you've seen this but now it's on class methods)
  - YAML loading with PyYAML
  - LangSmith tracing wrapper
"""

import os
import yaml
import asyncio
from abc import ABC, abstractmethod
from dotenv import load_dotenv

load_dotenv()

# Path to the prompts file — anchored to project root
PROMPTS_FILE = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'prompts', 'prompts.yaml')
)


def load_prompts() -> dict:
    """
    Loads all agent prompts from prompts.yaml and returns them as a dictionary.

    Example access:
        prompts = load_prompts()
        researcher_prompt = prompts["researcher"]["system_prompt"]
        writer_model = prompts["writer"]["model"]
    """
    with open(PROMPTS_FILE, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


class BaseAgent(ABC):
    """
    Abstract base class for all research agents.

    'Abstract' means this class CANNOT be instantiated directly.
    You cannot do: agent = BaseAgent(...)
    You must subclass it:  agent = ResearcherAgent(...)

    All three child agents automatically inherit:
      - self.agent_name     (e.g. "researcher")
      - self.model          (from prompts.yaml)
      - self.system_prompt  (from prompts.yaml)
      - self.ws_manager     (the WebSocket broadcaster)
      - self.call_llm()     (shared LLM call — OVERRIDDEN per agent)
      - self.send_event()   (shared WebSocket broadcast)
      - self.run()          (MUST be implemented by each child class)
    """

    def __init__(self, agent_name: str, ws_manager):
        """
        Constructor — runs once when a child class is created.

        Args:
            agent_name: One of "researcher", "writer", "judge"
            ws_manager: The shared WebSocket ConnectionManager instance
        """
        self.agent_name = agent_name
        self.ws_manager = ws_manager

        # Load this agent's config from prompts.yaml
        prompts = load_prompts()
        config = prompts[agent_name]
        self.model = config["model"]
        self.system_prompt = config["system_prompt"]

        print(f"[{agent_name.upper()}] Agent initialized. Model: {self.model}")

    async def send_event(self, action: str, message: str, extra: dict = None):
        """
        Broadcasts a state-change event to all connected browser clients.
        This is what animates the pixel sprites and updates speech bubbles.

        Args:
            action:  What the agent is doing ("searching", "writing", "grading", etc.)
            message: Text to show in the sprite's speech bubble
            extra:   Optional extra data (scores, citations, etc.)
        """
        await self.ws_manager.send_agent_event(
            agent=self.agent_name,
            action=action,
            message=message,
            extra=extra or {}
        )

    @abstractmethod
    async def run(self, **kwargs):
        """
        The main execution method. Every child class MUST implement this.
        If a child class forgets, Python raises a TypeError at startup.

        The @abstractmethod decorator enforces this contract automatically.
        """
        raise NotImplementedError


# =====================================================================
# GAP 9: Create the ResearcherAgent stub
# =====================================================================
# Below this line, create the ResearcherAgent class.
# It should INHERIT from BaseAgent using the syntax: class Foo(Bar):
#
# The class only needs two things for now:
#
#   1. An __init__ method that:
#      - Accepts: self, ws_manager
#      - Calls super().__init__("researcher", ws_manager)
#        (This triggers BaseAgent.__init__ with agent_name="researcher")
#      - Sets up the Groq client:
#           from groq import Groq
#           self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
#
#   2. A placeholder run() method:
#      - Signature: async def run(self, topic: str, session_id: int, db_conn, collection)
#      - Body: just print a message and call send_event() with action="idle"
#        so we can test inheritance is working before building the full logic
#
# SYNTAX REMINDER:
#   class MyClass(ParentClass):
#       def __init__(self, arg1):
#           super().__init__(arg1)   ← call parent first
#           self.my_attr = "value"   ← then add child-specific stuff
#
# --- FILL IN GAP 9 BELOW ---


class ResearcherAgent(BaseAgent):
    def __init__(self, ws_manager):
        # 1. Call the parent class (BaseAgent) constructor first
        super().__init__("researcher", ws_manager)
        
        # 2. Add Researcher-specific attributes
        from groq import Groq
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    async def run(self, topic: str, session_id: int, db_conn, collection):
        # 3. Placeholder logic to prove it works
        print(f"[RESEARCHER] Started research on: {topic}")
        await self.send_event(action="idle", message="Ready to search.")
