#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""並發批量生成：一次 stream 同時寫 MP3 + audio/words/<key>.json（edge-tts WordBoundary）。

- 已有 words JSON（且非空）的段自動跳過，可安全重跑／續跑
- 併發 N 路（預設 6），單段失敗自動重試一次
- 逐段寫入 playlist（src/status/voice/engineVoice/wordsFile/words），最後落盤
用法： python3 audio/gen_all_words.py [--workers 6]
"""
import argparse, asyncio, json, os, re, subprocess, sys, time
import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, 'audio')
WORDS = os.path.join(AUDIO, 'words')
PLAYLIST = os.path.join(AUDIO, 'playlist.json')
VOICE = 'zh-HK-HiuMaanNeural'
RATE = '-5%'
NONSPOKEN = set(' \t\r\n\u3000。，、；：！？…—–「」『』（）〔〕《》〈〉“”‘’"\'.!?;:,()[]<>~/\\|·・－\u200b\ufeff')


def norm(s):
    return ''.join(c for c in s if c not in NONSPOKEN)


async def synth(text, mp3, wj):
    com = edge_tts.Communicate(text, VOICE, rate=RATE, boundary='WordBoundary')
    words = []
    with open(mp3, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append({'t': round(ch['offset'] / 1e7, 3),
                              'd': round(ch['duration'] / 1e7, 3),
                              'text': ch['text']})
    with open(wj, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False)
    return words


def check(text, words):
    t = norm(text); cur = 0; matched = 0; miss = 0; empty = 0
    for w in words:
        wt = norm(w['text'])
        if not wt:
            empty += 1; continue
        at = t.find(wt, cur)
        if at < 0:
            miss += 1; continue
        matched += len(wt); cur = at + len(wt)
    cov = matched / len(t) * 100 if t else 0
    spoken = len(words) - empty
    return round(cov, 1), miss, spoken, empty


async def main(workers):
    ap_args = sys.argv[1:]
    d = json.load(open(PLAYLIST, encoding='utf-8'))
    jobs = []
    for pk, page in d['pages'].items():
        for tr in page['tracks']:
            key = tr['key']
            mp3 = os.path.join(AUDIO, pk, key + '.mp3')
            wj = os.path.join(WORDS, key + '.json')
            text = open(os.path.join(AUDIO, tr['textFile']), encoding='utf-8').read().strip()
            done = os.path.exists(wj) and os.path.getsize(wj) > 10 and os.path.exists(mp3) \
                and os.path.getsize(mp3) > 10000
            jobs.append({'pk': pk, 'tr': tr, 'mp3': mp3, 'wj': wj, 'text': text, 'done': done})
    todo = [j for j in jobs if not j['done']]
    print(f'總段數 {len(jobs)}｜已完成 {len(jobs)-len(todo)}｜待生成 {len(todo)}', flush=True)
    sem = asyncio.Semaphore(workers)
    lock = asyncio.Lock()
    stats = {'ok': 0, 'fail': []}
    t0 = time.time()

    async def run(j):
        async with sem:
            key = j['tr']['key']
            for attempt in (1, 2):
                try:
                    words = await synth(j['text'], j['mp3'], j['wj'])
                    cov, miss, spoken, empty = check(j['text'], words)
                    async with lock:
                        tr = j['tr']
                        tr['src'] = f"{j['pk']}/{key}.mp3"
                        tr['status'] = 'ready'
                        tr['voice'] = '廣東話女聲（HiuMaan）'
                        tr['engineVoice'] = VOICE
                        tr['wordsFile'] = f'words/{key}.json'
                        tr['words'] = len(words)
                        stats['ok'] += 1
                        n = stats['ok']
                        print(f"[{n}/{len(todo)}] {key} 詞{len(words)} 空{empty} 覆蓋{cov}% 未定位{miss} "
                              f"{(time.time()-t0)/n:.1f}s/段 已用{(time.time()-t0)/60:.1f}min", flush=True)
                    return
                except Exception as e:
                    if attempt == 2:
                        async with lock:
                            stats['fail'].append((key, str(e)[:120]))
                        print(f'FAIL {key}: {e}', flush=True)
                    else:
                        await asyncio.sleep(3)

    await asyncio.gather(*[run(j) for j in todo])

    d['voice']['engineVoice'] = VOICE
    d['voice']['rate'] = RATE
    d['voice']['words'] = ('audio/words/<key>.json：edge-tts WordBoundary（offset/duration 100ns→秒），'
                           '與 MP3 同一次合成')
    json.dump(d, open(PLAYLIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f"\n完成 {stats['ok']}／待生成 {len(todo)}，失敗 {len(stats['fail'])}，"
          f"耗時 {(time.time()-t0)/60:.1f} 分鐘", flush=True)
    for f in stats['fail']:
        print('  失敗:', f, flush=True)
    return 0 if not stats['fail'] else 1


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=6)
    a = ap.parse_args()
    sys.exit(asyncio.run(main(a.workers)))
