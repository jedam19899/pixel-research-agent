"""
FILE 4: backend/rag_engine.py — The Vector Memory Engine
=========================================================
This file handles everything related to ChromaDB:
  1. Chunking  → Split long web articles into small paragraph-sized pieces
  2. Embedding → ChromaDB automatically converts each chunk to a vector
  3. Storing   → Save the vector + original text + metadata (URL, session_id)
  4. Querying  → Given a question, find the most semantically similar chunks

WHY CHUNKING MATTERS:
  If the Researcher fetches a 10,000-word article and passes it whole to ChromaDB,
  the resulting single vector is an average of all 10,000 words — too diluted to
  be useful for specific queries. By splitting it into ~200-word paragraphs first,
  each chunk has a sharp, focused meaning that retrieval can pinpoint precisely.

CONCEPTS INTRODUCED:
  - chromadb.PersistentClient  → saves vectors to disk (survives restarts)
  - collection.add()           → stores chunks with their text and metadata
  - collection.query()         → finds the N most similar chunks to a question
  - uuid                       → generates unique IDs for each stored chunk
  - Semantic chunking          → splitting by paragraph breaks (\\n\\n) vs fixed size
"""

import chromadb
import uuid
import os
import sqlite3

# ChromaDB will persist vectors to this folder on disk
CHROMA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'chroma_db'))


def get_chroma_collection(collection_name: str = "research_chunks"):
    """
    Returns a ChromaDB collection (like a table, but for vectors).
    Creates it if it doesn't already exist.
    PersistentClient saves all vectors to disk automatically.

    """
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}  # Use cosine similarity for comparisons
    )
    return collection


def chunk_text(text: str, min_length: int = 100) -> list[str]:
    """
    Splits a long article into meaningful paragraph-sized chunks.

    Strategy: Split on double newlines (paragraph breaks).
    Discard any chunk shorter than min_length characters (likely a header or blank).

    GAP 5: Write the chunking logic.
    ─────────────────────────────────────────────────────────
    Two steps:
      1. Split the text into a list by paragraph break:
            paragraphs = text.split("\\n\\n")

      2. Filter the list to keep only chunks longer than min_length.
         Use a list comprehension:
            chunks = [p.strip() for p in paragraphs if len(p.strip()) > min_length]

      3. Return chunks

    WHAT IS A LIST COMPREHENSION?
    It's a compact way to build a filtered list in one line:
        [expression    for item in list    if condition]
    It is the equivalent of:
        chunks = []
        for p in paragraphs:
            if len(p.strip()) > min_length:
                chunks.append(p.strip())

    --- FILL IN GAP 5 BELOW ---
    """
    paragraphs = text.split("\n\n")
    chunks = [p.strip() for p in paragraphs if len(p.strip()) > min_length]
    return chunks

    # ---------------------------


def store_chunks(
    collection,
    chunks: list[str],
    source_url: str,
    session_id: int,
    db_conn: sqlite3.Connection
) -> list[str]:
    """
    Stores a list of text chunks in ChromaDB and logs them to SQLite.

    For each chunk:
      - Generate a unique ID (uuid)
      - Add to ChromaDB (ChromaDB auto-embeds the text)
      - Log the chunk to the SQLite 'retrievals' table for citation tracking

    Returns a list of the chroma_ids that were created.
    """
    chroma_ids = []

    for chunk in chunks:
        # Generate a unique ID for this chunk
        chroma_id = str(uuid.uuid4())

        # Store in ChromaDB — it embeds the text automatically
        collection.add(
            ids=[chroma_id],
            documents=[chunk],
            metadatas=[{"source_url": source_url, "session_id": session_id}]
        )

        # Log to SQLite for citation tracking
        cursor = db_conn.cursor()
        cursor.execute("""
            INSERT INTO retrievals (session_id, source_url, chunk_text, chroma_id)
            VALUES (?, ?, ?, ?)
        """, (session_id, source_url, chunk, chroma_id))

        chroma_ids.append(chroma_id)

    db_conn.commit()
    print(f"[RAG] Stored {len(chunks)} chunks from {source_url}")
    return chroma_ids


def query_chunks(collection, question: str, n_results: int = 5) -> list[str]:
    """
    Retrieves the N most semantically similar chunks to a given question.
    Called by the Writer agent to gather evidence before drafting the report.

    GAP 6: Write the query logic.
    ─────────────────────────────────────────────────────────
    ChromaDB collections have a .query() method:

        results = collection.query(
            query_texts=[question],
            n_results=n_results
        )

    The results object is a dictionary. The actual text chunks
    live at: results["documents"][0]
    (It's a list inside a list because you can query multiple questions at once.
    We only ask one question at a time, so we always want index [0].)

    Steps:
      1. Call collection.query() with the question and n_results
      2. Extract the documents: results["documents"][0]
      3. Return the list of chunk strings

    --- FILL IN GAP 6 BELOW ---
    """
    results = collection.query(
        query_texts=[question],
        n_results=n_results
        
    )
    return results["documents"][0]
    # ---------------------------


# =====================================================================
# QUICK TEST
# =====================================================================
if __name__ == "__main__":
    print("[RAG] Testing RAG engine...")

    # Test chunking
    sample_text = """
    Black holes are regions of spacetime where gravity is so strong that nothing can escape.

    They form when massive stars collapse at the end of their life cycle.
    The boundary of a black hole is called the event horizon.

    At the center of a black hole is a singularity — a point of infinite density.
    Hawking radiation is a theoretical prediction that black holes slowly evaporate.
    """

    collection = get_chroma_collection("test_collection")
    chunks = chunk_text(sample_text)
    print(f"[RAG] Chunks created: {len(chunks)}")
    for i, c in enumerate(chunks):
        print(f"  Chunk {i+1}: {c[:60]}...")

    # Test querying (only works after chunks are stored)
    if chunks:
        # Store chunks without a DB connection for the test
        import chromadb
        chroma_ids = [str(uuid.uuid4()) for _ in chunks]
        collection.add(ids=chroma_ids, documents=chunks, metadatas=[{"source": "test"}]*len(chunks))

        results = query_chunks(collection, "What happens at the center of a black hole?")
        print(f"\n[RAG] Query results ({len(results)} chunks):")
        for r in results:
            print(f"  -> {r[:80]}...")
