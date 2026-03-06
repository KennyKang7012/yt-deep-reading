# 軟體開發需求文件 (PRD) — YT 深度閱讀

> **Skill 技能包 + Web UI 儀錶板**

## 修訂歷史

| 版本   | 日期       | 描述                    |
| :----- | :--------- | :---------------------- |
| v1.0.0 | 2026-03-06 | 初始版本：完整 PRD 草案 |

---

## 1. 專案概述

### 1.1 產品願景

**YT 深度閱讀** 是一個基於 Skill 技能包架構的智慧影片筆記系統。使用者輸入 YouTube 影片連結或上傳本地 MP4 檔案後，系統將自動執行以下處理流程：

```
下載音訊 → 語音轉文字 (Whisper AI) → 繁中翻譯 → 生成深度筆記 (LLM) → 完成
```

最終產出為**結構化的繁體中文 Markdown 深度閱讀筆記**，並透過 **Web UI 儀錶板** 提供即時進度追蹤與筆記閱讀體驗。

### 1.2 目標使用者

- 希望深度消化 YouTube 英文/多語言影片內容的學習者
- 需要快速將影片轉為可搜尋、可回顧筆記的知識工作者
- 偏好繁體中文閱讀環境的使用者

### 1.3 核心價值

| 核心價值     | 說明                                     |
| :----------- | :--------------------------------------- |
| **一鍵轉化** | 貼上 YouTube 連結即可自動產出深度筆記    |
| **深度理解** | 不只是逐字稿，而是結構化的深度閱讀筆記   |
| **即時追蹤** | Web UI 儀錶板即時顯示每個處理階段的進度  |
| **優雅閱讀** | 內建 Markdown 閱讀器，支援目錄導航與搜尋 |

---

## 2. 核心技術棧

| 類別             | 技術選型                            | 說明                             |
| :--------------- | :---------------------------------- | :------------------------------- |
| **後端框架**     | FastAPI (Python)                    | 非同步高效能 Web 框架            |
| **環境管理**     | `uv`                                | 高效的 Python 套件與虛擬環境管理 |
| **前端技術**     | HTML5 / CSS3 / Vanilla JS           | 原生技術，無框架依賴             |
| **語音轉文字**   | Whisper AI (OpenAI)                 | 高精度多語言語音辨識             |
| **LLM 深度筆記** | Gemini / GPT-4 等 (OpenAI 兼容 API) | 結構化摘要與深度分析             |
| **翻譯引擎**     | LLM 翻譯 / Google Translate API     | 英文逐字稿→繁體中文              |
| **音訊下載**     | `yt-dlp`                            | YouTube 影片音訊下載             |
| **模板引擎**     | Jinja2                              | HTML 模板渲染                    |
| **即時通訊**     | WebSocket (FastAPI)                 | 處理進度即時推播                 |

---

## 3. 功能需求 — Skill 技能包

Skill 技能包是本系統的**核心處理引擎**，負責影片到筆記的完整轉化流程。採用 **Agent Skill Pattern**，與 Web UI 分離，具備獨立運行能力。

### 3.1 技能包結構

```text
.agent/skills/yt-deep-reading/
├── SKILL.md                    # 技能元數據 (name, description)
├── requirements.txt            # 技能專屬依賴
├── scripts/
│   ├── download_audio.py       # 步驟 1：音訊下載
│   ├── transcribe.py           # 步驟 2：語音轉文字
│   ├── translate.py            # 步驟 3：繁中翻譯
│   ├── generate_notes.py       # 步驟 4：深度筆記生成
│   └── pipeline.py             # 管線控制器 — 串接全部步驟
├── prompts/
│   └── deep_reading_prompt.md  # 深度筆記生成用 Prompt 範本
├── config/
│   └── default_config.yaml     # 預設配置（模型、語言、格式等）
└── venv/                       # 技能專屬虛擬環境（隔離依賴）
```

### 3.2 處理管線 (Pipeline)

#### 步驟 1 — 音訊下載 (`download_audio.py`)

| 項目         | 描述                                                                               |
| :----------- | :--------------------------------------------------------------------------------- |
| **輸入**     | YouTube URL 或本地 MP4 檔案路徑                                                    |
| **輸出**     | `.mp3` / `.wav` 音訊檔案                                                           |
| **工具**     | `yt-dlp`                                                                           |
| **功能**     | 支援 `youtube.com/watch`、`youtu.be`、YouTube Shorts 連結格式；本地 MP4 則提取音軌 |
| **限制**     | 本地 MP4 檔案最大 100MB                                                            |
| **進度回報** | 下載百分比即時回報                                                                 |

#### 步驟 2 — 語音轉文字 (`transcribe.py`)

| 項目         | 描述                                   |
| :----------- | :------------------------------------- |
| **輸入**     | 步驟 1 產出的音訊檔案                  |
| **輸出**     | 原始語言逐字稿 (含時間碼的 JSON/SRT)   |
| **工具**     | OpenAI Whisper API 或本地 Whisper 模型 |
| **功能**     | 自動語言偵測、分段標記、時間碼對應     |
| **進度回報** | 轉錄進度百分比                         |

#### 步驟 3 — 繁中翻譯 (`translate.py`)

| 項目         | 描述                                                 |
| :----------- | :--------------------------------------------------- |
| **輸入**     | 步驟 2 產出的逐字稿                                  |
| **輸出**     | 繁體中文逐字稿                                       |
| **工具**     | LLM API（精準翻譯模式）或 Google Translate API       |
| **功能**     | 分段翻譯以維持上下文、保留專有名詞原文、標記技術術語 |
| **進度回報** | 已翻譯段落比例                                       |

#### 步驟 4 — 深度筆記生成 (`generate_notes.py`)

| 項目         | 描述                                                                               |
| :----------- | :--------------------------------------------------------------------------------- |
| **輸入**     | 步驟 3 產出的繁中逐字稿 + Prompt 範本                                              |
| **輸出**     | 結構化 Markdown 深度閱讀筆記                                                       |
| **工具**     | LLM API（Gemini / GPT-4 等，兼容 OpenAI API）                                      |
| **功能**     | 依據 Prompt 範本生成包含摘要、核心論點、時間軸、關鍵概念、反思問題等結構的深度筆記 |
| **進度回報** | 生成階段狀態回報                                                                   |

#### 管線控制器 (`pipeline.py`)

- **串接全部步驟**：依序執行步驟 1→2→3→4
- **中間產物管理**：每步驟的輸出自動成為下一步驟的輸入
- **進度回報機制**：透過 callback / event 機制即時回報當前階段與進度百分比
- **錯誤處理與重試**：任一步驟失敗時提供清晰的錯誤訊息，支援從失敗步驟重試
- **可配置性**：透過 `default_config.yaml` 自訂模型選擇、語言偏好等參數

### 3.3 深度筆記 Markdown 輸出格式

```markdown
# 📖 [影片標題]

> 🔗 來源：[YouTube URL]
> 📅 生成日期：YYYY-MM-DD HH:mm
> ⏱ 影片長度：XX:XX:XX

---

## 📋 內容摘要

[300 字精煉摘要]

## 🎯 核心論點

1. **論點一**：...
2. **論點二**：...
3. **論點三**：...

## 🗂️ 章節大綱

### [時間碼] 章節標題

[該章節的深度解讀]

## 💡 關鍵概念

| 概念 | 定義 | 影片時間碼 |
| :--- | :--- | :--------- |
| ...  | ...  | ...        |

## 🤔 反思與延伸問題

1. ...
2. ...

## 📝 原始逐字稿 (繁中)

<details>
<summary>展開完整逐字稿</summary>
[完整繁體中文逐字稿]
</details>
```

### 3.4 SKILL.md 元數據

```yaml
---
name: YT 深度閱讀
version: 1.0.0
description: >
  將 YouTube 影片或本地 MP4 轉化為結構化的繁體中文深度閱讀筆記。
  支援自動下載、Whisper 語音辨識、精準翻譯與 LLM 深度分析。
author: KennyKang
tags:
  - youtube
  - transcription
  - translation
  - deep-reading
  - markdown
---
```

---

## 4. 功能需求 — Web UI 儀錶板

Web UI 儀錶板作為使用者操作介面，提供任務管理、進度追蹤與筆記閱讀等功能。

### 4.1 頁面結構

```text
Web UI
├── 側邊欄 (Sidebar)
│   ├── Logo + 品牌名 "YT 深度閱讀"
│   ├── + 新增筆記 (導航到新增頁面)
│   └── 📋 筆記列表 (導航到列表頁面)
│
├── 頁面 1: 新增影片筆記 (首頁)
│   ├── 標題區
│   ├── 功能特色說明列 (自動下載 / 語音轉文字 / 繁中翻譯 / 深度筆記)
│   ├── 影片來源選擇 (YouTube 連結 / 上傳 MP4)
│   ├── YouTube 連結輸入框
│   ├── MP4 上傳區 (支援拖拽)
│   ├── 開始生成筆記按鈕
│   └── 處理流程進度條
│
├── 頁面 2: 筆記列表
│   ├── 搜尋與篩選工具列
│   ├── 筆記卡片列表 (縮圖、標題、摘要、日期、狀態)
│   └── 分頁導航
│
└── 頁面 3: 筆記閱讀器
    ├── 筆記導航 (目錄大綱)
    ├── Markdown 渲染閱讀區
    ├── 筆記操作工具列 (下載 .md / 複製 / 刪除)
    └── 影片資訊卡片 (來源、生成日期、長度等)
```

### 4.2 新增影片筆記頁面

#### 功能描述

| 功能                 | 描述                                                                |
| :------------------- | :------------------------------------------------------------------ |
| **影片來源切換**     | Tab 切換 YouTube 連結與上傳 MP4 兩種模式                            |
| **YouTube 連結輸入** | 驗證 URL 格式，支援 `youtube.com/watch`、`youtu.be`、YouTube Shorts |
| **MP4 上傳**         | 支援點擊選擇與拖拽上傳，最大 100MB，顯示檔案名與大小                |
| **開始生成按鈕**     | 驗證輸入後啟動管線處理，按鈕轉為載入狀態                            |
| **即時進度追蹤**     | 透過 WebSocket 顯示 5 階段處理流程的即時進度                        |

#### 進度條設計

```text
[下載音訊] ─✅→ [語音轉文字] ─🔄→ [繁中翻譯] ─⬜→ [生成深度筆記] ─⬜→ [完成]
     ✅ 已完成      🔄 處理中 (含百分比)      ⬜ 等待中
```

每個階段應具備以下狀態：

- `waiting` — 灰色，等待中
- `processing` — 藍色跑馬燈動畫，含進度百分比
- `completed` — 綠色打勾 ✅
- `error` — 紅色叉號 ❌，顯示錯誤訊息

### 4.3 筆記列表頁面

#### 功能描述

| 功能         | 描述                                                  |
| :----------- | :---------------------------------------------------- |
| **搜尋**     | 依標題、內容關鍵字搜尋筆記                            |
| **篩選**     | 依狀態（處理中/已完成/失敗）、日期範圍篩選            |
| **排序**     | 依建立時間、影片標題排序                              |
| **筆記卡片** | 顯示影片縮圖、標題、摘要前 100 字、建立日期、處理狀態 |
| **批量操作** | 多選並批量刪除                                        |
| **分頁**     | 每頁顯示 12 張卡片，前後頁導航                        |

### 4.4 筆記閱讀器頁面

#### 功能描述

| 功能              | 描述                                                             |
| :---------------- | :--------------------------------------------------------------- |
| **Markdown 渲染** | 將深度筆記 `.md` 渲染為精美的 HTML，支援程式碼高亮、表格、引用塊 |
| **目錄導航**      | 自動從 Markdown 標題生成側邊目錄 (TOC)，點擊跳轉                 |
| **搜尋**          | 頁內文字搜尋與高亮                                               |
| **下載**          | 匯出原始 `.md` 檔案                                              |
| **複製**          | 一鍵複製全文 Markdown 到剪貼簿                                   |
| **刪除**          | 刪除筆記並返回列表頁面                                           |
| **影片資訊**      | 顯示影片來源 URL、生成日期、影片長度、處理耗時                   |

### 4.5 UI 設計規範

| 項目       | 規範                                                      |
| :--------- | :-------------------------------------------------------- |
| **色彩**   | 以白色為主色調的明亮介面，藍色作為強調色（CTA 按鈕）      |
| **字體**   | Google Fonts — Noto Sans TC (繁中)；Inter (英文/數字)     |
| **間距**   | 遵循 8px 基線網格系統                                     |
| **圓角**   | 卡片 12px、按鈕 8px、輸入框 8px                           |
| **陰影**   | 卡片使用 `box-shadow: 0 1px 3px rgba(0,0,0,0.08)`         |
| **動畫**   | 狀態切換使用 `transition: 0.2s ease`；進度條使用 CSS 動畫 |
| **響應式** | 支援桌面 (≥1024px) 與平板 (≥768px) 佈局                   |

---

## 5. 系統架構設計

### 5.1 整體架構

```mermaid
graph TD
    A["Web UI (FastAPI + Jinja2)"] -->|HTTP/WS| B[API Layer]
    B -->|觸發| C["技能管理器 (Skill Manager)"]
    C -->|subprocess| D["管線控制器 (Pipeline)"]

    D --> D1["步驟1: yt-dlp 下載音訊"]
    D --> D2["步驟2: Whisper 語音轉文字"]
    D --> D3["步驟3: LLM 翻譯"]
    D --> D4["步驟4: LLM 深度筆記"]

    D -->|進度回報| E["WebSocket Manager"]
    E -->|即時推播| A

    D4 -->|產出| F["Markdown 筆記檔案"]
    F -->|讀取| G["筆記閱讀器"]

    subgraph "應用層 (Application Layer)"
        A
        B
        E
    end

    subgraph "技能層 (Skill Layer)"
        C
        D
        D1
        D2
        D3
        D4
    end

    subgraph "儲存層 (Storage Layer)"
        F
        H["SQLite 元數據"]
        I["音訊/逐字稿暫存"]
    end
```

### 5.2 目錄結構

```text
yt-deep-reading/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI 進入點
│   ├── api/
│   │   ├── __init__.py
│   │   ├── notes.py                # 筆記 CRUD API
│   │   ├── tasks.py                # 任務管理 API
│   │   └── websocket.py            # WebSocket 進度推播
│   ├── services/
│   │   ├── __init__.py
│   │   ├── skill_manager.py        # 技能包發現與執行管理
│   │   ├── task_manager.py         # 任務佇列管理
│   │   └── note_service.py         # 筆記儲存與讀取
│   └── models/
│       ├── __init__.py
│       └── schemas.py              # Pydantic 資料模型
│
├── .agent/skills/yt-deep-reading/  # Skill 技能包（獨立運行）
│   ├── SKILL.md
│   ├── requirements.txt
│   ├── scripts/
│   ├── prompts/
│   ├── config/
│   └── venv/
│
├── static/
│   ├── index.css                   # 全局樣式
│   ├── app.js                      # 前端主邏輯
│   ├── components/
│   │   ├── sidebar.js              # 側邊欄元件
│   │   ├── progress-bar.js         # 進度條元件
│   │   ├── note-card.js            # 筆記卡片元件
│   │   └── markdown-reader.js      # Markdown 閱讀器元件
│   └── libs/
│       └── marked.min.js           # Markdown 解析庫
│
├── templates/
│   ├── base.html                   # 基礎模板（含側邊欄）
│   ├── index.html                  # 新增筆記頁面
│   ├── notes.html                  # 筆記列表頁面
│   └── reader.html                 # 筆記閱讀器頁面
│
├── data/
│   ├── notes/                      # 筆記 Markdown 輸出存放
│   ├── temp/                       # 音訊、逐字稿等中間產物
│   └── db.sqlite                   # 元數據資料庫
│
├── docs/                           # 技術文件
│   ├── prd.md
│   ├── technical_architecture.md
│   └── api_reference.md
│
├── tests/                          # 測試
├── .env                            # 環境變數
├── .env.example                    # 環境變數範例
├── .gitignore
├── pyproject.toml
└── README.md
```

### 5.3 分散式虛擬環境策略

沿用團隊既有的 **Agent Skill Pattern**：

- **Web App (`./venv`)**: FastAPI、Jinja2、uvicorn 等 Web 層依賴
- **Skill (`./agent/skills/yt-deep-reading/venv`)**: yt-dlp、whisper、httpx 等處理層依賴

兩者依賴完全隔離，Skill 可獨立移植至其他專案。

---

## 6. 資料模型與 API 設計

### 6.1 核心資料模型

#### `Note` — 筆記

| 欄位              | 型態         | 描述                                                                                               |
| :---------------- | :----------- | :------------------------------------------------------------------------------------------------- |
| `id`              | `str (UUID)` | 筆記唯一識別碼                                                                                     |
| `title`           | `str`        | 影片標題（自動擷取或使用者輸入）                                                                   |
| `source_url`      | `str?`       | YouTube URL（如適用）                                                                              |
| `source_type`     | `enum`       | `youtube` / `upload`                                                                               |
| `status`          | `enum`       | `pending` / `downloading` / `transcribing` / `translating` / `generating` / `completed` / `failed` |
| `progress`        | `int`        | 當前進度百分比 (0-100)                                                                             |
| `current_step`    | `str`        | 當前處理步驟名稱                                                                                   |
| `error_message`   | `str?`       | 失敗時的錯誤訊息                                                                                   |
| `markdown_path`   | `str?`       | 產出的 Markdown 檔案路徑                                                                           |
| `video_duration`  | `str?`       | 影片長度                                                                                           |
| `thumbnail_url`   | `str?`       | 影片縮圖 URL                                                                                       |
| `created_at`      | `datetime`   | 建立時間                                                                                           |
| `completed_at`    | `datetime?`  | 完成時間                                                                                           |
| `processing_time` | `int?`       | 處理耗時（秒）                                                                                     |

### 6.2 API 端點設計

#### REST API

| 方法     | 路徑                       | 描述                                                           |
| :------- | :------------------------- | :------------------------------------------------------------- |
| `POST`   | `/api/notes`               | 建立新筆記任務 (YouTube URL 或 MP4 上傳)                       |
| `GET`    | `/api/notes`               | 取得筆記列表 (支援 `?status=`, `?search=`, `?page=`, `?sort=`) |
| `GET`    | `/api/notes/{id}`          | 取得單一筆記詳情 (含 Markdown 內容)                            |
| `DELETE` | `/api/notes/{id}`          | 刪除筆記及相關檔案                                             |
| `POST`   | `/api/notes/{id}/retry`    | 重試失敗的筆記任務                                             |
| `GET`    | `/api/notes/{id}/download` | 下載筆記 Markdown 原始檔案                                     |

#### WebSocket

| 路徑                      | 描述                           |
| :------------------------ | :----------------------------- |
| `ws://host/ws/notes/{id}` | 訂閱特定筆記的處理進度即時更新 |

#### WebSocket 訊息格式

```json
{
  "type": "progress",
  "data": {
    "note_id": "uuid-string",
    "status": "transcribing",
    "current_step": "語音轉文字",
    "progress": 45,
    "message": "正在處理第 12/27 段音訊..."
  }
}
```

### 6.3 頁面路由

| 路徑          | 頁面         | 描述                               |
| :------------ | :----------- | :--------------------------------- |
| `/`           | 新增影片筆記 | 首頁 — 輸入 YouTube URL 或上傳 MP4 |
| `/notes`      | 筆記列表     | 檢視所有已建立的筆記               |
| `/notes/{id}` | 筆記閱讀器   | 閱讀特定筆記的深度內容             |

---

## 7. 非功能需求

### 7.1 效能

| 項目         | 指標                          |
| :----------- | :---------------------------- |
| API 回應時間 | 非處理型 API < 200ms          |
| 進度推播延遲 | WebSocket 訊息延遲 < 500ms    |
| 並行任務     | 支援同時處理至少 3 個影片任務 |

### 7.2 可靠性

| 項目             | 描述                                      |
| :--------------- | :---------------------------------------- |
| **錯誤恢復**     | 任務失敗後可從失敗步驟重試，無需從頭開始  |
| **中間產物保留** | 各步驟的輸出暫存於 `data/temp/`，便於除錯 |
| **日誌記錄**     | 所有處理步驟的 stdout / stderr 記錄備查   |

### 7.3 安全性

| 項目         | 描述                                     |
| :----------- | :--------------------------------------- |
| **檔案驗證** | 上傳檔案類型與大小驗證 (MP4, ≤100MB)     |
| **URL 驗證** | 僅接受合法的 YouTube URL 格式            |
| **API Key**  | 支援 `X-API-Key` 標頭驗證 (外部對接場景) |
| **路徑安全** | 防止路徑穿越攻擊 (Path Traversal)        |

### 7.4 可擴展性

| 項目            | 描述                                     |
| :-------------- | :--------------------------------------- |
| **模型切換**    | 透過 `.env` 切換 Whisper 模型與 LLM 模型 |
| **Prompt 自訂** | 透過 `prompts/` 資料夾自訂筆記生成風格   |
| **新步驟擴展**  | Pipeline 架構支援未來插入新的處理步驟    |

---

## 8. 環境變數配置

```bash
# === LLM 設定 ===
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODEL=gpt-4

# === Whisper 設定 ===
WHISPER_API_KEY=your-whisper-key        # 若使用 OpenAI Whisper API
WHISPER_MODEL=whisper-1                 # 或本地模型路徑
WHISPER_MODE=api                        # api / local

# === 翻譯設定 ===
TRANSLATION_ENGINE=llm                  # llm / google
GOOGLE_TRANSLATE_API_KEY=               # 若使用 Google 翻譯

# === 應用設定 ===
SKILL_PATH=.agent/skills/yt-deep-reading
DATA_DIR=data
MAX_UPLOAD_SIZE_MB=100
MAX_CONCURRENT_TASKS=3

# === 安全設定 ===
API_KEY=your-secret-api-key             # 外部 API 驗證金鑰
```

---

## 9. 驗證計畫

### 9.1 自動化測試

| 測試類別     | 範圍                         | 執行方式                           |
| :----------- | :--------------------------- | :--------------------------------- |
| **單元測試** | 各 Pipeline 步驟的獨立功能   | `uv run pytest tests/unit/`        |
| **API 測試** | 所有 REST API 端點 CRUD 操作 | `uv run pytest tests/api/`         |
| **整合測試** | 端對端 Pipeline 流程         | `uv run pytest tests/integration/` |

### 9.2 手動驗收測試

| 場景                   | 步驟                      | 預期結果                                     |
| :--------------------- | :------------------------ | :------------------------------------------- |
| **YouTube 連結轉筆記** | 輸入短影片 URL → 點擊生成 | 5 階段進度條正常推進，最終產出 Markdown 筆記 |
| **MP4 上傳轉筆記**     | 上傳 <5MB MP4 → 點擊生成  | 同上，但跳過下載步驟                         |
| **筆記列表瀏覽**       | 進入筆記列表頁            | 可看到所有已完成筆記卡片                     |
| **筆記閱讀**           | 點選已完成筆記            | Markdown 正確渲染，目錄導航可用              |
| **錯誤處理**           | 輸入無效 URL → 點擊生成   | 顯示清楚的錯誤提示                           |
| **任務重試**           | 對失敗任務點擊重試        | 從失敗步驟繼續處理                           |

### 9.3 瀏覽器相容性

- Chrome 90+ ✅
- Firefox 90+ ✅
- Edge 90+ ✅

---

## 10. 里程碑規劃

| 階段        | 內容                                | 預計產出                         |
| :---------- | :---------------------------------- | :------------------------------- |
| **Phase 1** | Skill 技能包核心管線                | 可透過 CLI 執行影片→筆記完整流程 |
| **Phase 2** | Web UI 儀錶板 — 新增筆記 + 進度追蹤 | 首頁 UI、WebSocket 進度推播      |
| **Phase 3** | Web UI 儀錶板 — 筆記列表 + 閱讀器   | 完整的筆記管理與閱讀體驗         |
| **Phase 4** | 強化 — 錯誤處理、重試、API Key      | 生產環境就緒                     |
