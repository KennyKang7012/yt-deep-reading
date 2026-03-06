"""
WebSocket 管理器
管理 WebSocket 連線並推播處理進度。
"""
import json
from typing import Dict, Set
from fastapi import WebSocket


class ConnectionManager:
    """WebSocket 連線管理器"""

    def __init__(self):
        # note_id -> set of websocket connections
        self._connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, note_id: str):
        """接受新的 WebSocket 連線"""
        await websocket.accept()
        if note_id not in self._connections:
            self._connections[note_id] = set()
        self._connections[note_id].add(websocket)

    def disconnect(self, websocket: WebSocket, note_id: str):
        """斷開 WebSocket 連線"""
        if note_id in self._connections:
            self._connections[note_id].discard(websocket)
            if not self._connections[note_id]:
                del self._connections[note_id]

    async def send_progress(
        self,
        note_id: str,
        status: str,
        current_step: str,
        progress: int,
        message: str,
    ):
        """推播進度訊息到所有訂閱該筆記的連線"""
        if note_id not in self._connections:
            return

        data = json.dumps({
            "type": "progress",
            "data": {
                "note_id": note_id,
                "status": status,
                "current_step": current_step,
                "progress": progress,
                "message": message,
            }
        }, ensure_ascii=False)

        # 複製一份避免迭代中修改
        dead_connections = []
        for ws in self._connections.get(note_id, set()).copy():
            try:
                await ws.send_text(data)
            except Exception:
                dead_connections.append(ws)

        # 清理已斷線的連線
        for ws in dead_connections:
            self.disconnect(ws, note_id)


# 全局單例
manager = ConnectionManager()
