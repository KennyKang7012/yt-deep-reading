# 🧠 YT 深度閱讀 - 開發知識庫與偵錯解決方案

本文件紀錄了在開發「YT 深度閱讀」專案期間所遇到的重大技術問題、知識點及其解決方案，作為後續維護與開發類似專案的參考。

## 1. 非同步事件迴圈 (Asyncio Event Loop) 與多執行緒

### ❌ 問題描述

當在 FastAPI 的背景執行緒 (Executor) 中執行同步的管線代碼，且該代碼內部又呼叫了需要 Event Loop 的非同步庫（如 `httpx` 或資料庫連線）時，會拋出：
`RuntimeError: There is no current event loop in thread 'asyncio_0'.`

### ✅ 解決方案

在背景執行緒的進入點手動建立一個新的事件迴圈：

```python
def _run_sync_pipeline():
    import asyncio
    # 為該執行緒建立專屬的 event loop
    asyncio.set_event_loop(asyncio.new_event_loop())
    return controller.run(...)
```

---

## 2. 跨執行緒的進度回報 (Thread-safe Async Calls)

### ❌ 問題描述

背景執行緒處理管線時，需要呼叫 WebSocket 發送進度到主執行緒。原本使用 `asyncio.ensure_future()` 但這在不同 Thread 的 Loop 間不可靠，導致 UI 進度完全不更新。

### ✅ 解決方案

在主執行緒擷取 `main_loop`，並使用 `run_coroutine_threadsafe`：

```python
main_loop = asyncio.get_running_loop()

def _sync_progress(step_id, message):
    # 安全地將非同步任務派送到主執行緒執行
    asyncio.run_coroutine_threadsafe(
        _async_progress_task(step_id, message),
        main_loop
    )
```

---

## 3. API 金鑰智慧回退機制 (API Key Fallback)

### ❌ 問題描述

使用者在 `.env` 中若留有預設的範例字串（如 `your-whisper-key`），API 調用會因為 401 錯誤而崩潰，而非自動切換到可用的通用金鑰。

### ✅ 解決方案

在讀取環境變數時增加關鍵字檢查：

```python
api_key = os.getenv("WHISPER_API_KEY")
if not api_key or api_key.startswith("your-"):
    # 自動回退至通用 OpenAI 金鑰
    api_key = os.getenv("OPENAI_API_KEY")
```

---

## 4. 長影片處理的超時限制 (Timeout Management)

### ❌ 問題描述

Whisper API 處理超過 20 分鐘的音檔（或 LLM 處理長文本）時，`httpx` 預設的 100~300 秒超時顯然不足，導致長影片轉換頻繁失敗。

### ✅ 解決方案

根據業務邏輯手動延長超時上限至 20 分鐘 (1200s)：

```python
async with httpx.AsyncClient(timeout=1200.0) as client:
    response = await client.post(...)
```

---

## 5. 響應式佈局中的遮擋問題 (UI/UX)

### ❌ 問題描述

固定在底部的工具列 (Fixed Toolbar) 在手機等小螢幕上，會遮擋最後一段閱讀內容或展開按鈕。

### ✅ 解決方案

利用 CSS 媒體查詢 (Media Query) 在小螢幕時為主要內容增加底部補白：

```css
@media (max-width: 768px) {
  .reader-content {
    padding-bottom: 80px; /* 留出空間給底部工具列 */
  }
}
```

---

## 6. 自動化截圖的瑕疵處理

### ❌ 問題描述

自動化工具捕捉全網頁時，固定位置 (Fixed/Sticky) 的元件會隨機出現在頁面各處或重複堆疊。

### ✅ 解決方案

在截圖前透過 JS 腳本動態隱藏這些元件：

```javascript
document.querySelector(".toolbar").style.display = "none";
```

---

## 💡 總結

本專案的開發過程體現了 **「異步與同步混合架構」** 的複雜性。核心教訓在於跨執行緒通訊必須嚴格遵守執行緒安全，且針對外部 API 調用必須具備足夠的容錯 (Fallback) 與寬裕的處理時長 (Timeout)。
