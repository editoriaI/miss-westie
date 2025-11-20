"""Database helpers for Miss Westie."""
import asyncio
from typing import Any, Dict, List, Optional

import aiosqlite

from misswestie.config import DB_PATH


def _dict_from_row(row: aiosqlite.Row) -> Dict[str, Any]:
    return {k: row[k] for k in row.keys()}


async def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        await db.executescript(
            """
            CREATE TABLE IF NOT EXISTS producers_uploads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                filename TEXT NOT NULL,
                path TEXT NOT NULL,
                size INTEGER NOT NULL,
                uploader_id INTEGER NOT NULL,
                uploader_name TEXT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS releases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                cover_path TEXT,
                audio_path TEXT,
                cover_size INTEGER,
                audio_size INTEGER,
                created_by INTEGER NOT NULL,
                created_by_name TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'release',
                archived INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS collabs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requester_id INTEGER NOT NULL,
                requester_name TEXT NOT NULL,
                details TEXT NOT NULL,
                attachment_path TEXT,
                size INTEGER,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                user_name TEXT NOT NULL,
                content TEXT NOT NULL,
                attachment_path TEXT,
                size INTEGER,
                rating INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                datetime TEXT NOT NULL,
                image_path TEXT,
                size INTEGER,
                created_by INTEGER NOT NULL,
                created_by_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        await db.commit()


async def add_producer_upload(**data: Any) -> int:
    query = (
        "INSERT INTO producers_uploads (title, description, filename, path, size, uploader_id, uploader_name)"
        " VALUES (:title, :description, :filename, :path, :size, :uploader_id, :uploader_name)"
    )
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(query, data)
        await db.commit()
        cursor = await db.execute("SELECT last_insert_rowid()")
        row = await cursor.fetchone()
        return int(row[0])


async def list_producer_uploads(limit: int = 10) -> List[Dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM producers_uploads ORDER BY uploaded_at DESC LIMIT ?",
            (limit,),
        )
        rows = await cursor.fetchall()
        return [_dict_from_row(r) for r in rows]


async def add_release(**data: Any) -> int:
    query = (
        "INSERT INTO releases (title, description, cover_path, audio_path, cover_size, audio_size, created_by, created_by_name, category)"
        " VALUES (:title, :description, :cover_path, :audio_path, :cover_size, :audio_size, :created_by, :created_by_name, :category)"
    )
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(query, data)
        await db.commit()
        cursor = await db.execute("SELECT last_insert_rowid()")
        row = await cursor.fetchone()
        return int(row[0])


async def list_releases(include_archived: bool = False, category: Optional[str] = None) -> List[Dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        base = "SELECT * FROM releases"
        conditions = []
        params: List[Any] = []
        if not include_archived:
            conditions.append("archived = 0")
        if category:
            conditions.append("category = ?")
            params.append(category)
        where_clause = f" WHERE {' AND '.join(conditions)}" if conditions else ""
        cursor = await db.execute(base + where_clause + " ORDER BY created_at DESC", params)
        rows = await cursor.fetchall()
        return [_dict_from_row(r) for r in rows]


async def archive_release(release_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("UPDATE releases SET archived = 1 WHERE id = ?", (release_id,))
        await db.commit()
        return cursor.rowcount > 0


async def update_release(release_id: int, **fields: Any) -> bool:
    if not fields:
        return False
    columns = ", ".join([f"{k} = :{k}" for k in fields.keys()])
    fields["id"] = release_id
    query = f"UPDATE releases SET {columns} WHERE id = :id"
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(query, fields)
        await db.commit()
        return cursor.rowcount > 0


async def delete_release(release_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("DELETE FROM releases WHERE id = ?", (release_id,))
        await db.commit()
        return cursor.rowcount > 0


async def add_collab(**data: Any) -> int:
    query = (
        "INSERT INTO collabs (requester_id, requester_name, details, attachment_path, size, status)"
        " VALUES (:requester_id, :requester_name, :details, :attachment_path, :size, :status)"
    )
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(query, data)
        await db.commit()
        cursor = await db.execute("SELECT last_insert_rowid()")
        row = await cursor.fetchone()
        return int(row[0])


async def update_collab_status(collab_id: int, status: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("UPDATE collabs SET status = ? WHERE id = ?", (status, collab_id))
        await db.commit()
        return cursor.rowcount > 0


async def list_collabs(status: Optional[str] = None) -> List[Dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        query = "SELECT * FROM collabs"
        params: List[Any] = []
        if status:
            query += " WHERE status = ?"
            params.append(status)
        query += " ORDER BY created_at DESC"
        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()
        return [_dict_from_row(r) for r in rows]


async def add_feedback(**data: Any) -> int:
    query = (
        "INSERT INTO feedback (user_id, user_name, content, attachment_path, size, rating)"
        " VALUES (:user_id, :user_name, :content, :attachment_path, :size, :rating)"
    )
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(query, data)
        await db.commit()
        cursor = await db.execute("SELECT last_insert_rowid()")
        row = await cursor.fetchone()
        return int(row[0])


async def list_feedback(limit: int = 10) -> List[Dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM feedback ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        rows = await cursor.fetchall()
        return [_dict_from_row(r) for r in rows]


async def add_event(**data: Any) -> int:
    query = (
        "INSERT INTO events (title, datetime, image_path, size, created_by, created_by_name)"
        " VALUES (:title, :datetime, :image_path, :size, :created_by, :created_by_name)"
    )
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(query, data)
        await db.commit()
        cursor = await db.execute("SELECT last_insert_rowid()")
        row = await cursor.fetchone()
        return int(row[0])


async def list_events() -> List[Dict[str, Any]]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM events ORDER BY datetime ASC")
        rows = await cursor.fetchall()
        return [_dict_from_row(r) for r in rows]


async def delete_event(event_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("DELETE FROM events WHERE id = ?", (event_id,))
        await db.commit()
        return cursor.rowcount > 0
