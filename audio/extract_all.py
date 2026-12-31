#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抽取全書各頁可見正文、切段、建立 playlist 頁面，並產生帶 sheetIndex 映射的內嵌清單。

- 只在 audio/ 內建檔；index.html 只改「內嵌清單」區塊（window.FTJ_AUDIO_MANIFEST … </script>），
  其餘位元組保持不變。
- 既有 ch6 / day01 的音頻與清單條目原樣保留（不重切、不覆寫 src）。
- 新頁面鍵：intro、ch1…ch12、day01…day07（day01 已存在）。
- 分頁 → 鍵的對應寫在 MANIFEST.index（播放器原生支援），因此無需在 <section> 加屬性。
"""
import json, os, re, sys
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
AUDIO = os.path.join(ROOT, 'audio')
TEXTDIR = os.path.join(AUDIO, 'text')
PLAYLIST = os.path.join(AUDIO, 'playlist.json')
MANIFEST_JS = os.path.join(AUDIO, 'manifest-embedded.js')
os.makedirs(TEXTDIR, exist_ok=True)

MAXC = 1200       # 單段上限（不計空白字元）
MINC = 300        # 切分後碎段下限，低於此併回前段

# （sheet index, key, 頁面標題, article selector）
PAGES = [
    (2,  'intro', '導讀：十二種科技，其實是一條鏈', 'article.outlook-card'),
    (3,  'day01', '2026-12-24 創刊號（DAY 01）', 'article.news-card:not(.video-card)'),
    (4,  'day02', '2026-12-25（DAY 02）', 'article.news-card:not(.video-card)'),
    (5,  'day03', '2026-12-26（DAY 03）', 'article.news-card:not(.video-card)'),
    (6,  'day04', '2026-12-27（DAY 04）', 'article.news-card:not(.video-card)'),
    (7,  'day05', '2026-12-28（DAY 05）', 'article.news-card:not(.video-card)'),
    (8,  'day06', '2026-12-29（DAY 06）', 'article.news-card:not(.video-card)'),
    (9,  'day07', '2026-12-30（DAY 07）', 'article.news-card:not(.video-card)'),
    (10, 'ch1',  '第一章　本週總覽', 'article.topic-article'),
    (11, 'ch2',  '第二章　AI 模型與智能體', 'article.topic-article'),
    (12, 'ch3',  '第三章　半導體與芯片設計', 'article.topic-article'),
    (13, 'ch4',  '第四章　機器人與物理 AI', 'article.topic-article'),
    (14, 'ch5',  '第五章　量子計算與糾錯', 'article.topic-article'),
    (15, 'ch6',  '第六章　能源與電力系統', 'article.topic-article'),
    (16, 'ch7',  '第七章　自動駕駛與智能交通', 'article.topic-article'),
    (17, 'ch8',  '第八章　腦機接口與精準醫療', 'article.topic-article'),
    (18, 'ch9',  '第九章　太空科技與商業航天', 'article.topic-article'),
    (19, 'ch10', '第十章　網絡安全與可信 AI', 'article.topic-article'),
    (20, 'ch11', '第十一章　新材料與先進製造', 'article.topic-article'),
    (21, 'ch12', '第十二章　生物科技與生命科學', 'article.topic-article'),
]

VOICE = {
    'lang': 'yue-HK', 'gender': 'female', 'label': '廣東話女聲（HiuMaan）',
    'engineVoice': 'zh-HK-HiuMaanNeural', 'provider': 'edge-tts', 'rate': '-5%',
    'note': ('所有預製音頻一律使用廣東話女聲（Cantonese female, yue-HK / zh-HK），'
             '統一使用 edge-tts zh-HK-HiuMaanNeural；禁止男聲、禁止普通話/國語、'
             '禁止任何 Web Speech TTS fallback。音頻由 edge-tts（Microsoft Edge 線上端點）合成，僅供個人非商業使用。')
}
TRACK_VOICE = '廣東話女聲（HiuMaan）'


def clean_text(el):
    for tag in el.find_all(['script', 'style', 'img', 'svg', 'iframe', 'source',
                            'noscript', 'button', 'input', 'select', 'textarea',
                            'h1', 'h2', 'h3', 'figcaption']):
        tag.decompose()
    for sel in ['.toolbar', '.search-panel', '.audio-panel', '.olbar', '.footer',
                '[aria-hidden="true"]', '.tag', '.article-kicker', '.section-label',
                '.news-meta', '.card-foot', '.source-line']:
        for x in el.select(sel):
            x.decompose()
    lines = []
    for ln in el.get_text('\n').splitlines():
        ln = re.sub(r'[ \t\u3000]+', ' ', ln).strip()
        if ln:
            lines.append(ln)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)).strip()


SENT = re.compile(r'(?<=[。！？；…!?])|(?<=\n)')


def split_chunks(body):
    """按句切段，每段 <= MAXC 個非空白字元；碎段併回前段。"""
    n = len(re.sub(r'\s+', '', body))
    if n <= MAXC:
        return [body]
    parts, cur = [], ''
    for s in SENT.split(body):
        if not s:
            continue
        if len(re.sub(r'\s+', '', cur + s)) > MAXC and cur:
            parts.append(cur)
            cur = s
        else:
            cur += s
    if cur:
        parts.append(cur)
    # 併回過碎段
    merged = []
    for p in parts:
        if merged and len(re.sub(r'\s+', '', p)) < MINC:
            merged[-1] += p
        else:
            merged.append(p)
    return merged


def build():
    raw = open(INDEX, encoding='utf-8').read()
    soup = BeautifulSoup(raw, 'html.parser')
    sheets = soup.select('section.sheet')
    old = json.load(open(PLAYLIST, encoding='utf-8'))
    pages = old.get('pages', {})
    index_map = {'2': 'intro', '3': 'day01'}

    added, total_new_segs, total_new_chars = [], 0, 0
    for si, key, ptitle, sel in PAGES:
        index_map[str(si)] = key
        if key in pages and pages[key].get('tracks') and all(
                t.get('src') for t in pages[key]['tracks']):
            continue  # 已完成頁面（ch6/day01）原樣保留
        sh = sheets[si]
        arts = sh.select(sel)
        tracks = []
        for i, a in enumerate(arts, 1):
            h = a.find('h3') or a.find('h2')
            title = re.sub(r'\s+', ' ', h.get_text(' ', strip=True)) if h else f'{ptitle} 第 {i} 段'
            body = clean_text(a)
            if not body.strip():
                continue
            chunks = split_chunks(body)
            for j, ch in enumerate(chunks, 1):
                skey = f'{key}-{len(tracks)+1:02d}'
                tt = title if len(chunks) == 1 else f'{title}（第 {j}/{len(chunks)} 部分）'
                with open(os.path.join(TEXTDIR, skey + '.txt'), 'w', encoding='utf-8') as f:
                    f.write(f'{tt}\n\n{ch}\n')
                chars = len(re.sub(r'\s+', '', ch))
                tracks.append({
                    'key': skey, 'title': tt, 'src': '',
                    'plannedSrc': f'{key}/{skey}.mp3',
                    'textFile': f'text/{skey}.txt', 'chars': chars,
                    'status': 'pending', 'voice': TRACK_VOICE,
                    'engineVoice': 'zh-HK-HiuMaanNeural',
                })
        pages[key] = {'title': ptitle, 'sheetIndex': si, 'tracks': tracks}
        added.append(key)
        total_new_segs += len(tracks)
        total_new_chars += sum(t['chars'] for t in tracks)

        # 紀錄略過的 YouTube 影片卡
        if key.startswith('day'):
            skip = [ (x.find('h3').get_text(' ', strip=True) if x.find('h3') else '(YouTube 影片卡)')
                     for x in sh.select('article.news-card.video-card') ]
            if skip:
                pages[key]['skippedVideoCards'] = skip

    order = ['intro', 'day01', 'day02', 'day03', 'day04', 'day05', 'day06', 'day07',
             'ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7', 'ch8', 'ch9', 'ch10', 'ch11', 'ch12']
    manifest = {
        'version': 2, 'base': 'audio/', 'voice': VOICE,
        'generatedAt': '2026-12-31',
        'sheetIndex': index_map,
        'pages': {k: pages[k] for k in order if k in pages},
    }
    json.dump(manifest, open(PLAYLIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    js = ('window.FTJ_AUDIO_MANIFEST = ' + json.dumps(manifest, ensure_ascii=False, indent=2) + ';\n'
          '(function(m){m.index={};var map=' + json.dumps(index_map, ensure_ascii=False) + ';'
          'Object.keys(map).forEach(function(i){if(m.pages[map[i]])m.index[i]=m.pages[map[i]];});'
          '})(window.FTJ_AUDIO_MANIFEST);\n')
    open(MANIFEST_JS, 'w', encoding='utf-8').write(js)

    new, n = re.subn(r'window\.FTJ_AUDIO_MANIFEST = [\s\S]*?;\s*</script>', js + '</script>', raw, count=1)
    assert n == 1, f'manifest patch failed: {n}'
    open(INDEX, 'w', encoding='utf-8').write(new)

    tot = sum(len(p['tracks']) for p in manifest['pages'].values())
    print('新增頁面:', added, '| 本次新增段數:', total_new_segs, '| 新增字數:', total_new_chars)
    for k in order:
        if k in manifest['pages']:
            p = manifest['pages'][k]
            print(f"  {k:6} {len(p['tracks']):3d} 段 {sum(t['chars'] for t in p['tracks']):6d} 字")
    print('全書段數:', tot)


def finalize():
    """只重建內嵌清單（含 sheetIndex IIFE），不重抽取、不改任何 src/status。"""
    raw = open(INDEX, encoding='utf-8').read()
    d = json.load(open(PLAYLIST, encoding='utf-8'))
    index_map = {str(si): key for si, key, *_ in PAGES}
    d['sheetIndex'] = index_map
    order = ['intro', 'day01', 'day02', 'day03', 'day04', 'day05', 'day06', 'day07',
             'ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7', 'ch8', 'ch9', 'ch10', 'ch11', 'ch12']
    d['pages'] = {k: d['pages'][k] for k in order if k in d['pages']}
    d['version'] = 2
    d['voice'] = VOICE
    json.dump(d, open(PLAYLIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    js = ('window.FTJ_AUDIO_MANIFEST = ' + json.dumps(d, ensure_ascii=False, indent=2) + ';\n'
          '(function(m){m.index={};var map=' + json.dumps(index_map, ensure_ascii=False) + ';'
          'Object.keys(map).forEach(function(i){if(m.pages[map[i]])m.index[i]=m.pages[map[i]];});'
          '})(window.FTJ_AUDIO_MANIFEST);\n')
    open(MANIFEST_JS, 'w', encoding='utf-8').write(js)
    new, n = re.subn(r'window\.FTJ_AUDIO_MANIFEST = [\s\S]*?;\s*</script>', js + '</script>', raw, count=1)
    assert n == 1, n
    open(INDEX, 'w', encoding='utf-8').write(new)
    tot = sum(len(p['tracks']) for p in d['pages'].values())
    rd = sum(1 for p in d['pages'].values() for t in p['tracks'] if t['src'])
    print(f'finalize ok：{tot} 段，ready {rd}')


if __name__ == '__main__':
    if '--finalize' in sys.argv:
        finalize()
    else:
        build()
