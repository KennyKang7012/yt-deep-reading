"""
Pydantic 資料模型定義
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime
import uuid


class NoteStatus(str, Enum):
    PENDING = "pending"
    DOWNLOADING = "downloading"
    TRANSCRIBING = "transcribing"
    TRANSLATING = "translating"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class SourceType(str, Enum):
    YOUTUBE = "youtube"
    UPLOAD = "upload"


# === 請求模型 ===

class CreateNoteRequest(BaseModel):
    """建立筆記請求"""
    source_url: Optional[str] = Field(None, description="YouTube URL")
    source_type: SourceType = Field(SourceType.YOUTUBE, description="來源類型")


# === 回應模型 ===

class NoteResponse(BaseModel):
    """筆記回應"""
    id: str
    title: str
    source_url: Optional[str] = None
    source_type: SourceType
    status: NoteStatus
    progress: int = 0
    current_step: str = ""
    error_message: Optional[str] = None
    markdown_path: Optional[str] = None
    video_duration: Optional[str] = None
    thumbnail_url: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None
    processing_time: Optional[int] = None


class NoteListResponse(BaseModel):
    """筆記列表回應"""
    notes: List[NoteResponse]
    total: int
    page: int
    page_size: int


class NoteDetailResponse(NoteResponse):
    """筆記詳細回應（含 Markdown 內容）"""
    markdown_content: Optional[str] = None


# === WebSocket 訊息 ===

class ProgressMessage(BaseModel):
    """進度推播訊息"""
    type: str = "progress"
    note_id: str
    status: NoteStatus
    current_step: str
    progress: int
    message: str
