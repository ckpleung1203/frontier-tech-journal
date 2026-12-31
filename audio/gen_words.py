#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用 edge-tts 一次生成「音檔 + 逐詞時間軸」。

- 同一次合成同時輸出 MP3 與 audio/words/<key>.json（[{t,d,text}]，t/d 單位秒）
- boundary='WordBoundary'（edge-tts 7.4.3 支援），對粵語 zh-HK 實測會回逐詞邊界，
  不必用字數比例插值。
- 只生成指定頁（--page）。

用法：
  python3 audio/gen_words.py --page ch2
  python3 audio/gen_words.py --page day01 --voice zh-HK-HiuMaanNeural --rate=-5%
"""
import argparse, asyncio, json, os, re, sys
import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, 'audio')
WORDS = os.path.join(AUDIO, 'words')
PLAYLIST = os.path.join(AUDIO, 'playlist.json')
os.makedirs(WORDS, exist_ok=True)

# 不發音的字符（空白與標點）：不計入朗讀覆蓋率
NONSPOKEN = set(' \t\r\n\u3000。，、；：！？…—–「」『』（）〔〕《》〈〉“”‘’"\'.!?;:,()[]<>~/\\|·・－　')


def norm(s):
    """只保留會發音的字元（去掉空白與標點）。"""
    return ''.join(c for c in s if c not in NONSPOKEN)


async def synth(text, mp3_path, words_path, voice, rate):
    com = edge_tts.Communicate(text, voice, rate=rate, boundary='WordBoundary')
    words = []
    with open(mp3_path, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append({
                    't': round(ch['offset'] / 1e7, 3),
                    'd': round(ch['duration'] / 1e7, 3),
                    'text': ch['text'],
                })
    with open(words_path, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False)
    return words


def align(text, words):
    """序向定位每個詞：回傳 (覆蓋字數, 需發音字數, 未定位詞, 最大跳過字數, 首詞時間, 末詞結束)。"""
    t = norm(text)
    cur = 0
    matched = 0
    miss = []
    maxgap = 0
    for w in words:
        wt = norm(w['text'])
        if not wt:
            continue
        i = t.find(wt, cur)
        if i < 0:
            miss.append(w['text'])
            continue
        maxgap = max(maxgap, i - cur)
        matched += len(wt)
        cur = i + len(wt)
    tail = len(t) - cur
    t0 = words[0]['t'] if words else 0
    t1 = (words[-1]['t'] + words[-1]['d']) if words else 0
    return matched, len(t), miss, maxgap, tail, t0, t1


def dur_of(path):
    import subprocess
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--page', required=True)
    ap.add_argument('--voice', default='zh-HK-HiuMaanNeural')
    ap.add_argument('--rate', default='-5%')
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()

    d = json.load(open(PLAYLIST, encoding='utf-8'))
    page = d['pages'][args.page]
    outdir = os.path.join(AUDIO, args.page)
    os.makedirs(outdir, exist_ok=True)
    report = []
    for tr in page['tracks']:
        key = tr['key']
        text = open(os.path.join(AUDIO, tr['textFile']), encoding='utf-8').read().strip()
        mp3 = os.path.join(outdir, key + '.mp3')
        wj = os.path.join(WORDS, key + '.json')
        if os.path.exists(mp3) and os.path.exists(wj) and not args.force:
            print(f'跳過（已有時間軸）{key}', flush=True)
            words = json.load(open(wj, encoding='utf-8'))
        else:
            print(f'生成 {key} …', flush=True)
            words = asyncio.run(synth(text, mp3, wj, args.voice, args.rate))
        matched, total, miss, maxgap, tail, t0, t1 = align(text, words)
        tr['src'] = f'{args.page}/{key}.mp3'
        tr['status'] = 'ready'
        tr['voice'] = '廣東話女聲（HiuMaan）'
        tr['engineVoice'] = args.voice
        tr['wordsFile'] = f'words/{key}.json'
        tr['words'] = len(words)
        report.append(dict(key=key, n=len(words), total=total, matched=matched,
                           cov=round(matched / total * 100, 1) if total else 0,
                           miss=miss[:5], maxgap=maxgap, tail=tail,
                           audio=round(dur_of(mp3), 1), t1=round(t1, 1),
                           bytes=os.path.getsize(mp3)))

    d['voice']['engineVoice'] = args.voice
    d['voice']['rate'] = args.rate
    d['voice']['words'] = 'audio/words/<key>.json：edge-tts WordBoundary（offset/duration 100ns→秒），與音檔同一次合成'
    json.dump(d, open(PLAYLIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    print(f"\n{'段':9}{'詞數':>5}{'需發音':>6}{'已定位':>6}{'覆蓋%':>6}{'最大跳過':>7}{'尾餘':>5}{'音檔s':>7}{'末詞s':>7}{'bytes':>8}  未定位")
    for r in report:
        print(f"{r['key']:9}{r['n']:>5}{r['total']:>6}{r['matched']:>6}{r['cov']:>6}{r['maxgap']:>7}{r['tail']:>5}{r['audio']:>7}{r['t1']:>7}{r['bytes']:>8}  {r['miss']}")
    bad = [r['key'] for r in report if r['miss'] or r['cov'] < 99.0]
    print('\nFAIL' if bad else '\nALL-OK', bad)


if __name__ == '__main__':
    main()
