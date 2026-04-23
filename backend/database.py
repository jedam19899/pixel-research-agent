"""
FILE 3: backend/database.py — The SQLite Schema
================================================
This file is responsible for:
  1. Connecting to the local SQLite database
  2. Creating all 4 tables if they don't already exist

TABLE HIERARCHY (Normalization):
  sessions       <- The parent. One row per research topic submitted.
    |
    |-- retrievals   <- Child of sessions. Every web chunk the Researcher saved.
    |
    |-- reports      <- Child of sessions. Every report draft the Writer produced.
          |
          |-- rejections  <- Grandchild. Every Judge rejection with its reason.

WHY THIS ORDER MATTERS:
  Tables with FOREIGN KEY references must be created AFTER the table they
  reference. If you try to create 'retrievals' before 'sessions', SQLite
  will throw an error because it can't reference a table that doesn't exist yet.

YOUR GAP ASSIGNMENTS:
  - GAP 3: Write the CREATE TABLE for 'retrievals'
  - GAP 4: Write the CREATE TABLE for 'rejections'
"""

import sqlite3
import os

DB_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'research_agent.db'))


def initialize_database() -> sqlite3.Connection:
    """Opens (or creates) the SQLite database and returns the connection."""
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")  # Enforce foreign key constraints
    print(f"[DB] Database connected: {DB_FILE}")
    return conn


def create_tables(conn: sqlite3.Connection):
    """
    Creates all 4 tables in the correct dependency order.
    Uses CREATE TABLE IF NOT EXISTS so it is safe to call on every startup.
    """
    cursor = conn.cursor()

    # ------------------------------------------------------------------
    # TABLE 1: sessions (THE PARENT)
    # ------------------------------------------------------------------
    # One row is created every time the user submits a research topic.
    # All other tables reference this via session_id.
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            topic       TEXT NOT NULL,
            status      TEXT DEFAULT 'in_progress',
            final_score INTEGER,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ------------------------------------------------------------------
    # TABLE 2: retrievals (CHILD OF sessions)
    # ------------------------------------------------------------------
    # GAP 3: Write the CREATE TABLE statement for 'retrievals'.
    #
    # A retrieval is one chunk of text saved from a web page.
    # It needs to store:
    #   - id          (auto-incrementing primary key, just like every table)
    #   - session_id  (FOREIGN KEY referencing sessions.id — which session found this chunk?)
    #   - source_url  (TEXT — which website did this chunk come from?)
    #   - chunk_text  (TEXT — the actual paragraph of content we saved)
    #   - chroma_id   (TEXT — the ID ChromaDB assigned to this chunk's embedding)
    #   - created_at  (DATETIME DEFAULT CURRENT_TIMESTAMP)
    #
    # FOREIGN KEY syntax reminder (copy the pattern from TABLE 3 below):
    #   FOREIGN KEY (session_id) REFERENCES sessions(id)
    #
    # --- FILL IN GAP 3 BELOW ---

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS retrievals (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id  INTEGER NOT NULL,
        source_url  TEXT,
        chunk_text  TEXT,
        chroma_id   TEXT,
        created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions(id)
    )
    """)

    

    # ---------------------------

    # ------------------------------------------------------------------
    # TABLE 3: reports (CHILD OF sessions)
    # ------------------------------------------------------------------
    # One row per report DRAFT. The Writer may produce multiple drafts
    # if the Judge rejects the first attempt. Version tracks which try it is.
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id    INTEGER NOT NULL,
            version       INTEGER DEFAULT 1,
            content       TEXT,
            judge_score   INTEGER,
            status        TEXT DEFAULT 'pending',
            created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    """)

    # ------------------------------------------------------------------
    # TABLE 4: rejections (GRANDCHILD OF reports)
    # ------------------------------------------------------------------
    # GAP 4: Write the CREATE TABLE statement for 'rejections'.
    #
    # A rejection is logged every time the Judge scores a report below 85.
    # It needs to store:
    #   - id           (auto-incrementing primary key)
    #   - report_id    (FOREIGN KEY referencing reports.id — which draft was rejected?)
    #   - reason       (TEXT — what specific rule did the Judge say was violated?)
    #   - score        (INTEGER — the actual score the Judge gave, e.g. 62)
    #   - created_at   (DATETIME DEFAULT CURRENT_TIMESTAMP)
    #
    # IMPORTANT: The FOREIGN KEY here references reports(id), NOT sessions(id)
    # because rejections are children of reports, not sessions.
    #
    # --- FILL IN GAP 4 BELOW ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rejections (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            report_id     INTEGER NOT NULL,
            reason        TEXT,
            score         INTEGER,
            created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (report_id) REFERENCES reports(id)
        )
    """)
    

    

    # ---------------------------

    conn.commit()
    print("[DB] All tables created successfully.")


# =====================================================================
# QUICK TEST (run this file directly to verify schema creation)
# =====================================================================
if __name__ == "__main__":
    conn = initialize_database()
    create_tables(conn)
    conn.close()
    print("[DB] Schema test complete. Check research_agent.db was created.")
