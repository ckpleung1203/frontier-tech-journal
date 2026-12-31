# Frontier Tech Journal（戰略科技日誌）

固定網址：<https://ckpleung1203.github.io/frontier-tech-journal/>（GitHub Pages，`main` 分支根目錄直接發佈）。

- 主檔 `index.html`：單檔多頁（`section.sheet`），封面 + 目錄 + 21 個內容頁（導讀、本週鏈條、DAY 01–08、第一至第十二章），頁腳 1–23 連續。
- `audio/`：廣東話女聲（edge-tts `zh-HK-HiuMaanNeural`，rate `-5%`）有聲書，`playlist.json` 為清單，`text/` 為文字稿，`words/` 為 WordBoundary 逐詞時間軸。
- 逐字高亮與可收起面板由 `index.html` 內兩個注入區塊 `ftjReaderStyle` / `ftjReaderScript` 提供，清單同步寫在 `window.FTJ_AUDIO_MANIFEST`。
- `pilot.html` 只是轉向 `index.html` 的舊連結保留頁。

## 每週更新「本週鏈條」（每週一次，約 20 分鐘）

「本週鏈條」固定為 `sheets[3]`（第 3 頁，`sheetIndex` 3，音頻鍵 `week01`），**不新增分頁**，避免頁碼無限膨脹。內容只可由該週已刊的每日頁提煉，禁止新增未經核實事實或新來源。

1. **換三個區塊的文字**：在 `index.html` 找 `<section class="sheet" data-audio-key="week01">`，只改 `.body` 內的三組 `<article class="news-card">`：
   - `【邊個瓶頸鬆了】`：1–3 條，每條一句結論（`<h3>`）+ 一句證據（`<p class="lead">`），證據內的 `.evidence` 只可連到該週已刊頁面出現過的來源。
   - `【邊個瓶頸緊了】`：同上。
   - `【下週盯一個數字】`：只寫一個可量測指標，說明為何是它、何時見真章。
   - 同時更新 `.daily-intro` 的「本週一句」（≤60 字）與 `【歷週】` 清單（在 `<ul class="week-list">` 加一項，舊項保留）。
2. **更新頁首日期**：`.header` 與 `.chapter-title` 的週次／日期範圍。
3. **重生音頻**：把同一批文字寫成 `audio/text/week01.txt`（純文字、無段號前綴、無出處行；超過 1,600 字才切第二段），然後
   ```bash
   python3 audio/gen_words.py --page week01 --force
   ```
   （同一次 stream 同時寫出 `audio/week01/week01-01.mp3` 與 `audio/words/week01-01.json`；目標 4.5–5.5 分鐘。）
4. **同步內嵌清單**：`python3 deepen-work/inject_reader.py`（或手動改 `window.FTJ_AUDIO_MANIFEST` 內 `week01` 的 `src` / `status` / `wordsFile` / `words`），並確認 `sheetIndex` 仍是 `3 → week01`。
5. **驗證**：`python3 deepen-work/verify_site.py`（頁腳 1–23、目錄 `data-go` 2–23、清單 22 頁 95 段）、`python3 deepen-work/verify_hl_all.py`（逐段定位率 ≥99%、`wrapFail 0`）、390×844 抽測新頁高亮與面板收起。
6. **部署**：把 `index.html`、`audio/week01/*.mp3`、`audio/words/week01-01.json`、`audio/text/week01.txt`、`audio/playlist.json` 複製到部署倉庫，`git commit && git push`；Pages 約 1–2 分鐘 propagate，之後核對 `/`、`/audio/playlist.json`、`week01` mp3（Range 206）與 words JSON 200。

> 星期若同時有新的每日頁，先做每日頁（頁碼在 `week01` 之後整體 +1 的規則不變：每日頁插在 `sheetIndex` 4 起、章節頁再往後），最後才更新「本週鏈條」內容。

## 每日更新

1. 依 `24/12` 頁面為唯一模板寫入當日 `<section class="sheet">`，插在 day08 之後、ch1 之前。
2. 頁腳、目錄 `data-go`、`sheetIndex` 一併 +1，保持 1–23 連續、目錄唯一。
3. `python3 audio/gen_words.py --page dayNN` 生成音頻與時間軸，`inject_reader.py` 同步清單。
4. 驗證後 push；出錯即回退上一版 commit。

## 本地檔案位置

- 站台原始檔：`/home/user/Doubao/chats/38426554786473474/frontier-tech-journal/`
- 部署倉庫：`/home/user/Doubao/chats/38426554786473474/frontier-tech-journal-deploy/`
- 驗證腳本：`deepen-work/verify_site.py`、`verify_words_all.py`、`verify_hl_all.py`、`verify_full_390.py`、`verify_week01_390.py`
