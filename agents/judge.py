"""
FILE 8: agents/judge.py — The Scientific Peer Reviewer
======================================================
This agent evaluates the Writer's draft against our strict rubric.
If it fails (score < 85), the Judge logs a rejection to trigger a rewrite.

GAPs IN THIS FILE:
- GAP 14: Parse the Judge's output and save the Verdict/Rejection
"""

import os
import asyncio
from google import genai
from agents.base_agent import BaseAgent

class JudgeAgent(BaseAgent):
    def __init__(self, ws_manager):
        super().__init__("judge", ws_manager)
        from groq import Groq
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    async def run(self, topic: str, report_text: str, report_id: int, db_conn) -> bool:
        """
        Main execution flow:
        1. Send report to Gemini 3.1 Pro Judge
        2. Parse SCORE, VERDICT, and REASON
        3. Log to SQLite (either update report status OR insert into rejections table)
        """
        await self.send_event("grading", "Judge is reviewing the draft...")

        # Build prompt: We give the Judge the Topic and the full Draft
        judge_prompt = f"Original Research Topic: {topic}\n\nWriter's Draft Report:\n{report_text}"

        # Call the Gemini 3.1 Pro model
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": judge_prompt}
            ],
            temperature=0.1
        )
        
        judge_output = response.choices[0].message.content.strip()
        print(f"[JUDGE] Raw Output:\n{judge_output}")

        # =====================================================================
        # GAP 14: Parse the Judge Output and Update the Database
        # =====================================================================
        #
        # The Judge was instructed in prompts.yaml to output EXACTLY this:
        #   SCORE: 74
        #   VERDICT: REJECTED
        #   REASON: Missing citations (-25)
        #
        # STEPS to write:
        # 1. Parse the strings out. We can safely assume the Judge followed orders.
        #    Example:
        #       lines = judge_output.split('\\n')
        #       score_line = lines[0].replace("SCORE:", "").strip()
        #       verdict_line = lines[1].replace("VERDICT:", "").strip()
        #       reason_line = lines[2].replace("REASON:", "").strip()
        #
        # 2. Convert the score to an integer: score = int(score_line)
        # 3. Create a cursor: cursor = db_conn.cursor()
        #
        # 4. Write an IF statement:
        #    if verdict_line == "APPROVED":
        #        - Execute an UPDATE query on the 'reports' table.
        #        - SET status = 'approved' and judge_score = ? WHERE id = ?
        #        - (Pass in score and report_id)
        #        - Call: await self.send_event("idle", f"Report APPROVED! Score: {score}")
        #        - return True
        #
        #    else:  (it was REJECTED)
        #        - Execute an INSERT INTO the 'rejections' table.
        #        - Columns: report_id, reason, score
        #        - Values: (?, ?, ?)
        #        - Call: await self.send_event("error", f"REJECTED: {reason_line}")
        #        - return False
        #
        # 5. Don't forget db_conn.commit() at the very end of BOTH paths!
        #
        # --- FILL IN GAP 14 BELOW ---
        lines = judge_output.split('\n')
        score_line = lines[0].replace("SCORE:", "").strip()
        verdict_line = lines[1].replace("VERDICT:", "").strip()
        reason_line = lines[2].replace("REASON:", "").strip()
        score = int(score_line)
        cursor = db_conn.cursor()
        if verdict_line == "APPROVED":
            cursor.execute("UPDATE reports SET status = 'approved', judge_score = ? WHERE id = ?", (score, report_id))
            db_conn.commit()
            await self.send_event("idle", f"Report APPROVED! Score: {score}")
            return True
        else:
            cursor.execute("INSERT INTO rejections (report_id, reason, score) VALUES (?, ?, ?)", (report_id, reason_line, score))
            db_conn.commit()
            await self.send_event("error", f"REJECTED: {reason_line}")
            return False


        # (GAP 14 goes above)
        # =====================================================================

