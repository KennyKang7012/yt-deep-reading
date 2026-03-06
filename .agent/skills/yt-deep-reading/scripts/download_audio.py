"""
步驟 1：音訊下載
使用 yt-dlp 從 YouTube 下載音訊，或從本地 MP4 提取音軌。
"""
import os
import json
import subprocess
import sys
from pathlib import Path


def download_audio(source: str, output_dir: str, progress_callback=None) -> dict:
    """
    從 YouTube URL 下載音訊或從本地 MP4 提取音軌。

    Args:
        source: YouTube URL 或本地 MP4 檔案路徑
        output_dir: 輸出目錄
        progress_callback: 進度回調函數 (percent: int, message: str)

    Returns:
        dict: {
            "audio_path": str,     # 輸出音訊檔案路徑
            "title": str,          # 影片標題
            "duration": str,       # 影片長度
            "thumbnail": str       # 縮圖 URL
        }
    """
    os.makedirs(output_dir, exist_ok=True)

    if _is_url(source):
        return _download_from_youtube(source, output_dir, progress_callback)
    else:
        return _extract_from_mp4(source, output_dir, progress_callback)


def _is_url(source: str) -> bool:
    """判斷輸入是否為 URL"""
    return source.startswith("http://") or source.startswith("https://")


def _download_from_youtube(url: str, output_dir: str, progress_callback=None) -> dict:
    """從 YouTube 下載音訊"""
    if progress_callback:
        progress_callback(5, "正在解析 YouTube 連結...")

    # 先取得影片資訊
    info = _get_video_info(url)
    title = info.get("title", "Untitled")
    duration = info.get("duration_string", "00:00")
    thumbnail = info.get("thumbnail", "")

    if progress_callback:
        progress_callback(15, f"正在下載音訊：{title}")

    # 設定輸出路徑
    safe_title = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in title)[:80]
    output_template = os.path.join(output_dir, f"{safe_title}.%(ext)s")

    # 使用 yt-dlp 下載音訊
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "--output", output_template,
        "--no-playlist",
        "--quiet",
        "--progress",
        url
    ]

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    stdout, stderr = process.communicate()

    if process.returncode != 0:
        raise RuntimeError(f"yt-dlp 下載失敗: {stderr}")

    # 找到下載的檔案
    audio_path = _find_audio_file(output_dir, safe_title)

    if progress_callback:
        progress_callback(100, "音訊下載完成")

    return {
        "audio_path": str(audio_path),
        "title": title,
        "duration": duration,
        "thumbnail": thumbnail,
    }


def _extract_from_mp4(mp4_path: str, output_dir: str, progress_callback=None) -> dict:
    """從本地 MP4 檔案提取音軌"""
    if not os.path.exists(mp4_path):
        raise FileNotFoundError(f"找不到檔案: {mp4_path}")

    file_size_mb = os.path.getsize(mp4_path) / (1024 * 1024)
    if file_size_mb > 100:
        raise ValueError(f"檔案大小 ({file_size_mb:.1f}MB) 超過 100MB 限制")

    if progress_callback:
        progress_callback(10, "正在從 MP4 提取音軌...")

    title = Path(mp4_path).stem
    output_path = os.path.join(output_dir, f"{title}.mp3")

    # 使用 yt-dlp 提取音軌（也支援本地檔案）
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        "--output", output_path,
        "--quiet",
        mp4_path
    ]

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    stdout, stderr = process.communicate()

    if process.returncode != 0:
        raise RuntimeError(f"音軌提取失敗: {stderr}")

    if progress_callback:
        progress_callback(100, "音軌提取完成")

    return {
        "audio_path": output_path,
        "title": title,
        "duration": "",
        "thumbnail": "",
    }


def _get_video_info(url: str) -> dict:
    """取得 YouTube 影片資訊"""
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--dump-json",
        "--no-download",
        "--no-playlist",
        "--quiet",
        url
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode != 0:
        raise RuntimeError(f"無法取得影片資訊: {result.stderr}")

    return json.loads(result.stdout)


def _find_audio_file(directory: str, name_prefix: str) -> str:
    """在目錄中尋找下載的音訊檔案"""
    for ext in [".mp3", ".m4a", ".wav", ".opus", ".webm"]:
        for f in Path(directory).glob(f"*{ext}"):
            if name_prefix in f.stem:
                return str(f)

    # 如果找不到符合前綴的，回傳最新的音訊檔案
    audio_files = []
    for ext in [".mp3", ".m4a", ".wav", ".opus", ".webm"]:
        audio_files.extend(Path(directory).glob(f"*{ext}"))

    if audio_files:
        return str(max(audio_files, key=lambda f: f.stat().st_mtime))

    raise FileNotFoundError(f"在 {directory} 找不到音訊檔案")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="下載音訊")
    parser.add_argument("source", help="YouTube URL 或本地 MP4 路徑")
    parser.add_argument("--output-dir", default="./output", help="輸出目錄")
    args = parser.parse_args()

    result = download_audio(args.source, args.output_dir, lambda p, m: print(f"[{p}%] {m}"))
    print(json.dumps(result, ensure_ascii=False, indent=2))
