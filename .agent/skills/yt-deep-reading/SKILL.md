---
name: YT 深度閱讀
version: 1.0.0
description: >
  將 YouTube 影片或本地 MP4 轉化為結構化的繁體中文深度閱讀筆記。
  支援自動下載、Whisper 語音辨識、精準翻譯與 LLM 深度分析。
author: KennyKang
tags:
  - youtube
  - transcription
  - translation
  - deep-reading
  - markdown
---

# YT 深度閱讀 技能包

## 概述

本技能將 YouTube 影片或本地 MP4 檔案，透過自動化管線轉化為結構化的繁體中文深度閱讀筆記。

## 處理流程

1. **下載音訊** — 使用 yt-dlp 從 YouTube 下載音訊
2. **語音轉文字** — 使用 Whisper AI 進行語音辨識
3. **繁中翻譯** — 使用 LLM 精準翻譯為繁體中文
4. **深度筆記生成** — 使用 LLM 產出結構化 Markdown 深度閱讀筆記

## 輸入

- YouTube 影片 URL（支援 youtube.com/watch、youtu.be、YouTube Shorts）
- 或本地 MP4 檔案（最大 100MB）

## 輸出

- 結構化 Markdown 深度閱讀筆記（`.md`）
