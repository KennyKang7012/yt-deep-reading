# 🛠️ YT 深度閱讀 - 技能包 (Skill) 使用手冊

本文件旨在說明如何獨立運行 `yt-deep-reading` 技能包，以及如何將其整合或遷移至其他系統中。

## 1. Skill 核心結構

技能包位於 `.agent/skills/yt-deep-reading/`，其目錄結構如下：

- `SKILL.md`: 技能包元數據與功能描述。
- `scripts/`:
  - `pipeline.py`: 核心協調器 (PipelineController)，負責串接所有步驟。
  - `download_audio.py`: 處理 YouTube 下載或 MP4 提取。
  - `transcribe.py`: 呼叫 Whisper API 轉譯音訊。
  - `translate.py`: 呼叫 LLM 進行翻譯。
  - `generate_notes.py`: 呼叫 LLM 生成深度筆記。
- `prompts/`: 存放 AI 生成筆記用的提示詞模板。
- `config/`: 預設參數設定檔 (YAML)。

## 2. 獨立使用方式 (Python API)

如果您想在自己的腳本中調用此技能包，可以參考以下寫法：

```python
import os
from scripts.pipeline import PipelineController

# 1. 初始化配置
config = {
    "data_dir": "your_data_path",  # 存放產出檔案的目錄
}

# 2. 建立回報回調 (Optional)
def my_progress(step_id, step_name, percent, message):
    print(f"[{step_name}] {percent}%: {message}")

# 3. 執行管線
controller = PipelineController(config=config, progress_callback=my_progress)
result = controller.run(
    source="https://www.youtube.com/watch?v=...",
    source_type="youtube",
    note_id="unique_task_id"
)

print(f"成果路徑: {result['markdown_path']}")
```

## 3. 遷移至其他專案 (Portability Guide)

若您想將此技能包移到另一個全新的專案中，請遵循以下步驟：

### 步驟 A：檔案複製

將 `.agent/skills/yt-deep-reading/` 資料夾完整複製到新專案的隨意位置（例如 `plugins/yt-skill/`）。

### 步驟 B：安裝依賴

新專案必須安裝以下核心依賴：

```bash
pip install fastapi uvicorn httpx yt-dlp PyYAML python-dotenv
```

_注意：本 Skill 依賴於系統中已安裝的 `ffmpeg` (用於音訊處理)。_

### 步驟 C：環境變數配置

確保新專案的 `.env` 或系統環境變數中包含：

- `OPENAI_API_KEY`: 必填。
- `WHISPER_API_KEY`: 選填（若無則自動回退至 OPENAI_API_KEY）。
- `OPENAI_MODEL`: 建議設為 `gpt-4o-mini`。

### 步驟 D：程式碼引入修正

由於 Skill 內部腳本會互相匯入，請確保在啟動時將 Skill 的目錄加入 `sys.path`：

```python
import sys
import os

skill_scripts_path = os.path.abspath("path/to/your/skill/scripts")
parent_path = os.path.dirname(skill_scripts_path)
if parent_path not in sys.path:
    sys.path.insert(0, parent_path)

from scripts.pipeline import PipelineController
```

## 4. 常見問題與調整

- **修改摘要語氣**：編輯 `prompts/deep_reading_prompt.md`。
- **調整辨識長度**：如果影片極長，請至 `scripts/transcribe.py` 修改 `timeout` 參數。
- **自定義儲存位置**：在初始化 `PipelineController` 時，透過 `data_dir` 參數指定。

---

_本技能包設計為高度解耦，只要環境變數與依賴補齊，即可在任何 Python 環境中運作。_
