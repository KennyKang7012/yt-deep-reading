# YT 深度閱讀 — 開發任務清單

## Phase 1: 專案基礎建設

- [x] 初始化 `uv` 專案與 `pyproject.toml`
- [x] 建立完整目錄結構
- [x] 建立 `.env.example` 環境變數範本
- [x] 建立 `.gitignore`
- [x] 偵錯：修復背景執行緒 `asyncio` 事件迴圈問題
- [x] 偵錯：修正 API Key 預設值檢查邏輯與模型設定 (gpt-4o-mini)
- [x] 偵錯：延長 API 逾時時間支援長影片處理

## Phase 2: Skill 技能包核心

- [x] 建立 `SKILL.md` 元數據
- [x] 建立 `scripts/download_audio.py`
- [x] 建立 `scripts/transcribe.py`
- [x] 建立 `scripts/translate.py`
- [x] 建立 `scripts/generate_notes.py`
- [x] 建立 `scripts/pipeline.py`
- [x] 建立 `prompts/deep_reading_prompt.md`
- [x] 建立 `config/default_config.yaml`

## Phase 3: 後端 API

- [x] `app/main.py` — FastAPI 進入點
- [x] `app/models/schemas.py` — Pydantic 資料模型
- [x] `app/services/skill_manager.py` — 技能包管理
- [x] `app/services/task_manager.py` — 任務佇列管理
- [x] `app/services/note_service.py` — 筆記 CRUD
- [x] `app/api/notes.py` — REST API 路由
- [x] `app/api/websocket.py` — WebSocket 進度推播

## Phase 4: Web UI 儀錶板

- [x] `templates/base.html` — 基礎模板 + 側邊欄
- [x] `templates/index.html` — 新增筆記頁面
- [x] `templates/notes.html` — 筆記列表頁面
- [x] `templates/reader.html` — 筆記閱讀器頁面
- [x] `static/index.css` — 全局樣式
- [x] `static/app.js` — 前端主邏輯

## Phase 5: 驗證與文件

- [x] 啟動伺服器並驗證 UI
- [x] 功能測試：成功生成長影片深度閱讀筆記範例
- [x] 建立最終 `walkthrough.md` 文件
- [x] 建立專案 `README.md` 文件
- [x] 同步文檔至 `docs/` 資料夾
