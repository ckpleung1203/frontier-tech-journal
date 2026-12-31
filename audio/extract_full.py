#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全文朗讀抽取（v2）：按 DOM 閱讀順序取整頁正文。

規則
- 由 section .page > .body 的 DOM 順序走訪，保留：章節標題與副標、正文段落、callout、清單、表格（按行，欄位以「，」分隔）、圖說 caption。
- 剔除：header/footer、目錄、按鈕與播放器 UI、頁碼、分類 tag、來源行（圖片來源／資料來源／Photo: 等）、YouTube 影片卡、emoji 與裝飾符號。
- 不寫「<頁面標題> 第 N 段」前綴；段號只在清單 title。
- 切段 ≤1200 字，優先段落邊界，單段過長再按句，末段過碎併回。

用法：python3 audio/extract_full.py            # 抽取並重建 playlist/full 清單
      python3 audio/extract_full.py --dry      # 只印統計，不寫檔
"""
import json, os, re, sys
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
AUDIO = os.path.join(ROOT, 'audio')
TEXTDIR = os.path.join(AUDIO, 'text')
PLAYLIST = os.path.join(AUDIO, 'playlist.json')

MAXC = 1200
MINC = 250

PAGES = [
    (2, 'intro', '導讀：十二種科技，其實是一條鏈'),
    (3, 'day01', '2026-12-24 創刊號（DAY 01）'),
    (4, 'day02', '2026-12-25（DAY 02）'),
    (5, 'day03', '2026-12-26（DAY 03）'),
    (6, 'day04', '2026-12-27（DAY 04）'),
    (7, 'day05', '2026-12-28（DAY 05）'),
    (8, 'day06', '2026-12-29（DAY 06）'),
    (9, 'day07', '2026-12-30（DAY 07）'),
    (10, 'day08', '第 8 篇｜2026.12.31'),
    (11, 'ch1', '第一章　本週總覽'),
    (12, 'ch2', '第二章　AI 模型與智能體'),
    (13, 'ch3', '第三章　半導體與芯片設計'),
    (14, 'ch4', '第四章　機器人與物理 AI'),
    (15, 'ch5', '第五章　量子計算與糾錯'),
    (16, 'ch6', '第六章　能源與電力系統'),
    (17, 'ch7', '第七章　自動駕駛與智能交通'),
    (18, 'ch8', '第八章　腦機接口與精準醫療'),
    (19, 'ch9', '第九章　太空科技與商業航天'),
    (20, 'ch10', '第十章　網絡安全與可信 AI'),
    (21, 'ch11', '第十一章　新材料與先進製造'),
    (22, 'ch12', '第十二章　生物科技與生命科學'),
]

# 頁面裝飾／UI／非朗讀元素
DROP = ['script', 'style', 'img', 'svg', 'iframe', 'source', 'noscript', 'button',
        'input', 'select', 'textarea', 'canvas', '.header', '.footer', '.toolbar',
        '.audio-panel', '.search-panel', '.olbar', '.page-no', '.tag', '.news-meta',
        '.source', '.source-line', '.card-foot', '.section-label', '.video-card',
        '.video-item', '.play', '.map-arrow', '.ico', '.tag-row']

# 裝飾符號與 emoji
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u2B00-\u2BFF\u2190-\u21FF\u2900-\u297F'
                   '\u25A0-\u25FF\u2700-\u27BF\u2049\u203C\u00A9\u00AE\u2122]')
OUTRE = re.compile(r'^(圖片來源|資料來源|圖片出處|Photo|Source|Image|Credit|來源|出處)\s*[:：]')
# 圖說與出處常同一行：「…；圖片來源：X」→ 由標記處截斷，只讀圖說
CREDIT = re.compile(r'[；;，,、]?\s*(?:圖片來源|資料來源|圖片出處|Photo|Source|Image|Credit)\s*[:：]')


def clean_line(s):
    m = CREDIT.search(s)
    if m:
        s = s[:m.start()]
    s = EMOJI.sub('', s)
    s = s.replace('\u200b', '').replace('\ufeff', '')
    s = re.sub(r'[ \t\u3000]+', ' ', s)
    s = re.sub(r'^[-–—·•\u2022\s]+', '', s)
    return s.strip()


def block_text(el):
    """表格按行讀，欄位以「，」分隔；其餘取純文字。"""
    tables = el.find_all('table')
    for t in tables:
        rows = []
        for tr in t.find_all('tr'):
            cells = [re.sub(r'\s+', ' ', c.get_text(' ', strip=True)).strip()
                     for c in tr.find_all(['td', 'th'])]
            cells = [c for c in cells if c]
            if cells:
                rows.append('，'.join(cells))
        p = soup.new_tag('p')
        p.string = '；'.join(rows)
        t.replace_with(p)
    return el


def page_lines(sheet):
    body = sheet.select_one('.page > .body') or sheet.select_one('.body') or sheet
    el = BeautifulSoup(str(body), 'html.parser')
    for sel in DROP:
        for x in el.select(sel):
            x.decompose()
    el = block_text(el)
    raw_all = 0
    for ln in el.get_text('\n').splitlines():
        t = EMOJI.sub('', ln)
        t = re.sub(r'\s+', '', t)
        if t:
            raw_all += len(t)
    out, dropped_out = [], 0
    for ln in el.get_text('\n').splitlines():
        ln = clean_line(ln)
        if not ln:
            continue
        n = len(re.sub(r'\s+', '', ln))
        if OUTRE.match(ln):
            dropped_out += n
            continue
        if re.fullmatch(r'[^\w\u4e00-\u9fff]+', ln):
            continue
        out.append(ln)
    return out, raw_all, dropped_out


SENT = re.compile(r'(?<=[。！？；…!?])')


def chunks_of(blocks):
    """按段落邊界累積，單段過長再按句切，末段過碎併回。"""
    parts, cur = [], ''
    for b in blocks:
        n = len(re.sub(r'\s+', '', b))
        if n > MAXC:
            if cur:
                parts.append(cur)
                cur = ''
            buf = ''
            for s in SENT.split(b):
                if not s:
                    continue
                if len(re.sub(r'\s+', '', buf + s)) > MAXC and buf:
                    parts.append(buf)
                    buf = s
                else:
                    buf += s
            if buf:
                parts.append(buf)
            continue
        if len(re.sub(r'\s+', '', cur + b)) > MAXC and cur:
            parts.append(cur)
            cur = b
        else:
            cur = cur + b if not cur else cur + '\n' + b
    if cur:
        parts.append(cur)
    if len(parts) > 1 and len(re.sub(r'\s+', '', parts[-1])) < MINC:
        parts[-2] = parts[-2] + '\n' + parts[-1]
        parts.pop()
    return parts


def main():
    dry = '--dry' in sys.argv
    raw = open(INDEX, encoding='utf-8').read()
    soup = BeautifulSoup(raw, 'html.parser')
    sheets = soup.select('section.sheet')
    pl = json.load(open(PLAYLIST, encoding='utf-8'))
    import glob
    oldstats = {}
    bks = sorted(glob.glob(os.path.join(ROOT, 'backups', 'playlist.before-fulltext-*.json')))
    if bks:
        ob = json.load(open(bks[-1], encoding='utf-8'))
        oldstats = {k: sum(t['chars'] for t in p['tracks']) for k, p in ob['pages'].items()}
    else:
        oldstats = {k: sum(t['chars'] for t in p['tracks']) for k, p in pl['pages'].items()}

    order, report = [], []
    newpages = {}
    for si, key, ptitle in PAGES:
        lines, dom_chars, dropped = page_lines(sheets[si])
        head = lines[0] if lines else ''
        chunks = chunks_of(lines)
        tracks = []
        for i, ch in enumerate(chunks, 1):
            skey = f'{key}-{i:02d}'
            chars = len(re.sub(r'\s+', '', ch))
            title = f'第 {i} 段' if len(chunks) > 1 or True else ptitle
            if head and head not in ch and len(head) <= 28:
                title = f'第 {i} 段·{head}'
            tracks.append({'key': skey, 'title': title, 'src': '',
                           'plannedSrc': f'{key}/{skey}.mp3',
                           'textFile': f'text/{skey}.txt', 'chars': chars,
                           'status': 'pending', 'voice': '廣東話女聲（HiuMaan）',
                           'engineVoice': 'zh-HK-HiuMaanNeural'})
            if not dry:
                open(os.path.join(TEXTDIR, skey + '.txt'), 'w', encoding='utf-8').write(ch + '\n')
        newpages[key] = {'title': ptitle, 'sheetIndex': si, 'tracks': tracks}
        order.append(key)
        tot = sum(t['chars'] for t in tracks)
        cov = tot / dom_chars * 100 if dom_chars else 0
        cov = tot / dom_chars * 100 if dom_chars else 0
        report.append((key, len(tracks), tot, dom_chars, cov, oldstats.get(key, 0), dropped))
        print(f'{key:6}{len(tracks):4d} 段 {tot:7d} 字 | DOM {dom_chars:7d} 字（出處 {dropped:4d}）| 覆蓋 {cov:6.1f}% | 舊 {oldstats.get(key,0):7d} 字', flush=True)

    print('\n合計段數', sum(len(p['tracks']) for p in newpages.values()),
          '｜字數', sum(t['chars'] for p in newpages.values() for t in p['tracks']))
    if dry:
        return
    pl['pages'] = {k: newpages[k] for k in order}
    pl['sheetIndex'] = {str(si): k for si, k, *_ in PAGES}
    pl['version'] = 3
    json.dump(pl, open(PLAYLIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    json.dump([{'key': r[0], 'segs': r[1], 'new_chars': r[2], 'dom_chars': r[3],
                'coverage': round(r[4], 1), 'old_chars': r[5], 'dropped_source': r[6]} for r in report],
              open('/tmp/fulltext-report.json', 'w'), ensure_ascii=False, indent=1)
    print('playlist 已重建（pending，待生成音頻）')


if __name__ == '__main__':
    main()
