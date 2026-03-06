"""
任務管理器 (Task Manager)
管理非同步任務佇列，執行 Skill 管線並推播進度。
"""
import asyncio
import os
import sys
from datetime import datetime
from typing import Dict, Set
from pathlib import Path

from app.services import note_service
from app.api.websocket import manager as ws_manager


# 目前執行中的任務
_running_tasks: Dict[str, asyncio.Task] = {}
_max_concurrent = int(os.getenv("MAX_CONCURRENT_TASKS", "3"))


async def start_task(note_id: str, source: str, source_type: str):
    """啟動新的處理任務"""
    if len(_running_tasks) >= _max_concurrent:
        raise RuntimeError(f"已達到最大並行任務數 ({_max_concurrent})")

    task = asyncio.create_task(_run_pipeline(note_id, source, source_type))
    _running_tasks[note_id] = task

    # 清理完成的任務
    task.add_done_callback(lambda t: _running_tasks.pop(note_id, None))


async def _run_pipeline(note_id: str, source: str, source_type: str):
    """在背景執行管線"""
    try:
        # 更新狀態為處理中
        await note_service.update_note(note_id, status="downloading", progress=0, current_step="下載音訊")

        # 動態匯入管線（避免模組層級的循環依賴）
        skill_path = os.getenv("SKILL_PATH", ".agent/skills/yt-deep-reading")
        scripts_path = os.path.join(os.path.abspath(skill_path), "scripts")

        # 確保 scripts 路徑在 sys.path 中
        parent_path = os.path.dirname(scripts_path)
        if parent_path not in sys.path:
            sys.path.insert(0, parent_path)

        from scripts.pipeline import PipelineController

        # 建立進度回報的回調
        async def _async_progress(step_id, step_name, percent, message):
            await note_service.update_note(
                note_id,
                status=step_id,
                progress=percent,
                current_step=step_name,
            )
            await ws_manager.send_progress(
                note_id=note_id,
                status=step_id,
                current_step=step_name,
                progress=percent,
                message=message,
            )

        main_loop = asyncio.get_running_loop()

        def _sync_progress(step_id, step_name, percent, message):
            """同步的進度回報包裝器，將任務丟回主迴圈"""
            asyncio.run_coroutine_threadsafe(
                _async_progress(step_id, step_name, percent, message),
                main_loop
            )

        controller = PipelineController(
            config={
                "data_dir": os.getenv("DATA_DIR", "data"),
            },
            progress_callback=_sync_progress,
        )

        # 在 executor 中執行同步管線
        def _run_sync_pipeline():
            # httpx 同步請求依賴 event loop
            import asyncio
            asyncio.set_event_loop(asyncio.new_event_loop())
            return controller.run(source, source_type, note_id)
            
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            _run_sync_pipeline,
        )

        # 更新為完成狀態
        now = datetime.now().isoformat()
        await note_service.update_note(
            note_id,
            title=result.get("title", "未知標題"),
            status="completed",
            progress=100,
            current_step="完成",
            markdown_path=result.get("markdown_path", ""),
            video_duration=result.get("duration", ""),
            thumbnail_url=result.get("thumbnail", ""),
            completed_at=now,
            processing_time=result.get("processing_time", 0),
        )

        await ws_manager.send_progress(
            note_id=note_id,
            status="completed",
            current_step="完成",
            progress=100,
            message="深度筆記已生成完成 🎉",
        )

    except Exception as e:
        # 更新為失敗狀態
        await note_service.update_note(
            note_id,
            status="failed",
            error_message=str(e),
        )
        await ws_manager.send_progress(
            note_id=note_id,
            status="failed",
            current_step="錯誤",
            progress=0,
            message=f"處理失敗: {str(e)}",
        )


def get_running_count() -> int:
    """取得目前執行中的任務數"""
    return len(_running_tasks)
