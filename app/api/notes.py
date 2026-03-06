"""
筆記 API 路由
提供筆記的 CRUD REST API 與 WebSocket 進度訂閱。
"""
import os
import shutil
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import FileResponse
from typing import Optional

from app.models.schemas import (
    CreateNoteRequest,
    NoteResponse,
    NoteListResponse,
    NoteDetailResponse,
    SourceType,
)
from app.services import note_service
from app.services.task_manager import start_task
from app.api.websocket import manager as ws_manager

router = APIRouter(prefix="/api/notes", tags=["notes"])


@router.post("", response_model=NoteResponse)
async def create_note(
    source_url: Optional[str] = Form(None),
    source_type: str = Form("youtube"),
    file: Optional[UploadFile] = File(None),
):
    """建立新筆記並啟動處理任務"""
    # 驗證輸入
    if source_type == "youtube":
        if not source_url:
            raise HTTPException(status_code=400, detail="請提供 YouTube 連結")
        if not _validate_youtube_url(source_url):
            raise HTTPException(status_code=400, detail="無效的 YouTube 連結格式")
        source = source_url
    elif source_type == "upload":
        if not file:
            raise HTTPException(status_code=400, detail="請上傳 MP4 檔案")
        if not file.filename.lower().endswith(".mp4"):
            raise HTTPException(status_code=400, detail="僅支援 MP4 格式")

        # 儲存上傳的檔案
        data_dir = os.getenv("DATA_DIR", "data")
        upload_dir = os.path.join(data_dir, "temp", "uploads")
        os.makedirs(upload_dir, exist_ok=True)

        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as f:
            content = await file.read()
            max_size = int(os.getenv("MAX_UPLOAD_SIZE_MB", "100")) * 1024 * 1024
            if len(content) > max_size:
                raise HTTPException(status_code=400, detail=f"檔案大小超過 {os.getenv('MAX_UPLOAD_SIZE_MB', '100')}MB 限制")
            f.write(content)
        source = file_path
    else:
        raise HTTPException(status_code=400, detail="不支援的來源類型")

    # 建立筆記記錄
    result = await note_service.create_note(source_url=source_url, source_type=source_type)
    note_id = result["id"]

    # 啟動背景處理任務
    try:
        await start_task(note_id, source, source_type)
    except RuntimeError as e:
        raise HTTPException(status_code=429, detail=str(e))

    # 返回筆記資訊
    note = await note_service.get_note(note_id)
    return _format_note_response(note)


@router.get("", response_model=NoteListResponse)
async def list_notes(
    status: Optional[str] = Query(None, description="篩選狀態"),
    search: Optional[str] = Query(None, description="搜尋關鍵字"),
    page: int = Query(1, ge=1, description="頁碼"),
    page_size: int = Query(12, ge=1, le=50, description="每頁數量"),
    sort: str = Query("created_at", description="排序欄位"),
    order: str = Query("desc", description="排序方向"),
):
    """取得筆記列表"""
    result = await note_service.get_notes(
        status=status,
        search=search,
        page=page,
        page_size=page_size,
        sort=sort,
        order=order,
    )

    return {
        "notes": [_format_note_response(n) for n in result["notes"]],
        "total": result["total"],
        "page": result["page"],
        "page_size": result["page_size"],
    }


@router.get("/{note_id}", response_model=NoteDetailResponse)
async def get_note(note_id: str):
    """取得單一筆記詳情（含 Markdown 內容）"""
    note = await note_service.get_note(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="找不到筆記")

    response = _format_note_response(note)
    response["markdown_content"] = note_service.read_markdown(note.get("markdown_path", ""))
    return response


@router.delete("/{note_id}")
async def delete_note(note_id: str):
    """刪除筆記"""
    success = await note_service.delete_note(note_id)
    if not success:
        raise HTTPException(status_code=404, detail="找不到筆記")
    return {"message": "筆記已刪除"}


@router.post("/{note_id}/retry")
async def retry_note(note_id: str):
    """重試失敗的任務"""
    note = await note_service.get_note(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="找不到筆記")
    if note["status"] != "failed":
        raise HTTPException(status_code=400, detail="僅能重試失敗的任務")

    # 重設狀態
    await note_service.update_note(
        note_id,
        status="pending",
        progress=0,
        current_step="",
        error_message=None,
    )

    source = note.get("source_url", "")
    source_type = note.get("source_type", "youtube")

    try:
        await start_task(note_id, source, source_type)
    except RuntimeError as e:
        raise HTTPException(status_code=429, detail=str(e))

    return {"message": "任務已重新啟動"}


@router.get("/{note_id}/download")
async def download_note(note_id: str):
    """下載筆記 Markdown 檔案"""
    note = await note_service.get_note(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="找不到筆記")

    markdown_path = note.get("markdown_path")
    if not markdown_path or not os.path.exists(markdown_path):
        raise HTTPException(status_code=404, detail="筆記檔案不存在")

    filename = os.path.basename(markdown_path)
    return FileResponse(
        markdown_path,
        media_type="text/markdown",
        filename=filename,
    )


# === WebSocket ===

@router.websocket("/ws/{note_id}")
async def websocket_endpoint(websocket: WebSocket, note_id: str):
    """WebSocket 進度訂閱"""
    await ws_manager.connect(websocket, note_id)
    try:
        while True:
            # 保持連線活躍，等待客戶端斷線
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, note_id)


# === 工具函數 ===

def _validate_youtube_url(url: str) -> bool:
    """驗證 YouTube URL 格式"""
    import re
    patterns = [
        r'^https?://(www\.)?youtube\.com/watch\?v=[\w-]+',
        r'^https?://youtu\.be/[\w-]+',
        r'^https?://(www\.)?youtube\.com/shorts/[\w-]+',
    ]
    return any(re.match(p, url) for p in patterns)


def _format_note_response(note: dict) -> dict:
    """格式化筆記回應"""
    return {
        "id": note.get("id", ""),
        "title": note.get("title", "處理中..."),
        "source_url": note.get("source_url"),
        "source_type": note.get("source_type", "youtube"),
        "status": note.get("status", "pending"),
        "progress": note.get("progress", 0),
        "current_step": note.get("current_step", ""),
        "error_message": note.get("error_message"),
        "markdown_path": note.get("markdown_path"),
        "video_duration": note.get("video_duration"),
        "thumbnail_url": note.get("thumbnail_url"),
        "created_at": note.get("created_at", ""),
        "completed_at": note.get("completed_at"),
        "processing_time": note.get("processing_time"),
    }
