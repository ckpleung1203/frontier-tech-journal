# 廣東話女聲音頻（Frontier Tech Journal）

本目錄存放有聲書的預製音頻、分段文字與清單。播放器已改為**播放預先製作的音頻檔**，不再使用瀏覽器 Web Speech（`speechSynthesis`），也不會在缺少音頻時 fallback 到普通話／國語或任何 TTS。

## 目前狀態（2026-12-30）

- 播放器、分段清單、女聲設定與翻頁自動載入均已完成並上線。
- **尚未包含任何真實音頻檔**：本環境沒有可公開部署、授權明確的廣東話女聲 TTS（無 Azure／Google／OpenAI 等 API key，亦無已授權的本地女聲模型）；可用的短音效生成工具無法保證逐字朗讀長篇、且公開部署授權未經確認，因此沒有編造任何音頻 URL 或放置靜音檔冒充。
- 未配置音頻的分段，播放器只會顯示「暫無廣東話音頻」，並列出預定檔案路徑。

## 硬性設定

- **語音：廣東話女聲（Cantonese female，`yue-HK`／`zh-HK`）**。所有批量生成的音頻一律使用女聲；禁止男聲、禁止普通話／國語、禁止以 TTS 即時朗讀代替預製音頻。
- 音頻須取得可公開部署、可驗證的授權（例如已付費的雲端 TTS 服務條款允許公開播放與分發，或你本人擁有版權／已獲授權的錄音）。生成服務的條款若未明確允許公開網頁部署，請不要上傳。

## 目錄結構

```
audio/
├── README.md                 本說明
├── playlist.json             分段清單（key、標題、預定檔名、字數、狀態、女聲設定）
├── manifest-embedded.js      可內嵌進 index.html 的 window.FTJ_AUDIO_MANIFEST
├── extract_segments.py       由 index.html 重新抽取正文、產生清單與文字檔
├── text/                     每段可直接送 TTS 的純文字（已跳過圖片/base64/腳本/按鈕/工具列）
│   ├── ch6-01.txt … ch6-09.txt
│   └── day01-01.txt … day01-13.txt
├── ch6/                      （待放入）第六章各篇 m4a/mp3
└── day01/                    （待放入）2026-12-24 創刊號各則新聞 m4a/mp3
```

## 兩個試版的分段對照

| 頁面 | data-audio-key | 分段數 | 預定檔名 | 說明 |
| --- | --- | --- | --- | --- |
| 第六章　能源與電力系統 | `ch6` | 9 篇 | `audio/ch6/ch6-01.m4a` … `ch6-09.m4a` | 每篇專題一個音頻檔 |
| 2026-12-24 創刊號（DAY 01） | `day01` | 13 則 | `audio/day01/day01-01.m4a` … `day01-13.m4a` | 4 張 YouTube 影片卡無可讀正文，已排除並記錄於 `playlist.json` 的 `skippedVideoCards` |

每段的可讀正文已抽取到 `audio/text/<key>.txt`，可直接作為 TTS 輸入；`playlist.json` 內有每段標題、字數、預定檔名與 `status: "pending"`。

## 如何加入音頻（二選一）

### 方式 A：填入清單（推薦，可批量）

1. 把音頻檔放到對應目錄，例如 `audio/ch6/ch6-01.m4a`（MP3 亦可，副檔名與實際格式一致）。
2. 在 `audio/playlist.json` 把該段的 `"src": ""` 改為 `"src": "ch6/ch6-01.m4a"`（相對於 `audio/`，或填完整 `https://` URL），並把 `status` 改為 `"ready"`。
3. 重新產生內嵌清單：執行 `python3 audio/extract_segments.py`，或手動把 `playlist.json` 內容貼入 `index.html` 開頭的 `window.FTJ_AUDIO_MANIFEST`。
4. 提交並推送，等待 GitHub Pages 更新。

### 方式 B：直接在 HTML 標籤綁定

在分頁或文章標籤上加：

```html
<section class="sheet" data-audio-key="ch6" data-audio="audio/ch6/ch6-01.m4a" data-audio-title="第六章">
<article class="topic-article" data-audio="audio/ch6/ch6-01.m4a" data-audio-title="篇名">
```

播放器會優先讀取 `data-audio`，其次讀 `AUDIO_MANIFEST`／`playlist.json`。

## 批量生成流程（建議）

1. **分段**：以 `audio/text/` 內每個 `.txt` 為一個生成任務，避免單一超大檔；每段對應一個 m4a/mp3。
2. **女聲與語言**：使用明確支援粵語女聲的授權服務，例如 Azure AI Speech 的 `zh-HK-HiuMaanNeural`（女聲，實際可用語音以官方最新清單為準）、Google Cloud Text-to-Speech 的 `yue-HK` 女聲，或其他已授權的粵語女聲 TTS／真人錄音。
3. **校對**：生成後對照 `audio/text/` 原文檢查錯讀、漏讀、數字與英文縮寫；保留每段對應的 `key` 與檔名。
4. **驗證可訪問**：推送後用瀏覽器或 `curl -I` 確認每個音頻 URL 回傳 `200`、`Content-Type` 為 `audio/mp4` 或 `audio/mpeg`，且可拖曳進度（GitHub Pages 支援 Range）。
5. **更新清單與部署**：填 `src`、更新 `status`，`git commit/push`，確認固定網址 `https://ckpleung1203.github.io/frontier-tech-journal/` 更新。
6. **擴充到其他章節／日期**：在 `index.html` 對應分頁加 `data-audio-key`，並在 `playlist.json`／`AUDIO_MANIFEST.pages` 增加分段；播放器會自動出現分段下拉與翻頁接續。

## 播放器功能

- 播放／暫停、停止、`−15 秒`／`+15 秒`、進度拖曳、目前／總時長、音量。
- 多分段頁面提供「篇章／分段」下拉；播放中翻頁會自動載入新頁並依「翻頁後自動接續」設定播放或暫停。
- 未配置音頻的頁面顯示「暫無廣東話音頻」，控制鍵停用；不會切換到普通話或 TTS。
- 封面頁自動隱藏播放器；關閉面板會暫停。

## 重新抽取正文

```bash
python3 audio/extract_segments.py
```

該腳本會重新掃描 `index.html`、注入穩定的 `data-audio-key`、輸出 `audio/text/`、`audio/playlist.json` 與 `audio/manifest-embedded.js`。它只讀取可見正文，跳過圖片、base64、腳本、樣式、按鈕、工具列與 YouTube 影片卡。
