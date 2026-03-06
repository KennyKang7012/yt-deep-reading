"""
步驟 2：語音轉文字
使用 OpenAI Whisper API 或本地 Whisper 模型進行語音辨識。
"""
import os
import json
import httpx


def transcribe(audio_path: str, output_dir: str, config: dict = None, progress_callback=None) -> dict:
    """
    將音訊檔案轉為逐字稿。

    Args:
        audio_path: 音訊檔案路徑
        output_dir: 輸出目錄
        config: 配置 (whisper_mode, whisper_model, whisper_api_key, api_base)
        progress_callback: 進度回調函數

    Returns:
        dict: {
            "transcript_path": str,   # 逐字稿 JSON 路徑
            "language": str,          # 偵測到的語言
            "segments": list          # 分段列表
        }
    """
    config = config or {}
    mode = config.get("whisper_mode", os.getenv("WHISPER_MODE", "api"))

    if progress_callback:
        progress_callback(5, "正在準備語音辨識...")

    if mode == "api":
        result = _transcribe_api(audio_path, config, progress_callback)
    else:
        raise ValueError(f"不支援的 Whisper 模式: {mode}。目前僅支援 'api' 模式。")

    # 儲存逐字稿
    os.makedirs(output_dir, exist_ok=True)
    transcript_filename = os.path.splitext(os.path.basename(audio_path))[0] + "_transcript.json"
    transcript_path = os.path.join(output_dir, transcript_filename)

    with open(transcript_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if progress_callback:
        progress_callback(100, "語音辨識完成")

    return {
        "transcript_path": transcript_path,
        "language": result.get("language", "unknown"),
        "segments": result.get("segments", []),
        "full_text": result.get("text", ""),
    }


def _transcribe_api(audio_path: str, config: dict, progress_callback=None) -> dict:
    """使用 OpenAI Whisper API 進行語音辨識"""
    api_key = config.get("whisper_api_key", os.getenv("WHISPER_API_KEY", os.getenv("OPENAI_API_KEY", "")))
    if api_key and api_key.startswith("your-"):
        api_key = os.getenv("OPENAI_API_KEY", "")
    api_base = config.get("api_base", os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"))
    model = config.get("whisper_model", os.getenv("WHISPER_MODEL", "whisper-1"))

    if not api_key:
        raise ValueError("未設定 WHISPER_API_KEY 或 OPENAI_API_KEY 環境變數")

    if progress_callback:
        progress_callback(20, "正在上傳音訊至 Whisper API...")

    url = f"{api_base.rstrip('/')}/audio/transcriptions"

    file_size_mb = os.path.getsize(audio_path) / (1024 * 1024)
    if progress_callback:
        progress_callback(30, f"正在進行語音辨識（檔案大小: {file_size_mb:.1f}MB）...")

    with open(audio_path, "rb") as audio_file:
        response = httpx.post(
            url,
            headers={"Authorization": f"Bearer {api_key}"},
            files={"file": (os.path.basename(audio_path), audio_file)},
            data={
                "model": model,
                "response_format": "verbose_json",
                "timestamp_granularities[]": "segment",
            },
            timeout=1200,  # 20 分鐘超時
        )

    if response.status_code != 200:
        raise RuntimeError(f"Whisper API 錯誤 ({response.status_code}): {response.text}")

    if progress_callback:
        progress_callback(90, "語音辨識結果處理中...")

    return response.json()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="語音轉文字")
    parser.add_argument("audio_path", help="音訊檔案路徑")
    parser.add_argument("--output-dir", default="./output", help="輸出目錄")
    args = parser.parse_args()

    result = transcribe(args.audio_path, args.output_dir, progress_callback=lambda p, m: print(f"[{p}%] {m}"))
    print(json.dumps(result, ensure_ascii=False, indent=2))
