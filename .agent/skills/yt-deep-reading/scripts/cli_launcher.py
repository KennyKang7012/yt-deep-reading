import os
import sys
import argparse
import asyncio
from pathlib import Path

# 將當前目錄加入 sys.path 以便匯入其他腳本
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from scripts.pipeline import PipelineController

def main():
    parser = argparse.ArgumentParser(description="YT 深度閱讀 CLI 啟動器")
    parser.add_argument("source", help="YouTube URL 或 MP4 檔案路徑")
    parser.add_argument("--type", choices=["youtube", "upload"], default="youtube", help="來源類型")
    parser.add_argument("--note-id", help="指定筆記 ID")
    parser.add_argument("--data-dir", default="data", help="資料儲存目錄")

    args = parser.parse_args()

    # 設定環境變數回退邏輯（如果需要可在這補強，但 scripts 內部已有處理）
    
    def progress_callback(step_id, step_name, percent, message):
        print(f"[{step_name}] {percent}%: {message}")

    config = {
        "data_dir": args.data_dir
    }

    controller = PipelineController(config=config, progress_callback=progress_callback)
    
    print(f"🚀 開始處理: {args.source}")
    try:
        result = controller.run(source=args.source, source_type=args.type, note_id=args.note_id)
        print("\n✅ 處理完成！")
        print(f"📌 標題: {result['title']}")
        print(f"📄 筆記路徑: {os.path.abspath(result['markdown_path'])}")
    except Exception as e:
        print(f"\n❌ 處理失敗: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
