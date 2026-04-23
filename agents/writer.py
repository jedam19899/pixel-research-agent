"""
FILE 7: agents/writer.py — The Scientific Report Generator
===========================================================
This agent queries ChromaDB for the chunks the Researcher saved,
and uses Gemini 2.0 Flash to compile them into a formatted report.

GAPs IN THIS FILE:
- GAP 12: Query ChromaDB using our rag_engine
- GAP 13: Execute the Gemini SDK call
"""

import os
import asyncio
from google import genai
from agents.base_agent import BaseAgent
from backend.rag_engine import query_chunks

class WriterAgent(BaseAgent):
    def __init__(self, ws_manager):
        super().__init__("writer", ws_manager)
        from groq import Groq
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    async def run(self, topic: str, session_id: int, db_conn, chroma_collection, rejection_reason: str = None) -> bool:
        """
        Main execution flow:
        1. Read facts from ChromaDB
        2. Build prompt
        3. Call Gemini
        4. Save Report to SQLite
        """
        await self.send_event("writing", "Consulting notes to draft report...")

        # =====================================================================
        # GAP 12: Query ChromaDB
        # =====================================================================
        # Our BaseAgent doesn't know about ChromaDB, but we passed the 
        # 'chroma_collection' into this run() method.
        #
        # Call the `query_chunks` function we imported at the top of the file.
        # It takes:
        #   1. the collection (chroma_collection)
        #   2. the question (topic)
        #   3. n_results (let's set it to 6)
        #
        # Save the result to a variable called `relevant_chunks`.
        #
        # --- FILL IN GAP 12 BELOW ---
        
        relevant_chunks = query_chunks(chroma_collection, topic, n_results=6)

        
        # (GAP 12 goes above)
        # =====================================================================

        if not relevant_chunks:
            await self.send_event("error", "No chunks found in database.")
            return False

        # Build the final prompt by combining the chunks into one big string
        evidence_text = "\n\n".join(relevant_chunks)
        
        final_prompt = f"Topic: {topic}\n\nEvidence:\n{evidence_text}"

        # If the Judge rejected our last draft, we tell Gemini WHY so it fixes it.
        # This is how we avoid having an in-memory "history list". 
        if rejection_reason:
            print(f"[WRITER] Applying fix for rejection: {rejection_reason}")
            final_prompt += f"\n\nCRITICAL FIX REQUIRED. Previous draft rejected: {rejection_reason}"

        await self.send_event("writing", "Drafting scientific report...")

        # =====================================================================
        # GAP 13: The Gemini 2.0 API Call
        # =====================================================================
        # Now we ask Gemini to write the report!
        #
        # The new Google GenAI SDK syntax looks like this:
        #   response = self.client.models.generate_content(
        #       model=self.model,
        #       contents=final_prompt,
        #       config=genai.types.GenerateContentConfig(
        #           system_instruction=self.system_prompt
        #       )
        #   )
        #
        # Note: we use self.model and self.system_prompt (inherited from BaseAgent!)
        # 
        # Type the API call above, and then extract the final text with:
        #   draft_text = response.text
        #
        # --- FILL IN GAP 13 BELOW ---
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": final_prompt}
            ],
            temperature=0.2
        )
        draft_text = response.choices[0].message.content

        # (GAP 13 goes above)
        # =====================================================================

        # Save the draft to the database
        await self.send_event("storing", "Saving report to database")
        
        cursor = db_conn.cursor()
        # Find which version we are on (count existing reports for this session)
        cursor.execute("SELECT COUNT(*) FROM reports WHERE session_id = ?", (session_id,))
        version = cursor.fetchone()[0] + 1
        
        cursor.execute("""
            INSERT INTO reports (session_id, version, content, status)
            VALUES (?, ?, ?, 'pending')
        """, (session_id, version, draft_text))
        
        db_conn.commit()
        
        print(f"[WRITER] Draft v{version} saved. Ready for Judge.")
        await self.send_event("idle", f"Draft v{version} complete.")
        return True
