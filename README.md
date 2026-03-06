# 📖 YT 深度閱讀 (YT Deep Reading)

將 YouTube 影片或本地 MP4 轉化為結構化的繁體中文深度閱讀筆記。支援自動下載、Whisper 語音辨識、精準翻譯與 LLM 深度分析。

![專案預覽](docs/images/dashboard.png)

## ✨ 核心特色

- **完整自動化管線**：下載音訊 ➔ 語音轉文字 ➔ 繁中翻譯 ➔ 深度筆記生成。
- **長影片支援**：已優化逾時機制，支援長達數小時的影片處理（如 Podcast 或演講）。
- **高精準度辨識**：使用 OpenAI Whisper API 進行多國語音辨識。
- **結構化深度筆記**：透過 LLM (GPT-4o) 生成包含內容摘要、核心論點、章節大綱與關鍵概念的精美筆記。
- **即時進度追蹤**：Web 介面搭配 WebSocket 即時同步處理狀態。
- **響應式設計**：完美支援桌機與行動裝置閱讀體驗。

## 🛠️ 技術棧

- **後端**：FastAPI, Python 3.10+, `uv` (依賴管理)
- **語音辨識**：OpenAI Whisper API
- **AI 邏輯**：OpenAI API (GPT-4o / GPT-4o-mini)
- **下載工具**：yt-dlp
- **前端**：Vanilla HTML/CSS/JS (佈局系統：CSS Grid/Flexbox)

## 📂 專案文檔

- 📖 [成果導覽與開發紀錄](docs/walkthrough.md)
- 🧠 [開發知識庫與偵錯解決方案](docs/knowledge_base.md)
- ✅ [開發任務清單](docs/task.md)

## 🚀 快速開始

### 1. 安裝環境

本專案建議使用 [`uv`](https://github.com/astral-sh/uv) 進行快速安裝與管理：

```bash
# 複製專案
git clone https://github.com/your-repo/yt-deep-reading.git
cd yt-deep-reading

# 安裝依賴並建立虛擬環境
uv sync
```

### 2. 設定環境變數

將 `.env.example` 複製並更名為 `.env`：

```bash
cp .env.example .env
```

編輯 `.env` 並填入您的 API Key：

- `OPENAI_API_KEY`: 您的 OpenAI API Key (必填)

### 3. 啟動伺服器

```bash
uv run uvicorn app.main:app --port 8001 --reload
```

造訪 `http://localhost:8001` 即可開始使用。

## 授權

MIT License.
