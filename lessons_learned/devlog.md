# Pixel Research Agent — Devlog
*(Engineering decisions, bugs, architecture history — updated every session)*

---

## CURRENT ARCHITECTURE STATE

**Status:** 🔜 Project scaffolded. File #1 in progress.

| File | Purpose | Status |
|---|---|---|
| `main.py` | FastAPI server + WebSocket hub | 🔜 In Progress |
| `prompts/prompts.yaml` | Externalized agent system prompts | ✅ Live |
| `agents/base_agent.py` | Shared BaseAgent OOP class template | 🔜 In Progress |
| `agents/researcher.py` | Groq/LLaMA + Tavily search | ⬜ Pending |
| `agents/writer.py` | Gemini Writer + ChromaDB retrieval | ⬜ Pending |
| `agents/judge.py` | Gemini 3.1 Pro scientific rubric | ⬜ Pending |
| `backend/database.py` | SQLite schema (sessions, retrievals, reports, rejections) | ✅ Live |
| `backend/rag_engine.py` | ChromaDB vector store engine | ✅ Live |
| `backend/websocket_manager.py` | Real-time agent state broadcaster | ⬜ Pending |
| `backend/langsmith_tracer.py` | LangSmith observability wrapper | ⬜ Pending |
| `orchestrator/pipeline.py` | Multi-agent state machine | ⬜ Pending |
| `static/index.html` | Main Pokémon-style game page | ⬜ Pending |
| `static/js/game.js` | Phaser.js tilemap engine | ⬜ Pending |
| `static/js/agents.js` | Sprite + speech bubble logic | ⬜ Pending |
| `static/js/websocket.js` | Frontend WebSocket client | ⬜ Pending |
| `benchmark/benchmark.py` | 10-query offline pipeline validator | ⬜ Pending |

**Key APIs in Use:**
- Groq → `llama-3.1-8b-instant` (Researcher)
- Google GenAI → `gemini-2.0-flash` (Writer) + `gemini-3.1-pro` (Judge)
- Tavily → Web search for research agent
- LangSmith → Cloud tracing of all agent calls

---

### Entry 1 — Project Initialization
**Date:** 2026-04-20
**Objective:** Complete the 8-phase AI architecture interview, receive Plan Approval, and scaffold the project directory.

**Decisions Made:**
- **Dual Logging Strategy:** SQLite for business logic (reports, RAG chunks, rejections), LangSmith for agent cognitive traces and latency
- **RAG Approach B:** Web-to-ChromaDB pipeline. Researcher scrapes → chunks semantically → stores embeddings. Writer queries ChromaDB for specific facts. This teaches the full RAG loop from scratch.
- **Three-Retry Agent Policy:** Any failed Tavily tool call retries exactly 3 times, then sends a graceful error event via WebSocket to the frontend instead of crashing.
- **Judge Rubric (Scientific Method):** Strict deduction-based scoring. -25 for missing citations, -30 for hallucinations, -20 for topic drift, -10 for poor structure. Rewrite triggered below 85. Max 3 rewrite cycles.
- **Visual Target:** 2000s Pokémon Gen 3 (GBA era) top-down pixel art. Tiled Map Editor + LPC assets + Universal LPC Sprite Generator. No drawing required.
- **Frontend Stack:** Vanilla HTML + Phaser.js (NOT React). Recommended for learning fundamentals before introducing a framework.
- **Single Port Architecture:** FastAPI serves both the Python WebSocket API and the `static/` frontend folder. `python main.py` is the only command needed.

**Tools Confirmed:**
- Tiled Map Editor → [mapeditor.org](https://mapeditor.org)
- LPC Free Assets → [opengameart.org](https://opengameart.org)
- Universal LPC Sprite Generator → [sanderfrenken.github.io](https://sanderfrenken.github.io/Universal-LPC-Spritesheet-Character-Generator/)

---

---

### Entry 3 � RAG Engine & System Prompts
**Date:** 2026-04-20
**GAPs Completed:** 5-8 (ChromaDB, Writer Prompt, Judge Prompt)

**What Was Built:**
1. `backend/rag_engine.py`: Defines the ChromaDB persistent client, chunking heuristic (paragraphs), and vector similarity search. Vector collections map automatically to cosine similarity. Empty dictionaries mapping to metadatas are no longer accepted in chromadb.
2. `prompts/prompts.yaml`: Isolated prompt storage. The scientific framework mandates the Writer produces (Intro, Findings, Analysis, Conclusion) with mandatory citations. The Judge calculates strict independent deductions (-25 uncited, -30 hallucinated, -20 drift, -10 poorly structured), triggering write cycles if <85.

**Key Architectural Decisions:**
- Excluded state arrays inside Agents in favor of fetching state directly from SQLite + ChromaDB at `run()` time. Eliminates memory footprint bounds and context overflow issues seen in large systems.
- Scoped multi-agent state into Object-Oriented class structure using an inheritance module (`BaseAgent`), ensuring API failure robustness applies automatically to all agent modules.

---

### Entry 7 � Emergency Google-to-Groq Migration
**Date:** 2026-04-20

**What Was Built:**
1. A complete un-doing of the `google.genai` SDK integration for Writer and Judge due to terminal 429 API rate-limit (`limit: 0`) originating from the user's Google Cloud project constraints. 
2. Standardized the entire agent stack onto `Groq` and `llama-3.3-70b-versatile`. 
3. Re-aligned `prompts.yaml` targeting variables and Python object extraction code (`response.choices[0].message.content`).

**Key Architecture Notes:**
- Multi-cloud reliance introduces sequential fragility. Consolidating all inference cycles under a high-throughput provider (Groq) ensures state-machine loops can execute without halting on asynchronous token limits across competing API hubs.

---

### Entry 8 � Phase 1 Final Validation: The Citation Pipeline Fix
**Date:** 2026-04-20

**What Was Built:**
1. Upgraded \Tavily\ client search arguments to extract \include_raw_content=True\ to pull full semantic website bodies rather than keyword-starved snippets.
2. Truncated extracted content to exactly 2,500 characters sequentially to fit perfectly within Groq's 6k TPM Llama limits.
3. Pushed explicit {url} variable prompt injection into the Researcher payload so LLMs don't hallucinate missing domains.
4. Altered standard scientific Judge rubric to accept Domain names as valid author proxy fields.

**Key Architecture Notes:**
RAG is only as good as the raw string fed into the LLM context limits. Missing context causes LLMs to fabricate bridging data. Injecting explicit parameters directly into the prompt ensures maximum provenance integrity without exceeding hard API bottlenecks.


### Entry 9 — URL Set-Logic Deduplication
**Date:** 2026-04-20

**What Was Built:**
1. Inserted Python `set()` tracking structure ahead of the Tavily `results_list` extraction loop to block URL scraping redundancy.
**Key Architecture Notes:**
Exploiting `O(1)` hash table lookups is a foundational architectural best practice. A list check `if x in list` operates at `O(N)` scaling continuously. Set deduplication sanitizes the vector space and drops API load simultaneously.


### Entry 10 — Phase II: The Game Engine Bridge
**Date:** 2026-04-22

**What Was Built:**
1. Transitioned UI out of pure DOM-manipulation into a HTML5 `<canvas>` managed by Phaser.js.
2. Booted the `Preload` and `Create` physics cycle and dropped the first 2D static environment layer onto the screen.
3. Rerouted the WebSocket payload from a standard Javascript text parser directly into Phaser's Global Event Bus `window.game.events.emit()` to act as a flag-trigger for sprite animations.


### Entry 11 — Phase II Finale: Sprite Management & Event Consumption
**Date:** 2026-04-22

**What Was Built:**
1. Constructed the `AgentSprite` OOP class to handle coordinate rendering, speech bubble graphics, and TTL (Time-To-Live) visibility timers.
2. Instantiated three distinct agents (Researcher, Writer, Judge) into the global `window.agents` registry at exact pixel coordinates relative to the background map.
3. Closed the network loop by writing the global event listener in `game.js` that catches Python JSON payloads, isolates the targeted character string, and invokes the `.speak()` class method.

**Architecture Notes:**
The system is now a fully decoupled pipeline. Python handles strict vector database inference and state-machine orchestration, while Javascript acts strictly as a dumb terminal, polling the socket and changing pixel colors based on external flags.


### Entry 12 — MVP Polish & Prompt Engineering
**Date:** 2026-04-22

**What Was Built:**
1. Implemented dynamic bounding-box scaling in `agents.js` using `this.bubbleText.getBounds()` to ensure the speech bubble background always perfectly wraps multi-paragraph LLM output.
2. Added localized `this.nameLabel` text components to the `AgentSprite` class constructor to properly identify agents on the Canvas.
3. Tuned the Judge Agent's 'Hallucination' deduction in `prompts.yaml` from a rigid penalty to a more context-aware 'benefit of the doubt' heuristic, preventing artificial infinite rejection loops during the MVP phase.


### Entry 13 — The Browser Cache Trap & Transition to Phase III
**Date:** 2026-04-22

**Phase II Retrospective & Debugging Analysis:**
The completion of Phase II (bridging the Backend to the Frontend) was met with several systemic hurdles that perfectly encapsulate the realities of full-stack web development. The primary blocker was a silent failure cascade triggered by aggressive browser caching. When modifications were made to `websocket.js` to patch an execution-halting `ReferenceError`, the browser served a `304 Not Modified` cached version of the script, effectively running legacy code against a modernized backend. This required a hard refresh (`Ctrl + Shift + R`) to purge the cache matrix and synchronize the environments.

A secondary scoping bug occurred in the Phaser initialization. By utilizing `const game = new Phaser.Game()` instead of explicitly attaching it to the global window object (`window.game = ...`), the Javascript engine threw an undefined property error the moment the WebSocket attempted to emit an event on the game bus. These UI-layer bugs obscured a perfectly functioning Python backend, reinforcing the necessity of strict boundary testing in distributed applications.

**Transition to Phase III: Interactive Delivery:**
With the connection stable, Phase III focuses on User Experience (UX). Currently, the LLM research loop successfully saves the final approved document into the SQLite database, but the human user has no mechanism to retrieve or read it from the canvas interface. The upcoming sprint will focus on adding a 'Document Tray' interactable sprite, parsing click events in Phaser, and triggering an HTML/CSS modal overlay to deliver the final scientific report to the screen.


### Entry 14 — Phase III Completion: Interactive Delivery & Output Trays
**Date:** 2026-04-22

**What Was Built:**
1. **Interactive Event Pipeline:** Bridged the final gap between the Python Orchestrator and the Phaser Engine. When the Judge approves a report, the Orchestrator now broadcasts a `report_ready` event containing the full string payload of the research paper.
2. **Dynamic UI Materialization:** Implemented a new Phaser event listener in `game.js` that physically spawns a 'Paper' sprite (a white rectangle with 'DOC' label) on the Judge's desk using a 'Back.easeOut' bounce animation.
3. **HTML/Game Hybrid Modal:** Built a retro-styled HTML modal in `index.html` that stays hidden until the user clicks the physical paper in the game canvas. This hybrid approach allows us to use standard HTML text rendering (perfect for long reports) while maintaining the immersion of a 2D game world.

**Engineering Realizations:**
Using Phaser's `.setInteractive()` allows us to treat game objects like standard DOM buttons, but within the coordinate system of the game. The use of a container for the 'Paper' icon allows for complex multi-part sprites (sheet + label) to be moved and scaled as a single unit.
