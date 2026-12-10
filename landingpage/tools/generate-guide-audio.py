"""Build public narration assets once; never expose a Gemini key in the browser.

Usage: GEMINI_API_KEY in the environment, then python this-file.py [--only top].
Requires ffmpeg for compact MP3 assets. Existing matching audio is reused.
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'public/guide/narration.json'
MODEL = 'gemini-3.8-flash-tts'
VOICE = 'Puck'
STYLE = (
    'Speak in natural everyday Indonesian, with a warm, friendly young adult male voice. '
    'Be a patient website guide speaking to one person, not an announcer. '
    'Clear articulation, relaxed conversational pace, gentle pauses between sentences. '
    'No exaggerated excitement, no singing, no sound effects. '
    'Pronounce NAWALA as na-wa-la, AI as a-i, APK as a-pe-ka. '
    'Read only the supplied Indonesian transcript, with no added words.'
)


def generate(text, key):
    body = {
        'model': MODEL,
        'input': [{'type': 'user_input', 'content': [{
            'type': 'text', 'text': text,
            'annotations': [{'type': 'speech_metadata', 'style': STYLE}],
        }]}],
        'response_format': {'type': 'audio', 'mime_type': 'audio/wav'},
        'generation_config': {'speech_config': [{'voice': VOICE}]},
    }
    request = urllib.request.Request(
        'https://generativelanguage.googleapis.com/v1beta/interactions',
        data=json.dumps(body).encode(),
        headers={'Content-Type': 'application/json', 'x-goog-api-key': key},
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=150) as response:
                result = json.load(response)
            break
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            print(f'Transient Google HTTP {error.code}; retrying.', flush=True)
            time.sleep(2 ** (attempt + 1))
    blocks = [part for step in result.get('steps', [])
              if step.get('type') == 'model_output'
              for part in step.get('content', []) if part.get('type') == 'audio']
    if not blocks and result.get('output_audio'):
        blocks = [result['output_audio']]
    if not blocks:
        raise ValueError('Gemini returned no audio block')
    data = base64.b64decode(blocks[-1]['data'], validate=True)
    if data[:4] != b'RIFF' or len(data) < 10000:
        raise ValueError('Expected nonempty WAV audio from Gemini')
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--only', default=None)
    args = parser.parse_args()
    key = os.environ.get('GEMINI_API_KEY')
    if not key:
        raise ValueError('Set GEMINI_API_KEY in the process environment')
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        raise ValueError('ffmpeg is required for MP3 compression')
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    output = ROOT / 'public/guide/audio'
    output.mkdir(exist_ok=True)
    for section in manifest['sections']:
        if args.only and section['id'] != args.only:
            continue
        digest = hashlib.sha256((MODEL + VOICE + STYLE + section['text']).encode()).hexdigest()[:12]
        filename = f"{section['id']}-{digest}.mp3"
        target = output / filename
        if not target.exists():
            wav = generate(section['text'], key)
            with tempfile.TemporaryDirectory(prefix='nawala-tts-') as temporary:
                source = Path(temporary) / 'voice.wav'
                encoded = Path(temporary) / 'voice.mp3'
                source.write_bytes(wav)
                subprocess.run([
                    ffmpeg, '-loglevel', 'error', '-y', '-i', str(source),
                    '-map_metadata', '-1', '-ac', '1', '-ar', '24000',
                    '-af', 'volume=0.9',
                    '-codec:a', 'libmp3lame', '-b:a', '64k', str(encoded),
                ], check=True, capture_output=True)
                if encoded.stat().st_size < 5000:
                    raise ValueError('Encoded audio is empty')
                shutil.copyfile(encoded, target)
        section['audio'] = f'guide/audio/{filename}'
        section['sourceHash'] = digest
        manifest['voice'] = {'provider': 'Gemini', 'model': MODEL, 'voice': VOICE,
                             'generatedAt': datetime.datetime.now(datetime.timezone.utc).isoformat()}
        temporary_manifest = MANIFEST.with_suffix('.tmp')
        temporary_manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        temporary_manifest.replace(MANIFEST)
        print(f"Ready: {section['id']} ({target.stat().st_size // 1024} KB)", flush=True)


if __name__ == '__main__':
    try:
        main()
    except urllib.error.HTTPError as error:
        # Do not print response bodies, request headers, or credentials.
        print(f'Google TTS HTTP {error.code}; no key or response content logged.', file=sys.stderr)
        sys.exit(1)
    except Exception as error:
        print(f'Generation failed: {type(error).__name__}; no credentials logged.', file=sys.stderr)
        sys.exit(1)
