---
description: 執行 YT 深度閱讀管線，將影片轉為筆記
---

想要快速生成影片筆記嗎？請提供 YouTube 網址，我將為您執行完整的 AI 處理流程。

1. **取得網址**：如果使用者尚未提供，請詢問 YouTube 連結。
2. **執行管線**：
   // turbo
   使用 `run_command` 執行以下指令：

```powershell
uv run python .agent/skills/yt-deep-reading/scripts/cli_launcher.py "<YOUTUBE_URL>"
```

3. **展示成果**：管線完成後，CLI 會輸出 `📄 筆記路徑: <PATH>`。請讀取該 Markdown 檔案內容並摘要給使用者，同時提供檔案路徑連結。

> [!TIP]
> 處理 10 分鐘的影片大約需要 2-3 分鐘，請耐心等候。
