"""
管線控制器 (Pipeline Controller)
串接所有處理步驟：下載音訊 → 語音轉文字 → 繁中翻譯 → 深度筆記生成
"""
import os
import json
import time
from pathlib import Path
from datetime import datetime

from .download_audio import download_audio
from .transcribe import transcribe
from .translate import translate
from .generate_notes import generate_notes


# 管線步驟定義
PIPELINE_STEPS = [
    {"id": "downloading", "name": "下載音訊", "weight": 15},
    {"id": "transcribing", "name": "語音轉文字", "weight": 30},
    {"id": "translating", "name": "繁中翻譯", "weight": 30},
    {"id": "generating", "name": "生成深度筆記", "weight": 25},
]


class PipelineController:
    """管線控制器"""

    def __init__(self, config: dict = None, progress_callback=None):
        """
        Args:
            config: 配置字典
            progress_callback: 全局進度回調 (step_id, step_name, percent, message)
        """
        self.config = config or {}
        self.progress_callback = progress_callback
        self.start_time = None

    def run(self, source: str, source_type: str = "youtube", note_id: str = None) -> dict:
        """
        執行完整管線。

        Args:
            source: YouTube URL 或 MP4 檔案路徑
            source_type: 'youtube' 或 'upload'
            note_id: 筆記 ID（用於組織暫存目錄）

        Returns:
            dict: {
                "markdown_path": str,
                "title": str,
                "duration": str,
                "thumbnail": str,
                "processing_time": int,
            }
        """
        self.start_time = time.time()
        note_id = note_id or datetime.now().strftime("%Y%m%d_%H%M%S")

        # 準備目錄
        data_dir = self.config.get("data_dir", os.getenv("DATA_DIR", "data"))
        temp_dir = os.path.join(data_dir, "temp", note_id)
        output_dir = os.path.join(data_dir, "notes")
        os.makedirs(temp_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)

        try:
            # === 步驟 1：下載音訊 ===
            self._report_progress("downloading", "下載音訊", 0, "正在啟動...")
            audio_result = download_audio(
                source=source,
                output_dir=temp_dir,
                progress_callback=lambda p, m: self._report_progress("downloading", "下載音訊", p, m),
            )
            self._report_progress("downloading", "下載音訊", 100, "音訊下載完成 ✅")

            # === 步驟 2：語音轉文字 ===
            self._report_progress("transcribing", "語音轉文字", 0, "正在啟動...")
            transcript_result = transcribe(
                audio_path=audio_result["audio_path"],
                output_dir=temp_dir,
                config=self.config,
                progress_callback=lambda p, m: self._report_progress("transcribing", "語音轉文字", p, m),
            )
            self._report_progress("transcribing", "語音轉文字", 100, "語音辨識完成 ✅")

            # === 步驟 3：繁中翻譯 ===
            self._report_progress("translating", "繁中翻譯", 0, "正在啟動...")
            translate_result = translate(
                transcript_data=transcript_result,
                output_dir=temp_dir,
                config=self.config,
                progress_callback=lambda p, m: self._report_progress("translating", "繁中翻譯", p, m),
            )
            self._report_progress("translating", "繁中翻譯", 100, "翻譯完成 ✅")

            # === 步驟 4：深度筆記生成 ===
            self._report_progress("generating", "生成深度筆記", 0, "正在啟動...")
            video_info = {
                "title": audio_result.get("title", "未知標題"),
                "source_url": source if source_type == "youtube" else "",
                "duration": audio_result.get("duration", ""),
                "thumbnail": audio_result.get("thumbnail", ""),
            }
            notes_result = generate_notes(
                translated_data=translate_result,
                video_info=video_info,
                output_dir=output_dir,
                config=self.config,
                progress_callback=lambda p, m: self._report_progress("generating", "生成深度筆記", p, m),
            )
            self._report_progress("generating", "生成深度筆記", 100, "深度筆記生成完成 ✅")

            processing_time = int(time.time() - self.start_time)

            return {
                "markdown_path": notes_result["markdown_path"],
                "title": notes_result["title"],
                "duration": audio_result.get("duration", ""),
                "thumbnail": audio_result.get("thumbnail", ""),
                "processing_time": processing_time,
            }

        except Exception as e:
            processing_time = int(time.time() - self.start_time)
            raise PipelineError(str(e), processing_time=processing_time) from e

    def _report_progress(self, step_id: str, step_name: str, percent: int, message: str):
        """回報進度"""
        if self.progress_callback:
            self.progress_callback(step_id, step_name, percent, message)


class PipelineError(Exception):
    """管線執行錯誤"""

    def __init__(self, message: str, processing_time: int = 0):
        super().__init__(message)
        self.processing_time = processing_time
