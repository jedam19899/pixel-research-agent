"""
FILE 9: orchestrator/pipeline.py — The Multi-Agent State Machine
================================================================
This file acts as the "Manager" for our factory conveyer belt.
It initializes all the agents, creates a database session, and
loops the Writer and Judge until the report is approved.

GAPs IN THIS FILE:
- GAP 15: The Orchestrator While Loop
"""

import asyncio
from backend.database import initialize_database
from backend.rag_engine import get_chroma_collection
from agents.researcher import ResearcherAgent
from agents.writer import WriterAgent
from agents.judge import JudgeAgent


async def run_research_pipeline(topic: str, ws_manager):
    """
    The main state machine. Frontend calls this when the user hits 'Start'.
    """
    print(f"\n{'='*50}\n[ORCHESTRATOR] Starting topic: {topic}\n{'='*50}")

    # 1. Initialize databases
    db_conn = initialize_database()
    cursor = db_conn.cursor()
    chroma_collection = get_chroma_collection(collection_name="research_chunks")

    # 2. Create the Session record in SQLite
    cursor.execute("INSERT INTO sessions (topic) VALUES (?)", (topic,))
    session_id = cursor.lastrowid
    db_conn.commit()

    # 3. Instantiate the Agents
    researcher = ResearcherAgent(ws_manager)
    writer = WriterAgent(ws_manager)
    judge = JudgeAgent(ws_manager)

    # =====================================================================
    # PHASE 1: RESEARCH
    # =====================================================================
    research_success = await researcher.run(topic, session_id, db_conn, chroma_collection)
    if not research_success:
        print("[ORCHESTRATOR] Research failed. Pipeline aborting.")
        cursor.execute("UPDATE sessions SET status = 'failed' WHERE id = ?", (session_id,))
        db_conn.commit()
        return

    # =====================================================================
    # GAP 15: The Writer-Judge Loop (PHASE 2 & 3)
    # =====================================================================
    # The Researcher is done. Now the Writer drafts and the Judge grades.
    # If the Judge rejects, the Writer drafts AGAIN.
    # We want to limit this loop to a maximum of 3 attempts so it doesn't get 
    # stuck in an infinite loop if the AI goes rogue.
    #
    # VARIABLES YOU NEED:
    # Set `max_attempts = 3`
    # Set `current_attempt = 1`
    # Set `is_approved = False`
    # Set `rejection_reason = None`
    #
    # STEPS TO WRITE:
    # 1. Write a while loop: while current_attempt <= max_attempts and not is_approved:
    # 2. Inside the loop, print what attempt we are on.
    # 3. Call the Writer exactly like this:
    #       await writer.run(topic, session_id, db_conn, chroma_collection, rejection_reason)
    # 4. Fetch the report text and ID we just saved from the database:
    #       cursor.execute("SELECT id, content FROM reports WHERE session_id = ? ORDER BY version DESC LIMIT 1", (session_id,))
    #       report_row = cursor.fetchone()
    #       report_id = report_row[0]
    #       report_text = report_row[1]
    # 5. Call the Judge exactly like this:
    #       is_approved = await judge.run(topic, report_text, report_id, db_conn)
    #
    # 6. If NOT is_approved:
    #       Fetch the reason from the database so we can pass it back to the Writer on the next loop!
    #       cursor.execute("SELECT reason FROM rejections WHERE report_id = ?", (report_id,))
    #       rejection_reason = cursor.fetchone()[0]
    #       Then increment: current_attempt += 1
    #       Then sleep 2 seconds: await asyncio.sleep(2)
    # 
    # 7. If is_approved, the loop will automatically finish!
    #
    # --- FILL IN GAP 15 BELOW ---
    
    max_attempts = 3
    current_attempt = 1
    is_approved = False
    rejection_reason = None

    while current_attempt <= max_attempts and not is_approved:
        print(f"[ORCHESTRATOR] Attempt {current_attempt} of {max_attempts}")
        await writer.run(topic, session_id, db_conn, chroma_collection, rejection_reason)

        # Fetch the report text and ID we just saved from the database:
        cursor.execute("SELECT id, content FROM reports WHERE session_id = ? ORDER BY version DESC LIMIT 1", (session_id,))
        report_row = cursor.fetchone()
        report_id = report_row[0]
        report_text = report_row[1]

        # Call the Judge exactly like this:
        is_approved = await judge.run(topic, report_text, report_id, db_conn)

        # If NOT is_approved:
        if not is_approved:
            # Fetch the reason from the database so we can pass it back to the Writer on the next loop!
            cursor.execute("SELECT reason FROM rejections WHERE report_id = ?", (report_id,))
            rejection_reason = cursor.fetchone()[0]
            # Then increment: current_attempt += 1
            current_attempt += 1
            # Then sleep 2 seconds: await asyncio.sleep(2)
            await asyncio.sleep(2)


    # (GAP 15 goes above)
    # =====================================================================

    # Final cleanup
    if is_approved:
        print(f"[ORCHESTRATOR] Pipeline complete. SUCCESS on attempt {current_attempt}")
        cursor.execute("UPDATE sessions SET status = 'completed' WHERE id = ?", (session_id,))
        
        # =====================================================================
        # GAP 22: Broadcast the Final Report
        # =====================================================================
        # The Judge has approved the paper! But right now, the text is just sitting
        # in our SQLite database. We need to send it across the WebSocket to the 
        # Javascript frontend so the user can read it.
        #
        # YOUR ASSIGNMENT:
        # Use `await ws_manager.broadcast()` to send a JSON dictionary.
        # The dictionary should have two keys:
        #   - "type": "report_ready"
        #   - "content": report_text
        await ws_manager.broadcast({"type": "report_ready", "content": report_text})
        # --- Stop filling in GAP 22 ---
        # =====================================================================
        
    else:
        print(f"[ORCHESTRATOR] Pipeline complete. FAILED to achieve approval after {max_attempts} attempts.")
        cursor.execute("UPDATE sessions SET status = 'failed_quality' WHERE id = ?", (session_id,))
    
    db_conn.commit()
    db_conn.close()
