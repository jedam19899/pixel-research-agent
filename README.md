# 🎮 Pixel Research Agent

A multi-agent AI research system with a **live 2D Pokémon-style pixel art interface**. Watch three AI agents — a Researcher, a Writer, and a Judge — physically move through a top-down overworld and display speech bubbles as they collaborate on a research report in real-time.

## What It Does

Type any research topic and watch:
1. **⚡ The Researcher** (Groq/LLaMA) — Searches the web via Tavily, scrapes content, and stores it in a local ChromaDB Vector Database
2. **✍️ The Writer** (Gemini) — Queries the ChromaDB to pull relevant facts, then compiles a structured scientific report with citations
3. **⚖️ The Judge** (Gemini 3.1 Pro) — Evaluates the report against a strict scientific rubric. If the score is below 85, it rejects the report and the Writer tries again

All internal agent thoughts are streamed live to the pixel world via **WebSockets**, animating the sprites in real-time.

## Architecture

```
pixel-research-agent/
├── main.py                        ← FastAPI server, WebSocket hub, app entry point
├── prompts/
│   └── prompts.yaml               ← All agent system prompts (externalized)
├── agents/
│   ├── researcher.py              ← Groq/LLaMA + Tavily + 3-retry error handling
│   ├── writer.py                  ← Gemini Writer pulling from ChromaDB
│   └── judge.py                   ← Gemini 3.1 Pro with scientific rubric
├── backend/
│   ├── database.py                ← SQLite (reports, retrievals, rejections tables)
│   ├── rag_engine.py              ← ChromaDB (web → chunk → embed → retrieve)
│   ├── websocket_manager.py       ← Real-time state broadcaster to frontend
│   └── langsmith_tracer.py        ← LangSmith cloud observability
├── orchestrator/
│   └── pipeline.py                ← State machine chaining all three agents
├── static/
│   ├── index.html                 ← Main game page
│   ├── js/
│   │   ├── game.js                ← Phaser.js engine (Pokémon-style tilemap)
│   │   ├── agents.js              ← Sprite movement and speech bubble logic
│   │   └── websocket.js           ← WebSocket client
│   └── assets/                    ← Pixel art sprites and tilesets
└── benchmark/
    └── benchmark.py               ← 10-query offline pipeline validator
```

## Setup

### 1. Clone and install
```bash
git clone https://github.com/YOUR_USERNAME/pixel-research-agent.git
cd pixel-research-agent
pip install -r requirements.txt
```

### 2. Configure API Keys
```bash
cp .env.example .env
```
Fill in your keys:
```
GROQ_API_KEY=...
GEMINI_API_KEY=...
TAVILY_API_KEY=...
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=pixel-research-agent
```

### 3. Launch
```bash
python main.py
```
Open `http://localhost:8000` in your browser.

## Key Technologies

| Layer | Technology |
|---|---|
| AI Agents | Groq, Gemini via Google GenAI SDK |
| Web Search | Tavily API |
| Vector Memory | ChromaDB |
| Backend Server | FastAPI + WebSockets |
| Observability | LangSmith |
| Frontend Engine | Phaser.js 3 |
| Map Design | Tiled Map Editor + LPC Assets |
| Local Storage | SQLite (reports, citations, rejections) |

## The Three-Signal Judge Rubric

The Judge scores every report on strict scientific constraints:

| Violation | Deduction |
|---|---|
| Missing source citations | -25 points |
| Detected hallucination (claim not in retrieved chunks) | -30 points |
| Topic drift (report strays from the research question) | -20 points |
| Poor structure (no intro/body/conclusion) | -10 points |
| Score < 85 triggers automatic rewrite (max 3 cycles) | |
