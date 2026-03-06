"""
筆記服務 (Note Service)
處理筆記的 CRUD 操作與 SQLite 儲存。
"""
import os
import json
import uuid
import aiosqlite
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict


DB_PATH = os.path.join(os.getenv("DATA_DIR", "data"), "db.sqlite")


async def init_db():
    """初始化資料庫"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL DEFAULT '處理中...',
                source_url TEXT,
                source_type TEXT NOT NULL DEFAULT 'youtube',
                status TEXT NOT NULL DEFAULT 'pending',
                progress INTEGER NOT NULL DEFAULT 0,
                current_step TEXT NOT NULL DEFAULT '',
                error_message TEXT,
                markdown_path TEXT,
                video_duration TEXT,
                thumbnail_url TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT,
                processing_time INTEGER
            )
        """)
        await db.commit()


async def create_note(source_url: Optional[str], source_type: str) -> Dict:
    """建立新筆記記錄"""
    note_id = str(uuid.uuid4())
    now = datetime.now().isoformat()

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO notes (id, source_url, source_type, status, progress, current_step, created_at)
               VALUES (?, ?, ?, 'pending', 0, '', ?)""",
            (note_id, source_url, source_type, now),
        )
        await db.commit()

    return {"id": note_id, "created_at": now}


async def update_note(note_id: str, **kwargs):
    """更新筆記欄位"""
    if not kwargs:
        return

    set_clauses = []
    values = []
    for key, value in kwargs.items():
        set_clauses.append(f"{key} = ?")
        values.append(value)
    values.append(note_id)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"UPDATE notes SET {', '.join(set_clauses)} WHERE id = ?",
            values,
        )
        await db.commit()


async def get_note(note_id: str) -> Optional[Dict]:
    """取得單一筆記"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
        row = await cursor.fetchone()
        if row:
            return dict(row)
    return None


async def get_notes(
    status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 12,
    sort: str = "created_at",
    order: str = "desc",
) -> Dict:
    """取得筆記列表"""
    conditions = []
    params = []

    if status:
        conditions.append("status = ?")
        params.append(status)
    if search:
        conditions.append("(title LIKE ? OR source_url LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    # 安全的排序欄位
    valid_sorts = {"created_at", "title", "completed_at"}
    sort_field = sort if sort in valid_sorts else "created_at"
    sort_order = "DESC" if order.lower() == "desc" else "ASC"

    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        # 計算總數
        cursor = await db.execute(f"SELECT COUNT(*) as total FROM notes {where_clause}", params)
        row = await cursor.fetchone()
        total = row["total"]

        # 取得分頁結果
        offset = (page - 1) * page_size
        cursor = await db.execute(
            f"SELECT * FROM notes {where_clause} ORDER BY {sort_field} {sort_order} LIMIT ? OFFSET ?",
            params + [page_size, offset],
        )
        rows = await cursor.fetchall()

    return {
        "notes": [dict(r) for r in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


async def delete_note(note_id: str) -> bool:
    """刪除筆記"""
    note = await get_note(note_id)
    if not note:
        return False

    # 刪除相關的 Markdown 檔案
    if note.get("markdown_path") and os.path.exists(note["markdown_path"]):
        os.remove(note["markdown_path"])

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        await db.commit()

    return True


def read_markdown(markdown_path: str) -> Optional[str]:
    """讀取 Markdown 檔案內容"""
    if not markdown_path or not os.path.exists(markdown_path):
        return None
    with open(markdown_path, "r", encoding="utf-8") as f:
        return f.read()
