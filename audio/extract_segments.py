#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
為 Frontier Tech Journal 兩個廣東話女聲試版生成：
- 給 Chapter 6 / 2026-12-24 創刊號分頁注入穩定 data-audio-key（只改開標籤，不重序列化）
- 抽取每段可見正文到 audio/text/<key>.txt（跳過圖片/base64/腳本/按鈕/工具列）
- 產出 audio/playlist.json
- 產出可內嵌的 window.FTJ_AUDIO_MANIFEST JS（src 留空，只給 plannedSrc，不編造 URL）
"""
import json, re, os
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root (audio/..)
INDEX = os.path.join(ROOT, 'index.html')
AUDIO = os.path.join(ROOT, 'audio')
TEXTDIR = os.path.join(AUDIO, 'text')
os.makedirs(TEXTDIR, exist_ok=True)

raw = open(INDEX, encoding='utf-8').read()
soup = BeautifulSoup(raw, 'html.parser')
sheets = soup.select('section.sheet')

# 目標：(sheet index, key, 頁面標題, 分段選擇器, 檔案前綴)
TARGETS = [
    (15, 'ch6', '第六章　能源與電力系統', 'article.topic-article', 'ch6'),
    (3,  'day01', '2026-12-24 創刊號（DAY 01）', 'article.news-card:not(.video-card)', 'day01'),
]

def clean_text(el):
    for tag in el.find_all(['script','style','img','svg','iframe','source','noscript','button','input','select','textarea','h1','h2','h3']):
        tag.decompose()
    for sel in ['.toolbar','.search-panel','.audio-panel','.olbar','.footer','[aria-hidden="true"]','.tag','.article-kicker','.section-label']:
        for x in el.select(sel):
            x.decompose()
    txt = el.get_text('\n')
    lines = []
    for ln in txt.splitlines():
        ln = re.sub(r'[ \t\u3000]+', ' ', ln).strip()
        if ln:
            lines.append(ln)
    out = '\n'.join(lines)
    out = re.sub(r'\n{3,}', '\n\n', out)
    return out.strip()

def slug_title(t, n):
    t = re.sub(r'\s+', ' ', t).strip()
    return t

segments = {}
pages = {}
for idx, key, ptitle, sel, prefix in TARGETS:
    sh = sheets[idx]
    segs = sh.select(sel)
    tracks = []
    for i, seg in enumerate(segs, 1):
        h = seg.find('h3') or seg.find('h2')
        title = slug_title(h.get_text(' ', strip=True) if h else f'{ptitle} 第 {i} 段', i)
        skey = f'{key}-{i:02d}'
        planned = f'{prefix}/{skey}.m4a'
        body = clean_text(seg)
        chars = len(re.sub(r'\s+', '', body))
        txt_path = os.path.join(TEXTDIR, skey + '.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(f'{title}\n\n{body}\n')
        tracks.append({
            'key': skey,
            'title': title,
            'src': '',                 # 尚未製作；禁止編造 URL
            'plannedSrc': planned,
            'textFile': f'text/{skey}.txt',
            'chars': chars,
            'status': 'pending',
            'voice': 'yue-HK-female'
        })
    skipped = []
    if key == 'day01':
        for vc in sh.select('article.news-card.video-card'):
            h = vc.find('h3')
            skipped.append(h.get_text(' ', strip=True) if h else '(YouTube 影片卡)')
    pages[key] = {
        'title': ptitle,
        'voice': 'yue-HK-female',
        'tracks': tracks,
        'skippedVideoCards': skipped
    }
    segments[key] = tracks

# ---- 原始字串注入 sheet 級 data-audio-key（由後往前，避免位移）----
sheet_open = list(re.finditer(r'<section\b[^>]*class="[^"]*\bsheet\b[^"]*"[^>]*>', raw))
assert len(sheet_open) == len(sheets), (len(sheet_open), len(sheets))
for idx, key, *_ in sorted(TARGETS, reverse=True):
    m = sheet_open[idx]
    tag = m.group(0)
    if 'data-audio-key=' in tag:
        continue
    new_tag = tag[:-1] + f' data-audio-key="{key}">'
    raw = raw[:m.start()] + new_tag + raw[m.end():]

open(INDEX, 'w', encoding='utf-8').write(raw)

# ---- playlist.json ----
manifest = {
    'version': 1,
    'base': 'audio/',
    'voice': {
        'lang': 'yue-HK',
        'gender': 'female',
        'label': '廣東話女聲',
        'engineVoice': '',
        'note': '所有預製音頻一律使用廣東話女聲（Cantonese female, yue-HK / zh-HK）；禁止男聲、禁止普通話/國語、禁止任何 Web Speech TTS fallback。'
    },
    'generatedAt': '2026-12-30',
    'status': 'architecture-only; no audio files yet; src intentionally empty',
    'pages': pages
}
with open(os.path.join(AUDIO, 'playlist.json'), 'w', encoding='utf-8') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

# ---- 可內嵌 JS ----
js = 'window.FTJ_AUDIO_MANIFEST = ' + json.dumps(manifest, ensure_ascii=False, indent=2) + ';\n'
with open('/home/user/Doubao/chats/38426554786473474/deepen-work/audio-manifest-embedded.js', 'w', encoding='utf-8') as f:
    f.write(js)

total = sum(len(t) for p in pages.values() for t in p['tracks'])
print('injected keys for', [t[1] for t in TARGETS])
for k, tr in pages.items():
    print(k, len(tr['tracks']), 'segments,', sum(x['chars'] for x in tr['tracks']), 'chars')
print('total segments', total)
