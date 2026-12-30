# 廣東話女聲音頻（Frontier Tech Journal）

本目錄存放有聲書的預製音頻、分段文字與清單。播放器已改為**播放預先製作的音頻檔**，不再使用瀏覽器 Web Speech（`speechSynthesis`），也不會在缺少音頻時 fallback 到普通話／國語或任何 TTS。

## 目前狀態（2026-12-31：22 段音頻已生成並上線）

- **Chapter 6（9 段）與 2026-12-24 創刊號（13 段）共 22 段廣東話女聲 MP3 已生成、接入播放器並部署**，總時長約 53 分鐘。
- 統一使用 **edge-tts + `zh-HK-HiuMaanNeural`（HiuMaan，廣東話女聲）**，語速 `-5%`，每段對應 `audio/text/<key>.txt` 的純文字稿。
- **音頻由 edge-tts 合成（呼叫 Microsoft Edge 線上 TTS 端點），僅供個人非商業使用**；該端點非微軟對外授權的 Azure 服務，若日後要商業使用或公開分發，建議改用 Azure AI Speech `zh-HK-HiuMaanNeural` 重新生成。
- 未配置音頻的分段仍顯示「暫無廣東話音頻」；不會 fallback 普通話或 TTS。

### 已生成音頻清單

| 頁面 | 段數 | 檔案 | 時長 |
| --- | --- | --- | --- |
| 第六章 能源與電力系統 | 9 | `audio/ch6/ch6-01.mp3` … `ch6-09.mp3` | 733 秒 + 187～222 秒×8（合計約 39.6 分鐘） |
| 2026-12-24 創刊號 | 13 | `audio/day01/day01-01.mp3` … `day01-13.mp3` | 48.6～74.4 秒（合計約 13.4 分鐘） |

重新生成或補做其他章節：`python3 audio/generate_tts.py --provider edge --accept-edge-terms --voice zh-HK-HiuMaanNeural --rate=-5% [--page ch6]`

## TTS 方案核查（2026-12-31，本機 Python 3.12、無 NVIDIA GPU）

| 方案 | 本機實測結果 | 授權／公開分發 | 結論 |
| --- | --- | --- | --- |
| **edge-tts**（`pip install edge-tts`） | 可連線；`zh-HK-HiuMaanNeural`、`zh-HK-HiuGaaiNeural` 均為廣東話女聲，已生成 10–12 秒樣本（`deepen-work/sample-hiuma.mp3`、`sample-hiugaai.mp3`），音質自然、速度快 | 走 Microsoft Edge 瀏覽器的**未公開端點**，非 Azure 付費授權路徑；微軟條款未明確授予自動化抓取與公開網站分發，端點可能變更或封鎖 | 技術上最快，但**授權未確認**；未經你明確接受風險前，不 commit 到公開 GitHub Pages。腳本需加 `--accept-edge-terms` 才會執行 |
| **Azure AI Speech**（合規首選） | 本機無 key，未實際呼叫；`zh-HK-HiuMaanNeural` 為官方廣東話女聲 | 付費訂閱條款明確授予客戶使用與分發合成音頻的權利（以 Azure 服務條款為準） | 最快的合規量產路徑：設 `AZURE_SPEECH_KEY`／`AZURE_SPEECH_REGION`，用 `generate_tts.py --provider azure` |
| **Kitten-TTS 2 粵語版**（`jmtl/hk-cantonese-cc0-kitten-tts-2-qat`） | 未下載（約 1.26 GB）；官方 README 稱 CPU 每短句約 27 秒、冷啟動逐行，長篇 22 段在無 GPU 下不實際；且自評「非最自然」、僅一個參考女聲 | 名稱的 CC0 指**訓練資料**；模型本身是 **Stellon Labs Community License**（非 CC0）：非商業免費、年營收／融資低於 100 萬美元可商用但需註冊，分發須附授權與 `Powered by KittenML` 署名；輸出歸使用者所有 | 可離線、授權對個人非商業較友好，但速度與音質不適合本次長篇量產；若要使用需保留署名與授權檔 |
| **Qwen3-TTS 粵語**（`jmtl/hk-cantonese-cc0-qwen3-tts-0.6B`、`koelony/Pica-Qwen3-TTS-1.7B-Cantonese-HK-Preview`） | 未下載；屬 0.6B／1.7B 自迴歸 LLM-TTS，無 GPU 時 CPU 生成很慢，需 transformers／GGUF 運行時 | `apache-2.0`（可商用、可分發，需保留版權與授權） | 授權清晰但本機 CPU 無法在合理時間完成 22 段；可作日後有 GPU 時的離線備案 |
| **VITS 粵語**（`csukuangfj/vits-cantonese-hf-xiaomaiiwn`） | 未下載；sherpa-onnx ONNX 格式 | HuggingFace API 標註 `license=None`，模型卡無授權段落，等同保留所有權 | **不可公開分發**，排除 |
| **espeak-ng** | 本機未安裝；`sudo apt` 因鏡像 503 無法安裝（`Unable to locate package`） | GPL；且為共振峰機械音、粵語女聲自然度不足 | 即使裝好也不符合「自然女聲」要求，排除 |
| **Coqui TTS／Piper／sherpa-onnx** | 本機無現成粵語女聲模型；Coqui 多為 CC-BY-NC 且粵語模型稀缺，Piper 無官方粵語女聲，sherpa-onnx 粵語模型以 ASR 為主 | 各模型授權不一，需逐個核對 | 無可直接量產的合規粵語女聲 |

### 一鍵批量生成（確認授權後）

```bash
# edge-tts：需你明確接受「非微軟授權端點、公開分發風險自擔」
python3 -m pip install --user edge-tts
python3 audio/generate_tts.py --provider edge --accept-edge-terms

# 只生成第六章
python3 audio/generate_tts.py --provider edge --accept-edge-terms --page ch6

# 合規 Azure 路徑（推薦對外公開部署）
export AZURE_SPEECH_KEY=你的key
export AZURE_SPEECH_REGION=hk
python3 audio/generate_tts.py --provider azure --voice zh-HK-HiuMaanNeural
```

腳本會讀取 `audio/text/*.txt`，把每段輸出為 `audio/<page>/<key>.mp3`，更新 `playlist.json` 的 `src`／`status:"ready"`／`voice`，重寫 `manifest-embedded.js`，並把內嵌清單同步回 `index.html`。確認音頻與頁面後再 `git commit/push`。

> 若你選擇 edge-tts 但不希望公開分發，可只在本機或私人範圍使用；對外公開 GitHub Pages 前，建議改用 Azure 或其他已授權服務。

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
├── generate_tts.py           批量生成腳本（edge-tts / Azure，固定粵語女聲）
├── ch6/                      第六章 9 段 MP3（ch6-01.mp3 … ch6-09.mp3）
└── day01/                    2026-12-24 創刊號 13 段 MP3（day01-01.mp3 … day01-13.mp3）
```

## 兩個試版的分段對照

| 頁面 | data-audio-key | 分段數 | 預定檔名 | 說明 |
| --- | --- | --- | --- | --- |
| 第六章　能源與電力系統 | `ch6` | 9 篇 | `audio/ch6/ch6-01.mp3` … `ch6-09.mp3` | 每篇專題一個音頻檔 |
| 2026-12-24 創刊號（DAY 01） | `day01` | 13 則 | `audio/day01/day01-01.mp3` … `day01-13.mp3` | 4 張 YouTube 影片卡無可讀正文，已排除並記錄於 `playlist.json` 的 `skippedVideoCards` |

每段的可讀正文已抽取到 `audio/text/<key>.txt`，可直接作為 TTS 輸入；`playlist.json` 內有每段標題、字數、預定檔名與 `status: "pending"`。

## 如何加入音頻（二選一）

### 方式 A：填入清單（推薦，可批量）

1. 把音頻檔放到對應目錄，例如 `audio/ch6/ch6-01.mp3`（MP3 亦可，副檔名與實際格式一致）。
2. 在 `audio/playlist.json` 把該段的 `"src": ""` 改為 `"src": "ch6/ch6-01.mp3"`（相對於 `audio/`，或填完整 `https://` URL），並把 `status` 改為 `"ready"`。
3. 重新產生內嵌清單：執行 `python3 audio/extract_segments.py`，或手動把 `playlist.json` 內容貼入 `index.html` 開頭的 `window.FTJ_AUDIO_MANIFEST`。
4. 提交並推送，等待 GitHub Pages 更新。

### 方式 B：直接在 HTML 標籤綁定

在分頁或文章標籤上加：

```html
<section class="sheet" data-audio-key="ch6" data-audio="audio/ch6/ch6-01.mp3" data-audio-title="第六章">
<article class="topic-article" data-audio="audio/ch6/ch6-01.mp3" data-audio-title="篇名">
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
