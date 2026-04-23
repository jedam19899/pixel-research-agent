import asyncio
import os
from backend.database import initialize_database
from backend.rag_engine import get_chroma_collection
from backend.websocket_manager import manager

async def inspect_db():
    print("Connecting to local database...")
    db_conn = initialize_database()
    cursor = db_conn.cursor()
    
    cursor.execute("SELECT id, content FROM reports ORDER BY id DESC LIMIT 1")
    row = cursor.fetchone()
    if row:
        print("Last Writer Draft:")
        print("="*60)
        print(row[1])
        print("="*60)
    
    cursor.execute("SELECT reason, score FROM rejections WHERE report_id = ?", (row[0],))
    rejection = cursor.fetchone()
    if rejection:
        print(f"Judge Score: {rejection[1]}")
        print(f"Judge Reason: {rejection[0]}")
    
    db_conn.close()

if __name__ == "__main__":
    asyncio.run(inspect_db())
