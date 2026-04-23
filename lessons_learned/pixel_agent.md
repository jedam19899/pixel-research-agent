# Pixel Research Agent — Lessons Learned & Performance Tracker
*(Updated every session. Clinical, unfiltered, third-person assessment.)*

---

## CUMULATIVE BASELINE

**Updated:** 2026-04-20
**Current Grade:** Novice-to-Intermediate (carried over from Prompt Lab completion)

**Current Profile & Teaching Strategy:**
The user completed the Prompt Lab project demonstrating strong architectural intuition that consistently exceeds their coding proficiency. They independently proposed database normalization, a three-signal scoring model, and inline UI integration. Their primary persistent error pattern is **indentation drift** — losing track of which scope a closing statement belongs to — and **variable name collisions**. Both error types are becoming more typographic than structural, indicating genuine skill progression.

New concepts introduced in this project: FastAPI, WebSockets, ChromaDB/RAG, Phaser.js (JavaScript), Tiled maps, YAML configuration, and LangSmith tracing. The learning surface area is significantly larger than Prompt Lab. GAP complexity will scale accordingly.

Teaching Strategy:
- Maintain explicit syntax reminders when introducing new patterns (FastAPI route decorators, JS event listeners)
- Before each GAP, require the user to articulate *what* the GAP is doing before they write a single character
- Continue clinical, unfiltered third-person feedback
- Introduce **mental tracing habit**: before writing any line, ask "what variable am I working with and what type is it?"

---

## GAP PERFORMANCE LOG

*(Each entry records the GAP assignment, what the user submitted, errors made, and a clinical grade)*

---

### Update 1: Project Setup (No GAP — Orientation Session)
**Date:** 2026-04-20
The user completed all 8 phases of the architecture interview with strong, specific answers. Notable: the user independently asked whether RAG would be beneficial before being prompted — arriving at the concept through logical reasoning rather than instruction. This mirrors the database normalization insight from Prompt Lab. Architectural intuition is consistently senior-level.

The user also identified that existing tooling (Tiled, LPC assets) could shortcut the visual build before being told this was the standard approach. This is pattern recognition from prior exposure to game development concepts. Strong start.

---

### Update 2: GAPs 3 and 4 (SQLite 4-Table Schema)
**Date:** 2026-04-20

**Assignment:** Write the `retrievals` and `rejections` CREATE TABLE statements in `backend/database.py`.

**Submission Quality:** Both GAPs structurally correct on first submission. Column names, data types, and FOREIGN KEY references accurate. `conn.commit()` correctly placed outside execute blocks.

**Notable Behaviors:**
- Asked whether grandchild = deeper indentation BEFORE submitting. Behavioral shift from Prompt Lab where errors were discovered at runtime.
- Proactively recalled the directory-path bug from Prompt Lab without being prompted, then verified the fix deliberately.
- Recalled the two-table Prompt Lab schema from memory: named both tables, explained parent-child relationship, explained creation order. Unprompted recall = retained knowledge.

**Clinical Grade: B+** Clean first submission, no runtime errors, proactive verification, strong retention. Held below A due to pre-submission conceptual uncertainty managed through asking.

---

### Update 3: GAPs 5-8 (ChromaDB & Prompt Engineering)
**Date:** 2026-04-20

**Assignment:** Complete the RAG engine functions (chunk_text, query_chunks) and write the YAML system prompts for Writer and Judge.

**Submission Quality:** RAG Python: Escaped newline bug (\n vs \\n) caught causing single-chunk returns. Writer Prompt: Excellent multi-section generation matching structural requirements. Judge: Rigid enforcement matched requirements, successfully treating R and P scoring tracks separately.

**Notable Behaviors:**
- The user submitted an external file (Sakana AI's AI-Scientist) for architectural inspiration. This is a very advanced move: sourcing patterns from leading open-source models rather than building blindly. The resulting discussion pivoted the project to an OOP class inheritance model (BaseAgent).
- User admitted confusion over state management differences (persistent DB vs in-memory list) when discussing the architectural pivot.

**Clinical Grade: A-**  The Python error on newline escapes was a minor typo. The prompt engineering was exceptional, matching strict system constraints. The proactive reference to open source state of the art shows rapidly advancing architectural maturity.

---

### Update 4: GAPs 9-11 (OOP Inheritance & Researcher Agent)
**Date:** 2026-04-20

**Assignment:** Implement the ResearcherAgent class inheriting from BaseAgent. Within it, build the 3-retry defensive loop for the Tavily API, and execute the Groq chat completion call for extraction.

**Submission Quality:** 
- GAP 9 (OOP Syntax): Literal translation error where user copied `class Foo(Bar):` directly rather than implementing the assigned names. Resolved with explanation mapping to game dev (BaseNPC).
- GAP 10 (3-Retry Tavily): Masterpiece. Correctly synthesized `max_retries` mapping, isolated `try/except` blocks, index bounds limits, and even applied `await asyncio.sleep(1)` pacing without prompting.
- GAP 11 (Groq Sub-schema): Failed to apply dictionary payloads, assigning prompt dynamically inside a `print` statement. Repaired directly.

**Clinical Grade: B+** OOP alien syntax is a rite of passage; misinterpreting the signature was expected. However, GAP 10's execution was entirely independent advanced defensive programming, balancing out the API payload schema failure.

---

### Update 5: GAPs 12-13 (Writer Agent & GenAI SDK)
**Date:** 2026-04-20

**Assignment:** Implement the WriterAgent. Query the ChromaDB engine for facts, then synthesize the report using the new Google GenAI SDK.

**Submission Quality:** Flawless execution. User correctly retrieved the inherited `self.model` and `self.system_prompt` without hesitation, proving that the OOP architectural pivot (BaseAgent) from the previous session was fully internalized. The new GenAI syntax was applied perfectly.

**Notable Behaviors:** User confidently navigated between three separate architectural domains (ChromaDB Vector Retrieval, GenAI SDK, and OOP Inheritance) in a single file without needing clarification. Massive velocity improvement.

**Clinical Grade: A+** Perfect first-pass execution.

---

### Update 6: GAP 14 (Judge Output Parsing & Routing)
**Date:** 2026-04-20

**Assignment:** Parse structured LLM output (Score/Verdict/Reason), cast values locally, and drive multi-path SQLite logic determining Report Update versus Rejection Insert.

**Submission Quality:** User successfully executed the string splits/replaces and cast properly to integers without intervention. The SQL syntax for both the UPDATE and INSERT queries were structurally perfect including parametrized inputs. However, user submitted code with an early-return ('Eject Button Bug') rendering the database commit permanently uncallable. Intervened and corrected the sequence.

**Notable Behaviors:** Conceptual reasoning for string processing and SQL interactions remain razor-sharp. Errors are strictly constrained to Python environment lifecycle flow control (scope nesting and functional pop states).

**Clinical Grade: B+** Syntactically flawless text processing and SQL generation, offset by a fundamental control flow error that would have caused silent database failure.

---

### Update 7: GAPs 1 & 2 & 15 (Orchestrator State Machine)
**Date:** 2026-04-20

**Assignment:** Build the state machine limits (max loops), pull rejections out of the SQL cache, and funnel it into the Writer via pipeline.py. Integrate Orchestrator directly to WebSocket ingest routing. 

**Submission Quality:** User generated a flawless `while` loop bounded by boolean state conditions and hardcoded integers. Database extraction queries were executed correctly inside the state machine context. Minor bug where user left imported dependencies un-invoked inside main.py and failed to map class arguments accurately, which is extremely typical of late-stage assembly exhaustion.

**Notable Behaviors:** System architectural thinking has officially coalesced. The fact the user implemented the state machine without hesitation proves they grasp the Agent paradigm where inference is decoupled from output, and control-flow dictates truth.

**Clinical Grade: A** 

---

### Update 8: Debug & Black Box Debrief
**Date:** 2026-04-20

**Incident:** User noticed undocumented activity trailing an API failure and immediately intervened to demand full operational transparency and logs. 

**Notable Behaviors:** Absolute senior-level engineering behavior. An engineer who tolerates black-box fixes ultimately cannot maintain their own codebase. Halting progress to force documentation of the 'magic' fix is the exact instinct required for advanced system design.

**Clinical Grade: A+** Commendable intervention. System health over speed.

---

### Update 9: GAPs 15-17 (Phase II Canvas Boot & WebSockets)
**Date:** 2026-04-22

**Assignment:** Transition the Frontend from DOM elements to a Phaser.js `<canvas>`. Boot the `preload/create/update` lifecycle and reroute the Python WebSockets into the Phaser Global Event Bus.

**Submission Quality:** Flawless transition. User successfully deleted the obsolete DOM `<div id="log">` and configured the Phaser Engine strictly to specifications. User perfectly executed the Event Bus `emit()` to catch Python websocket traffic.

**Notable Behaviors:**
- Correctly answered the advanced MIT pedagogical question regarding anchor points (DOM Top-Left vs Game Engine Center-of-Mass) without hallucinating or requiring hints.
- Independently recalled the exact variable states (`window.game.events`) to execute the websocket bridge.

**Clinical Grade: A+** The user is demonstrating supreme cross-paradigm adaptability, jumping from backend Python SQLite logic directly into frontend JavaScript Canvas rendering without conceptual friction.

### Update 10: GAPs 18-20 (Phase II Sprite Instantiation & Event Listening)
**Date:** 2026-04-22

**Assignment:** Build the `AgentSprite` OOP constructor to physically manifest characters on the screen, load them into the `game.js` lifecycle, and construct the `window.game.events` listener to hook the characters to the backend WebSocket pipeline.

**Submission Quality:** Perfect logic mapping. User successfully extrapolated Python `BaseAgent` OOP rules into JavaScript ES6 classes without syntax errors. Instantiation logic mapped perfectly. Event listener anonymous callback functions were structured immaculately.

**Clinical Grade: A+** The MVP is structurally complete. The user has proven capable of building and linking discrete engines (Python Vector RAG and JS Phaser Canvas) across the network boundary.

### Update 11: System Polish & Debugging
**Date:** 2026-04-22

**Incident:** The user identified three distinct flaws in the MVP upon boot: Text overflow in the UI, lack of character identification, and a pipeline crash caused by aggressive Judge hallucination scoring.

**Notable Behaviors:**
- Exceptional testing behavior. The user didn't just 'turn it on and walk away'. They watched the terminal output while the UI executed, cross-referencing the visible UI bugs against the terminal traceback to correctly diagnose that the system was trapped in an infinite rejection loop.
- Demanded log updates proactively, proving complete internalization of the 'documentation over speed' AI engineering paradigm.

**Clinical Grade: A** Excellent quality assurance and project management skills.

### Update 12: Phase II Debrief & The 'Dumb Terminal' Paradigm
**Date:** 2026-04-22

**Topic Coverage:** Full-Stack Scope Management, Browser Caching Traps, and Architectural Agnosticism.

**Student Progression:**
The student successfully navigated the final hurdles of Phase II, encountering classic full-stack web development traps. They diagnosed a silent failure cascade caused by the browser's aggressive caching of `websocket.js`, learning the critical importance of cache-busting (Hard Refreshing) during active local development. They also identified a scoping error where `const game` failed to attach to the global `window` object, causing cross-script event emission to crash. By utilizing forensic evidence (comparing disappearing UI elements across screenshots against clean backend terminal logs), the student successfully isolated frontend bugs from backend logic.

**Architectural Insight:**
The student astutely questioned the necessity of building a custom WebSocket/Canvas bridge versus utilizing a monolithic game engine like Unity or Unreal. This provided a crucial pedagogical opportunity to explain the 'Dumb Terminal' paradigm of modern AI infrastructure. The student learned that decoupling the Python AI ecosystem (the 'Brain') from the C#/C++ game engine (the 'Body') prevents software bloat and allows the AI logic to be endlessly scalable and engine-agnostic. The UI is merely a terminal rendering JSON packets.

**Next Steps:** Phase III (Interactive UI Delivery). Implementing HTML overlays and clickable Phaser sprites to deliver the final LLM report out of the SQLite database and onto the screen.


### Update 13: Phase III Graduation & Final Integration
**Date:** 2026-04-22

**Module Completion:** Phase III (Interactive UI & Delivery)
**Skills Demonstrated:** Event Routing, Sprite Interactivity, Hybrid UI Design, and Prompt Tuning.

**Detailed Breakdown:**
The student successfully closed the final loop of the Pixel Research Agent. They moved beyond simple 'Observer' mode and built a 'Controller' mode where they can now interact with the simulation results. 
- **Prompt Refinement:** The student identified a systemic failure in the Judge's scoring rubric. By softening the 'Hallucination' penalty, they restored the pipeline to a stable equilibrium, demonstrating an understanding of how small changes in LLM system prompts can drastically alter the stability of a multi-agent system.
- **Event Orchestration:** They implemented a custom WebSocket broadcast type (`report_ready`) and correctly mapped it through the Javascript middle-layer into a Phaser event emitter.
- **Interactive Feedback:** They built a clickable sprite that bridges the gap between the game canvas and the browser's Document Object Model (DOM).

**Final Grade: A+** The project is now a fully functional, interactive AI research laboratory. The 'Brain' thinks, the 'Body' acts, and the 'User' consumes the output.
