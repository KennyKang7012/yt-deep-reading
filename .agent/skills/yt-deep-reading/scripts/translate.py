"""
步驟 3：繁中翻譯
使用 LLM 將原始語言逐字稿翻譯為繁體中文。
"""
import os
import json
import httpx


TRANSLATION_SYSTEM_PROMPT = """你是一位專業的翻譯專家，擅長將各種語言內容精準翻譯為繁體中文。

翻譯規則：
1. 保持原文的語意、語氣和風格
2. 專有名詞保留原文，並在首次出現時附上繁中翻譯（格式：原文（翻譯））
3. 技術術語使用業界慣用的繁體中文翻譯
4. 保持段落結構，不要合併或拆分段落
5. 翻譯要自然流暢，避免生硬的直譯
6. 若原文已是繁體中文，直接返回原文即可"""


def translate(transcript_data: dict, output_dir: str, config: dict = None, progress_callback=None) -> dict:
    """
    將逐字稿翻譯為繁體中文。

    Args:
        transcript_data: 包含 segments 和 full_text 的逐字稿資料
        output_dir: 輸出目錄
        config: LLM 配置
        progress_callback: 進度回調函數

    Returns:
        dict: {
            "translated_path": str,    # 翻譯後的 JSON 路徑
            "translated_text": str,    # 完整翻譯文本
            "translated_segments": list # 翻譯後的分段列表
        }
    """
    config = config or {}

    if progress_callback:
        progress_callback(5, "正在準備翻譯...")

    full_text = transcript_data.get("full_text", "")
    segments = transcript_data.get("segments", [])

    if not full_text and segments:
        full_text = " ".join(seg.get("text", "") for seg in segments)

    if not full_text:
        raise ValueError("逐字稿內容為空，無法翻譯")

    # 分段翻譯以維持品質
    translated_segments = []
    chunk_size = 3000  # 每段約 3000 字元
    text_chunks = _split_text(full_text, chunk_size)
    total_chunks = len(text_chunks)

    if progress_callback:
        progress_callback(10, f"共 {total_chunks} 段文本待翻譯...")

    translated_parts = []
    for i, chunk in enumerate(text_chunks):
        if progress_callback:
            pct = 10 + int((i / total_chunks) * 80)
            progress_callback(pct, f"正在翻譯第 {i+1}/{total_chunks} 段...")

        translated = _translate_chunk(chunk, config)
        translated_parts.append(translated)

    translated_text = "\n".join(translated_parts)

    # 翻譯分段（如果有時間碼資訊）
    if segments:
        if progress_callback:
            progress_callback(92, "正在處理分段時間碼...")
        translated_segments = _translate_segments(segments, config, progress_callback)
    else:
        translated_segments = [{"text": translated_text}]

    # 儲存翻譯結果
    os.makedirs(output_dir, exist_ok=True)
    result_data = {
        "translated_text": translated_text,
        "translated_segments": translated_segments,
        "source_language": transcript_data.get("language", "unknown"),
    }

    translated_path = os.path.join(output_dir, "translated.json")
    with open(translated_path, "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

    if progress_callback:
        progress_callback(100, "翻譯完成")

    return {
        "translated_path": translated_path,
        "translated_text": translated_text,
        "translated_segments": translated_segments,
    }


def _translate_chunk(text: str, config: dict) -> str:
    """翻譯一段文字"""
    api_key = config.get("api_key", os.getenv("OPENAI_API_KEY", ""))
    if api_key and api_key.startswith("your-"):
        api_key = ""
    api_base = config.get("api_base", os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"))
    model = config.get("model", os.getenv("OPENAI_MODEL", "gpt-4"))

    if not api_key:
        raise ValueError("未設定 OPENAI_API_KEY 環境變數")

    url = f"{api_base.rstrip('/')}/chat/completions"

    response = httpx.post(
        url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": TRANSLATION_SYSTEM_PROMPT},
                {"role": "user", "content": f"請將以下內容翻譯為繁體中文：\n\n{text}"},
            ],
            "temperature": 0.3,
        },
        timeout=300,
    )

    if response.status_code != 200:
        raise RuntimeError(f"LLM API 錯誤 ({response.status_code}): {response.text}")

    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def _translate_segments(segments: list, config: dict, progress_callback=None) -> list:
    """翻譯帶有時間碼的分段"""
    # 將分段合併為較大的 chunk 進行翻譯，然後再拆分回去
    translated_segments = []
    batch_size = 10
    total = len(segments)

    for i in range(0, total, batch_size):
        batch = segments[i:i + batch_size]
        texts = [seg.get("text", "") for seg in batch]
        combined = "\n---\n".join(texts)

        translated = _translate_chunk(combined, config)
        translated_parts = translated.split("\n---\n")

        for j, seg in enumerate(batch):
            t_text = translated_parts[j].strip() if j < len(translated_parts) else seg.get("text", "")
            translated_segments.append({
                "start": seg.get("start", 0),
                "end": seg.get("end", 0),
                "text": t_text,
            })

    return translated_segments


def _split_text(text: str, max_chars: int) -> list:
    """將文本分為較小的段落"""
    if len(text) <= max_chars:
        return [text]

    chunks = []
    sentences = text.replace(". ", ".\n").split("\n")
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) > max_chars and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            current_chunk += " " + sentence if current_chunk else sentence

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks if chunks else [text]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="繁中翻譯")
    parser.add_argument("transcript_path", help="逐字稿 JSON 路徑")
    parser.add_argument("--output-dir", default="./output", help="輸出目錄")
    args = parser.parse_args()

    with open(args.transcript_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    result = translate(data, args.output_dir, progress_callback=lambda p, m: print(f"[{p}%] {m}"))
    print(f"翻譯完成: {result['translated_path']}")
