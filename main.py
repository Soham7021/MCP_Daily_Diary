import os
import sqlite3
import tempfile
from fastmcp import FastMCP  # hypothetical MCP framework

# Database path setup
TEMP_DIR = tempfile.gettempdir()
DB_PATH = os.path.join(TEMP_DIR, "diary.db")

# Initialize MCP server
mcp = FastMCP("DiaryServer")

# DB initialization function
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS diary_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT DEFAULT '',
                mood TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)
    print(f"Database initialized at {DB_PATH}")

init_db()

# Synchronous DB functions
def add_entry(date: str, content: str, tags: str = '', mood: str = '', note: str = '') -> int:
    with sqlite3.connect(DB_PATH) as db:
        cursor = db.execute(
            "INSERT INTO diary_entries (date, content, tags, mood, note) VALUES (?, ?, ?, ?, ?)",
            (date, content, tags, mood, note)
        )
        db.commit()
        return cursor.lastrowid

def get_entry(date: str) -> list:
    with sqlite3.connect(DB_PATH) as db:
        cursor = db.execute("SELECT * FROM diary_entries WHERE date = ?", (date,))
        rows = cursor.fetchall()
        return [dict(id=row[0], date=row[1], content=row[2], tags=row[3], mood=row[4], note=row[5]) for row in rows]

def search_entries(keyword: str) -> list:
    with sqlite3.connect(DB_PATH) as db:
        cursor = db.execute("SELECT * FROM diary_entries WHERE content LIKE ?", ('%' + keyword + '%',))
        rows = cursor.fetchall()
        return [dict(id=row[0], date=row[1], content=row[2], tags=row[3], mood=row[4], note=row[5]) for row in rows]

# MCP tool handlers as synchronous functions

@mcp.tool("add_entry_tool")
def add_entry_tool(params: dict) -> dict:
    date = params.get("date")
    content = params.get("content")
    tags = params.get("tags", "")
    mood = params.get("mood", "")
    note = params.get("note", "")
    if not date or not content:
        return {"error": "Missing 'date' or 'content' parameter"}
    entry_id = add_entry(date, content, tags, mood, note)
    return {"entry_id": entry_id}

@mcp.tool("get_entry_tool")
def get_entry_tool(params: dict) -> dict:
    date = params.get("date")
    if not date:
        return {"error": "Missing 'date' parameter"}
    entries = get_entry(date)
    return {"entries": entries}

@mcp.tool("search_entries_tool")
def search_entries_tool(params: dict) -> dict:
    keyword = params.get("keyword")
    if not keyword:
        return {"error": "Missing 'keyword' parameter"}
    entries = search_entries(keyword)
    return {"entries": entries}

# Run the MCP server
if __name__ == "__main__":
    print("Starting Diary MCP Server with synchronous tools...")
    mcp.run(transport="http", host="0.0.0.0", port=8000)

