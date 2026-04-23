"""
FILE 6: agents/researcher.py — The Information Gatherer
========================================================
This agent searches the web, extracts facts, and stores them in ChromaDB.

It inherits from BaseAgent, so it already has self.system_prompt and
the ability to send WebSocket events.

GAPs IN THIS FILE:
- GAP 10: The 3-retry Tavily search loop
- GAP 11: The Groq LLM fact extraction call

"""

import os
import json
import asyncio
from groq import Groq
from tavily import TavilyClient

# Import the BaseAgent we just built
from agents.base_agent import BaseAgent
# Import the RAG tools we built in File 4
from backend.rag_engine import chunk_text, store_chunks


class ResearcherAgent(BaseAgent):
    """
    The Researcher Agent.
    Inherits from BaseAgent.
    """

    def __init__(self, ws_manager):
        # Run the BaseAgent setup to load the prompt and websocket
        super().__init__("researcher", ws_manager)
        
        # Initialize the API clients needed by this agent
        self.llm_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.search_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    async def run(self, topic: str, session_id: int, db_conn, chroma_collection) -> bool:
        """
        The main execution flow. 
        Step 1: Broadcast status
        Step 2: Search the web (Tavily)
        Step 3: Extract facts (Groq)
        Step 4: Store in ChromaDB
        """
        await self.send_event("searching", f"Searching web for: {topic}")

        # =====================================================================
        # GAP 10: The 3-Retry Tavily Search
        # =====================================================================
        # The web is unstable. We don't want the agent to crash if a search fails.
        # Write a loop that tries to search Tavily up to 3 times.
        #
        # STEPS:
        # 1. Create a variable: max_retries = 3
        # 2. Start a for loop: for attempt in range(max_retries):
        # 3. Inside a try/except block, call the Tavily API (sync):
        #       search_result = self.search_client.search(
        #           query=topic, 
        #           search_depth="advanced", 
        #           max_results=5
        #       )
        # 4. If it succeeds, break out of the loop!
        # 5. If it fails (except Exception as e:), print an error.
        #    If attempt == 2 (the final try), return False because we completely failed.
        #
        # --- FILL IN GAP 10 BELOW ---
        max_retries = 3
        for attempt in range(max_retries):
            try:
                search_result = self.search_client.search(
                    query=topic,
                    search_depth="advanced",
                    include_raw_content=True,
                    max_results=5
                )
                break
            except Exception as e:
                print(f"[RESEARCHER] Search attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    await self.send_event("error", "Failed to search the web after 3 attempts.")
                    return False
                await asyncio.sleep(1)

        # (GAP 10 code goes above, making sure 'search_result' is populated)
        # =====================================================================

        
        await self.send_event("analyzing", "Analyzing search results...")

        # We take the top 5 URLs found by Tavily
        results_list = search_result.get("results", [])
        if not results_list:
            print("[RESEARCHER] No search results found.")
            await self.send_event("error", "No search results found.")
            return False

        # =====================================================================
        # GAP 11: The Groq LLM Call
        # =====================================================================
        # We need to send the search results to the LLM and ask it to extract facts.
        # Because Groq is extremely fast but synchronous in this SDK version, you
        # can just call it sequentially for each result.
        #
        # I have set up the `for loop` for you.
        # 
        # Inside the loop, make the Groq chat.completions.create() call.
        # Remember, you have self.system_prompt (inherited from BaseAgent) 
        # and self.model (inherited from BaseAgent).
        #
        # Send this user prompt: f"Extract facts from this source:\n{content}"
        #
        # =====================================================================
        # GAP 11: The Groq LLM Call
        # =====================================================================
        # We need to send the search results to the LLM and ask it to extract facts.
        
        seen_urls = set()
        
        for result in results_list:
            url = result.get("url")
            
            # Prevent extracting the exact same link twice if Tavily loops
            if url in seen_urls:
                continue
            seen_urls.add(url)
            # Prefer raw_content because it contains the actual article body with author names
            content = result.get("raw_content")
            if not content:
                content = result.get("content")
            
            # Truncate content to avoid exceeding LLM context windows and Groq TPM limits
            if content and len(content) > 2500:
                content = content[:2500] + "... [TRUNCATED]"

            print(f"[RESEARCHER] Extracting from: {url}")
            
            # =====================================================================
            # GAP 21: Cleaner UI Events
            # =====================================================================
            # Previously, you might have sent the raw URL to the frontend here, 
            # which caused the speech bubble to overflow with ugly text.
            # 
            # YOUR ASSIGNMENT:
            # Send a clean UI event using `await self.send_event()`.
            # - The action should be "extracting"
            # - The message should be "Scanning document..." (or an animated "..." if you prefer!)
            await self.send_event("extracting", "Scanning document...")
            # --- Stop filling in GAP 21 ---
            # =====================================================================

            # --> MAKE THE GROQ CALL HERE AND ASSIGN TO extracted_facts
            # --> MAKE THE GROQ CALL HERE AND ASSIGN TO extracted_facts
            response = self.llm_client.chat.completions.create(
                model=self.model,  # Inherited from BaseAgent!
                messages=[
                    {"role": "system", "content": self.system_prompt}, # Inherited from BaseAgent!
                    {"role": "user", "content": f"Extract facts from this source. The exact URL for this source is: {url}\n\nContent:\n{content}"}
                ],
                temperature=0.2
            )
            
            # The API returns a massive JSON object. We have to drill down
            # to get the actual text string the LLM wrote:
            extracted_facts = response.choices[0].message.content

            
            # --> (Ignore this line if you didn't do GAP 11 yet)

            
            # --- Stop filling in GAP 11 ---

            # Now we chunk what the LLM gave us and store it in ChromaDB!
            await self.send_event("storing", f"Storing facts from {url}")
            chunks = chunk_text(extracted_facts)
            if chunks:
                store_chunks(chroma_collection, chunks, url, session_id, db_conn)
                
        await self.send_event("idle", "Research complete!")
        return True
