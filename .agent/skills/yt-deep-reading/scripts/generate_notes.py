"""
步驟 4：深度筆記生成
使用 LLM 根據繁中逐字稿產出結構化的 Markdown 深度閱讀筆記。
"""
import os
import json
import httpx
from pathlib import Path
from datetime import datetime


def generate_notes(
    translated_data: dict,
    video_info: dict,
    output_dir: str,
    config: dict = None,
    progress_callback=None,
) -> dict:
    """
    根據翻譯後的逐字稿生成深度閱讀筆記。

    Args:
        translated_data: 翻譯後的資料 (translated_text, translated_segments)
        video_info: 影片資訊 (title, source_url, duration, thumbnail)
        output_dir: 輸出目錄
        config: LLM 配置
        progress_callback: 進度回調函數

    Returns:
        dict: {
            "markdown_path": str,   # 筆記 Markdown 路徑
            "title": str,           # 筆記標題
        }
    """
    config = config or {}

    if progress_callback:
        progress_callback(5, "正在準備深度筆記生成...")

    translated_text = translated_data.get("translated_text", "")
    if not translated_text:
        raise ValueError("翻譯後的文本為空，無法生成筆記")

    # 讀取 Prompt 範本
    prompt_template = _load_prompt_template(config)

    if progress_callback:
        progress_callback(15, "正在使用 LLM 生成深度筆記...")

    # 呼叫 LLM 生成筆記
    notes_content = _generate_with_llm(translated_text, prompt_template, config)

    if progress_callback:
        progress_callback(85, "正在組裝最終筆記...")

    # 組裝完整 Markdown
    title = video_info.get("title", "未知標題")
    source_url = video_info.get("source_url", "")
    duration = video_info.get("duration", "")
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    markdown = _assemble_markdown(
        title=title,
        source_url=source_url,
        duration=duration,
        generated_at=now,
        notes_content=notes_content,
        translated_text=translated_text,
    )

    # 儲存筆記
    os.makedirs(output_dir, exist_ok=True)
    safe_title = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in title)[:60]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{safe_title}_{timestamp}.md"
    markdown_path = os.path.join(output_dir, filename)

    with open(markdown_path, "w", encoding="utf-8") as f:
        f.write(markdown)

    if progress_callback:
        progress_callback(100, "深度筆記生成完成")

    return {
        "markdown_path": markdown_path,
        "title": title,
    }


def _load_prompt_template(config: dict) -> str:
    """載入 Prompt 範本"""
    # 嘗試從技能包目錄載入
    skill_dir = Path(__file__).parent.parent
    template_name = config.get("prompt_template", "deep_reading_prompt.md")
    prompt_path = skill_dir / "prompts" / template_name

    if prompt_path.exists():
        return prompt_path.read_text(encoding="utf-8")

    # 預設 Prompt
    return """請根據以下繁體中文逐字稿，產出一份結構化的深度閱讀筆記，
    包含：內容摘要、核心論點、章節大綱、關鍵概念、反思與延伸問題。
    請使用 Markdown 格式輸出。"""


def _generate_with_llm(text: str, prompt_template: str, config: dict) -> str:
    """呼叫 LLM 生成深度筆記"""
    api_key = config.get("api_key", os.getenv("OPENAI_API_KEY", ""))
    if api_key and api_key.startswith("your-"):
        api_key = ""
    api_base = config.get("api_base", os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"))
    model = config.get("model", os.getenv("OPENAI_MODEL", "gpt-4"))
    temperature = config.get("temperature", 0.5)
    max_tokens = config.get("max_tokens", 8000)

    if not api_key:
        raise ValueError("未設定 OPENAI_API_KEY 環境變數")

    url = f"{api_base.rstrip('/')}/chat/completions"

    # 截斷過長的文本
    max_input_chars = 30000
    if len(text) > max_input_chars:
        text = text[:max_input_chars] + "\n\n[...文本已截斷...]"

    response = httpx.post(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": prompt_template},
                {"role": "user", "content": f"以下是影片的繁體中文逐字稿，請生成深度閱讀筆記：\n\n{text}"},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        },
        timeout=300,
    )

    if response.status_code != 200:
        raise RuntimeError(f"LLM API 錯誤 ({response.status_code}): {response.text}")

    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def _assemble_markdown(
    title: str,
    source_url: str,
    duration: str,
    generated_at: str,
    notes_content: str,
    translated_text: str,
) -> str:
    """組裝完整的 Markdown 筆記"""
    header = f"""# 📖 {title}

> 🔗 來源：{source_url if source_url else '本地檔案'}
> 📅 生成日期：{generated_at}
> ⏱ 影片長度：{duration if duration else '未知'}

---

"""

    footer = f"""

---

## 📝 原始逐字稿（繁中）

<details>
<summary>展開完整逐字稿</summary>

{translated_text}

</details>
"""

    return header + notes_content + footer


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="深度筆記生成")
    parser.add_argument("translated_path", help="翻譯後的 JSON 路徑")
    parser.add_argument("--title", default="未知標題", help="影片標題")
    parser.add_argument("--url", default="", help="影片 URL")
    parser.add_argument("--output-dir", default="./output", help="輸出目錄")
    args = parser.parse_args()

    with open(args.translated_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    video_info = {"title": args.title, "source_url": args.url}
    result = generate_notes(data, video_info, args.output_dir, progress_callback=lambda p, m: print(f"[{p}%] {m}"))
    print(f"筆記已生成: {result['markdown_path']}")
