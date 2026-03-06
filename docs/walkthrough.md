# 📖 YT 深度閱讀 - 專案開發與偵錯成果錄

本專案已成功建立，並完成所有核心功能與關鍵偵錯。現在使用者可以流暢地將 YouTube 影片或本地 MP4 轉換為結構化的繁體中文深度閱讀筆記。

## ✨ 完成功能亮點

1. **完整管線 (Pipeline)**：支援自動下載、Whisper 語音轉文字、LLM 精準翻譯、以及 AI 深度總結。
2. **智慧 API 容錯**：
   - **金鑰自動回退**：若 `WHISPER_API_KEY` 未設定，系統會自動聰明地改用 `OPENAI_API_KEY`。
   - **長影片支援**：已將 API 逾時時間從 10 分鐘延長至 20 分鐘，完美支持長達數十分鐘的訪談影片。
3. **即時進度監控**：透過 WebSocket 實作五個階段的即時進度條，並修正了執行緒安全的進度發送機制。
4. **極致閱讀體驗**：產出的 Markdown 筆記具備自動生成的章節目錄、重點摘要、核心論點與原始逐字稿展開功能。

## 🛠 偵錯歷程摘要

在開發過程中，我們解決了以下關鍵技術問題：

- **RuntimeError: No event loop in thread**：透過在背景執行緒手動建立並設定 `asyncio` 事件迴圈解決。
- **401 Unauthorized (Dummy Key)**：在後端加入 `.startswith("your-")` 檢查，自動跳過 `.env` 中的預設預留字串。
- **Read Timeout**：針對長影片（如 Podcast），將 `httpx` 的 `timeout` 從 600s 加長至 1200s。
- **WebSocket 斷斷續續**：將 `ensure_future` 改為 `run_coroutine_threadsafe`，確保背景執行緒的進度能正確傳回主執行緒並推播至前端。

## 📸 最終成果展示

![應用程式儀錶板 (Note List)](images/dashboard.png)
_圖 1：筆記列表儀錶板介面_

![筆記閱讀器內容](images/reader_view.png)
_圖 2：排版精美的深度筆記閱讀介面_

![行動版響應式優化](images/mobile_view.png)
_圖 3：行動裝置底部留白驗證_

## 🚀 如何開始

1. 確保 `.env` 中的 `OPENAI_API_KEY` 已填入。
2. 執行 `uv run uvicorn app.main:app --port 8001` 啟動伺服器。
3. 造訪 `http://localhost:8001` 開始生成您的第一份深度閱讀筆記。
