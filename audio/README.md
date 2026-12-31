# 廣東話女聲音頻（Frontier Tech Journal）

本目錄存放有聲書的預製音頻、分段文字與清單。播放器已改為**播放預先製作的音頻檔**，不再使用瀏覽器 Web Speech（`speechSynthesis`），也不會在缺少音頻時 fallback 到普通話／國語或任何 TTS。

## 目前狀態（2026-12-31：全書 145 段音頻已生成並上線）

- **全書可讀頁面已全部配音**：導讀 + 第一章至第十二章 + 7 個每日新聞頁，共 **20 頁、145 段 MP3、總時長約 350 分鐘（5.84 小時）**。
- 統一使用 **edge-tts + `zh-HK-HiuMaanNeural`（HiuMaan，廣東話女聲）**，語速 `-5%`，每段對應 `audio/text/<key>.txt` 的純文字稿。
- 分頁與清單鍵的對應寫在 `window.FTJ_AUDIO_MANIFEST.sheetIndex`，播放器按分頁索引自動解析，因此不需要在 `<section>` 加 `data-audio-key`。
- **音頻由 edge-tts 合成（呼叫 Microsoft Edge 線上 TTS 端點），僅供個人非商業使用**；該端點非微軟對外授權的 Azure 服務，若日後要商業使用或公開分發，建議改用 Azure AI Speech `zh-HK-HiuMaanNeural` 重新生成。
- 未配置音頻的分段仍顯示「暫無廣東話音頻」；不會 fallback 普通話或 TTS。
- **2026-12-31（DAY 08，`sheets[10]`）暫未配音**：該頁刻意不設 `sheetIndex` 映射（10 留空），播放器顯示「暫無廣東話音頻」；要補做時，先 `python3 audio/extract_all.py` 讓它成為新頁面鍵（例如 `day08`），再 `generate_tts.py` 生成，之後 `sheetIndex` 會自動由 `extract_all.py` 的 `PAGES` 產生。

### 已生成音頻清單（2026-12-31）

| 頁面 | 清單鍵 | 段數 | 檔案 | 時長（分鐘） |
| --- | --- | --- | --- | --- |
| 導讀：十二種科技，其實是一條鏈 | `intro` | 12 | `audio/intro/intro-01…12.mp3` | 9.7 |
| 2026-12-24 創刊號（DAY 01） | `day01` | 13 | `audio/day01/day01-01…13.mp3` | 13.6 |
| 2026-12-25（DAY 02） | `day02` | 9 | `audio/day02/day02-01…09.mp3` | 5.4 |
| 2026-12-26（DAY 03） | `day03` | 6 | `audio/day03/day03-01…06.mp3` | 3.4 |
| 2026-12-27（DAY 04） | `day04` | 5 | `audio/day04/day04-01…05.mp3` | 3.1 |
| 2026-12-28（DAY 05） | `day05` | 4 | `audio/day05/day05-01…04.mp3` | 2.8 |
| 2026-12-29（DAY 06） | `day06` | 3 | `audio/day06/day06-01…03.mp3` | 5.0 |
| 2026-12-30（DAY 07） | `day07` | 3 | `audio/day07/day07-01…03.mp3` | 3.6 |
| 第一章 本週總覽 | `ch1` | 4 | `audio/ch1/ch1-01…04.mp3` | 14.9 |
| 第二章 AI 模型與智能體 | `ch2` | 6 | `audio/ch2/ch2-01…06.mp3` | 22.2 |
| 第三章 半導體與芯片設計 | `ch3` | 6 | `audio/ch3/ch3-01…06.mp3` | 22.3 |
| 第四章 機器人與物理 AI | `ch4` | 8 | `audio/ch4/ch4-01…08.mp3` | 27.3 |
| 第五章 量子計算與糾錯 | `ch5` | 9 | `audio/ch5/ch5-01…09.mp3` | 28.9 |
| 第六章 能源與電力系統 | `ch6` | 9 | `audio/ch6/ch6-01…09.mp3` | 39.4 |
| 第七章 自動駕駛與智能交通 | `ch7` | 8 | `audio/ch7/ch7-01…08.mp3` | 24.5 |
| 第八章 腦機接口與精準醫療 | `ch8` | 8 | `audio/ch8/ch8-01…08.mp3` | 25.8 |
| 第九章 太空科技與商業航天 | `ch9` | 8 | `audio/ch9/ch9-01…08.mp3` | 26.5 |
| 第十章 網絡安全與可信 AI | `ch10` | 8 | `audio/ch10/ch10-01…08.mp3` | 22.3 |
| 第十一章 新材料與先進製造 | `ch11` | 8 | `audio/ch11/ch11-01…08.mp3` | 23.6 |
| 第十二章 生物科技與生命科學 | `ch12` | 8 | `audio/ch12/ch12-01…08.mp3` | 26.0 |

切段規則：以每篇文章（章節的 `article.topic-article`、每日頁的非影片 `article.news-card`、導讀的 `article.outlook-card`）為一段；正文超過 1,200 字（不計空白）時按句號／問號／分號切分，碎段併回前段。YouTube 影片卡沒有可讀正文，一律略過（記錄於 `playlist.json` 的 `skippedVideoCards`）。

重新抽取與產生清單：`python3 audio/extract_all.py`（只重建清單用 `--finalize`，不會改動既有 `src`）。
重新生成指定頁：`python3 audio/generate_tts.py --provider edge --accept-edge-terms --voice zh-HK-HiuMaanNeural --rate=-5% --page ch7`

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
├── playlist.json             分段清單（20 頁、145 段；src/status/字數/女聲設定）
├── manifest-embedded.js      可內嵌進 index.html 的 window.FTJ_AUDIO_MANIFEST（含 sheetIndex 映射）
├── extract_all.py            全書抽取／切段／建清單（--finalize 只重建清單）
├── extract_segments.py       早期 ch6/day01 專用抽取腳本（保留作參考）
├── generate_tts.py           批量生成腳本（edge-tts / Azure，固定粵語女聲）
├── text/                     145 個純文字稿（intro/ ch1…ch12/ day01…day07/）
├── intro/  ch1/ … ch12/      各章 MP3（ch7-01.mp3 …）
└── day01/ … day07/           各日期頁 MP3（day02-01.mp3 …）
```

## 如何加入音頻（二選一）

### 方式 A：填入清單（推薦，可批量）

1. 把音頻檔放到對應目錄，例如 `audio/ch6/ch6-01.mp3`（MP3 亦可，副檔名與實際格式一致）。
2. 在 `audio/playlist.json` 把該段的 `"src": ""` 改為 `"src": "ch6/ch6-01.mp3"`（相對於 `audio/`，或填完整 `https://` URL），並把 `status` 改為 `"ready"`。
3. 重新產生內嵌清單：執行 `python3 audio/extract_all.py --finalize`（只重建清單並補上 `sheetIndex`，不改任何 `src`）。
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
python3 audio/extract_all.py              # 重新抽取全部頁面、切段、重建 playlist 與清單
python3 audio/extract_all.py --finalize   # 只重建內嵌清單（不動 src／status）
```

`extract_all.py` 會掃描 `index.html` 的 20 個可讀分頁（導讀、12 章、7 個每日頁），只讀可見正文，跳過圖片、base64、腳本、樣式、按鈕、工具列與 YouTube 影片卡；`index.html` 只改寫內嵌清單區塊，其餘位元組保持不變。

## 逐詞時間軸（pilot：第二章）

```bash
python3 audio/gen_words.py --page ch2            # 一次合成 MP3 + words JSON（不會重用舊時間軸）
python3 audio/gen_words.py --page ch2 --force    # 強制重生
```

`gen_words.py` 用 edge-tts（`zh-HK-HiuMaanNeural`、`rate=-5%`、`boundary="WordBoundary"`）在**同一次串流**同時寫出 MP3 與 `audio/words/<key>.json`，內容為 `[{t,d,text}]`（`t` / `d` 為秒，由 WSS 的 100ns tick 換算）。注意 edge-tts 對粵語預設只回 `SentenceBoundary`，必須顯式指定 `boundary="WordBoundary"` 才有逐詞邊界。目前只有第二章六段（`ch2-01..06`）有時間軸，其餘 139 段仍只有 MP3，前端遇到沒有 `wordsFile` 的頁面一律不高亮（不做字數比例推算）。

預覽入口：`/pilot.html`（由同一份 `index.html` 加上頂部提示條產生，正式版仍是 `index.html`）。
