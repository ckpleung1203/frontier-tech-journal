#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
為 Frontier Tech Journal 分段生成廣東話女聲音頻，並更新 playlist.json 與 index.html 內嵌清單。

重要授權說明
------------
* --provider edge（預設）使用 edge-tts，它呼叫 Microsoft Edge 瀏覽器的未公開 TTS 端點，
  並非微軟對外授權的 Azure AI Speech 服務。微軟服務條款未明確授予「自動化抓取 + 公開網站分發」
  的權利，且端點可能隨時變更或封鎖。**僅建議在你已確認可接受該風險、或用於個人/非商業用途時使用。**
  若要對外公開部署並分發，建議改用 --provider azure（需 Azure Speech key，語音如 zh-HK-HiuMaanNeural）。
* 本腳本不會使用普通話、國語或任何 Web Speech TTS fallback；所有語音固定為粵語女聲。
* 生成的音頻僅在你確認授權後才應 commit / push 到公開 GitHub Pages。

用法
----
# 1) 先安裝依賴
python3 -m pip install --user edge-tts

# 2) 用 edge-tts 生成（需明確接受非授權端點風險）
python3 audio/generate_tts.py --provider edge --accept-edge-terms

# 只生成某一頁（例如 ch6）
python3 audio/generate_tts.py --provider edge --accept-edge-terms --page ch6

# 3) 合規路徑：Azure AI Speech（設定環境變數）
export AZURE_SPEECH_KEY=xxxx
export AZURE_SPEECH_REGION=hk
python3 audio/generate_tts.py --provider azure --voice zh-HK-HiuMaanNeural

# 4) 生成後，腳本會更新 audio/playlist.json、audio/manifest-embedded.js，
#    並把內嵌清單寫回 index.html；確認無誤後再 git commit/push。
"""
import argparse, json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, 'audio')
PLAYLIST = os.path.join(AUDIO, 'playlist.json')
INDEX = os.path.join(ROOT, 'index.html')
MANIFEST_JS = os.path.join(AUDIO, 'manifest-embedded.js')

def run_edge(text_path, out_mp3, voice, rate):
    cmd = ['python3', '-m', 'edge_tts', '--voice', voice, '--file', text_path,
           '--write-media', out_mp3]
    if rate:
        # 必須以 --rate=值 單一 token 傳入，否則負號開頭的值會被 argparse 當成選項
        cmd += [f'--rate={rate}']
    for attempt in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1000:
            return True
        time.sleep(2 + attempt * 2)
    sys.stderr.write(r.stderr[-800:] if r.stderr else 'edge-tts failed')
    return False

def run_azure(text_path, out_mp3, voice):
    try:
        import azure.cognitiveservices.speech as speechsdk
    except Exception:
        sys.exit('缺少 azure-cognitiveservices-speech：pip install azure-cognitiveservices-speech')
    key = os.environ.get('AZURE_SPEECH_KEY')
    region = os.environ.get('AZURE_SPEECH_REGION')
    if not key or not region:
        sys.exit('請設定 AZURE_SPEECH_KEY 與 AZURE_SPEECH_REGION')
    cfg = speechsdk.SpeechConfig(subscription=key, region=region)
    cfg.speech_synthesis_voice_name = voice
    cfg.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Audio16Khz320KbpsMp3)
    audio_cfg = speechsdk.AudioConfig(filename=out_mp3)
    synth = speechsdk.SpeechSynthesizer(speech_config=cfg, audio_config=audio_cfg)
    text = open(text_path, encoding='utf-8').read()
    res = synth.speak_text_async(text).get()
    if res.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        sys.exit('Azure 合成失敗：%s' % res.error_details)
    return os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1000

def patch_index_manifest(manifest):
    js = 'window.FTJ_AUDIO_MANIFEST = ' + json.dumps(manifest, ensure_ascii=False, indent=2) + ';'
    html = open(INDEX, encoding='utf-8').read()
    new_html, n = re.subn(
        r'window\.FTJ_AUDIO_MANIFEST = [\s\S]*?;\s*</script>',
        js + '\n</script>', html, count=1)
    if n != 1:
        print('警告：未能在 index.html 定位內嵌清單，請手動貼上 audio/manifest-embedded.js')
        return
    open(INDEX, 'w', encoding='utf-8').write(new_html)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--provider', choices=['edge', 'azure'], default='edge')
    ap.add_argument('--voice', default='zh-HK-HiuMaanNeural',
                    help='edge/azure 粵語女聲；edge 另可用 zh-HK-HiuGaaiNeural')
    ap.add_argument('--rate', default='-5%', help='edge-tts 語速，例如 -5%%')
    ap.add_argument('--page', default='', help='只處理指定頁 key（ch6 / day01）')
    ap.add_argument('--accept-edge-terms', action='store_true',
                    help='確認知悉 edge-tts 非微軟授權端點、公開分發風險自擔')
    args = ap.parse_args()

    if args.provider == 'edge' and not args.accept_edge_terms:
        sys.exit('edge-tts 為非授權端點。若你接受其條款與風險，請加 --accept-edge-terms；'
                 '對外公開分發建議改用 --provider azure。')

    manifest = json.load(open(PLAYLIST, encoding='utf-8'))
    done = 0
    for page_key, page in manifest['pages'].items():
        if args.page and page_key != args.page:
            continue
        prefix = page_key
        out_dir = os.path.join(AUDIO, prefix)
        os.makedirs(out_dir, exist_ok=True)
        for tr in page['tracks']:
            key = tr['key']
            text_path = os.path.join(AUDIO, tr.get('textFile', f'text/{key}.txt'))
            out_mp3 = os.path.join(out_dir, key + '.mp3')
            if not os.path.exists(text_path):
                print('跳過（缺文字檔）', key); continue
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1000:
                print('已存在，跳過', key); continue
            print('生成', key, '…', flush=True)
            ok = (run_edge(text_path, out_mp3, args.voice, args.rate)
                  if args.provider == 'edge'
                  else run_azure(text_path, out_mp3, args.voice))
            if not ok:
                print('失敗', key); continue
            rel = f'{prefix}/{key}.mp3'
            tr['src'] = rel
            tr['plannedSrc'] = rel
            tr['status'] = 'ready'
            tr['voice'] = args.voice
            done += 1

    json.dump(manifest, open(PLAYLIST, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    open(MANIFEST_JS, 'w', encoding='utf-8').write(
        'window.FTJ_AUDIO_MANIFEST = ' + json.dumps(manifest, ensure_ascii=False, indent=2) + ';\n')
    patch_index_manifest(manifest)
    print(f'完成 {done} 段。請檢查音頻與 index.html，確認後 git commit/push。')

if __name__ == '__main__':
    main()
