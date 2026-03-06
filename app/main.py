"""
YT 深度閱讀 — FastAPI 進入點
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

load_dotenv()

from app.api.notes import router as notes_router
from app.services.note_service import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """應用生命週期管理"""
    # 啟動時初始化資料庫
    await init_db()
    # 確保資料目錄存在
    data_dir = os.getenv("DATA_DIR", "data")
    os.makedirs(os.path.join(data_dir, "notes"), exist_ok=True)
    os.makedirs(os.path.join(data_dir, "temp"), exist_ok=True)
    yield


app = FastAPI(
    title="YT 深度閱讀",
    description="將 YouTube 影片轉化為結構化繁體中文深度閱讀筆記",
    version="1.0.0",
    lifespan=lifespan,
)

# 掛載靜態檔案
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# 引入 API 路由
app.include_router(notes_router)


# === 頁面路由 ===

@app.get("/")
async def index(request: Request):
    """首頁 — 新增影片筆記"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/notes")
async def notes_page(request: Request):
    """筆記列表頁面"""
    return templates.TemplateResponse("notes.html", {"request": request})


@app.get("/notes/{note_id}")
async def reader_page(request: Request, note_id: str):
    """筆記閱讀器頁面"""
    return templates.TemplateResponse("reader.html", {"request": request, "note_id": note_id})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
