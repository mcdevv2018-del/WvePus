import aiosqlite
import asyncio
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "waveplus.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id     TEXT PRIMARY KEY,
                detail      TEXT DEFAULT 'Normal',
                level       TEXT DEFAULT 'GCSE',
                followup    INTEGER DEFAULT 1,
                subject     TEXT DEFAULT 'maths',
                trial_start REAL DEFAULT NULL,
                trial_used  INTEGER DEFAULT 0,
                created_at  REAL DEFAULT (unixepoch())
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                user_id    TEXT PRIMARY KEY,
                subject    TEXT,
                history    TEXT DEFAULT '[]',
                updated_at REAL DEFAULT (unixepoch())
            )
        """)
        await db.commit()

async def get_or_create_user(user_id: str) -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        if row is None:
            await db.execute(
                "INSERT INTO users (user_id) VALUES (?)", (user_id,)
            )
            await db.commit()
            async with db.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            ) as cur:
                row = await cur.fetchone()
        return dict(row)

async def update_user(user_id: str, **kwargs):
    if not kwargs:
        return
    sets  = ", ".join(f"{k} = ?" for k in kwargs)
    vals  = list(kwargs.values()) + [user_id]
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"UPDATE users SET {sets} WHERE user_id = ?", vals)
        await db.commit()

async def get_session(user_id: str) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM sessions WHERE user_id = ?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        return dict(row) if row else None

async def save_session(user_id: str, subject: str, history: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO sessions (user_id, subject, history, updated_at)
            VALUES (?, ?, ?, unixepoch())
            ON CONFLICT(user_id) DO UPDATE SET
                subject    = excluded.subject,
                history    = excluded.history,
                updated_at = unixepoch()
        """, (user_id, subject, history))
        await db.commit()

async def clear_session(user_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
        await db.commit()

async def trial_status(user_id: str) -> dict:
    import time, json
    user = await get_or_create_user(user_id)
    from config import TRIAL_QUESTIONS
    used      = user["trial_used"]
    remaining = max(0, TRIAL_QUESTIONS - used)
    return {"used": used, "remaining": remaining, "active": remaining > 0}

async def consume_trial(user_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET trial_used = trial_used + 1 WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()
