"""Bridge Claude Code di laptop (opt-in). Container Mastra tidak punya login Claude,
jadi ia memanggil bridge ini lewat host.docker.internal:4113 dengan token.
Claude Code dijalankan sebagai MESIN TEKS: tanpa tool bawaan, tanpa MCP, tanpa
sesi tersimpan, di folder kosong. Yang menjalankan tool adalah Mastra.

Jalankan: python mastra-test/scripts/claude_bridge.py [--model haiku] [--minutes 120]
Ctrl+C menghentikan akses. Token dibuat di .env lokal (diabaikan Git); buat ulang
container Mastra setelah token pertama dibuat. Hanya untuk pemakaian pribadi
pemilik langganan.
"""
import argparse
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
MODELS = {'haiku', 'sonnet', 'opus'}
MAX_BODY = 256 * 1024


def token_from_env():
    path = ROOT / '.env'
    content = path.read_text(encoding='utf-8-sig') if path.exists() else ''
    for line in content.splitlines():
        if line.startswith('AI_HUB_CLAUDE_TOKEN='):
            token = line.split('=', 1)[1].strip().strip('"\'')
            if len(token) < 32:
                raise ValueError('AI_HUB_CLAUDE_TOKEN harus minimal 32 karakter.')
            return token
    token = secrets.token_urlsafe(32)
    with path.open('a', encoding='utf-8') as stream:
        stream.write('\nAI_HUB_CLAUDE_TOKEN=' + token + '\n')
    return token


def run_claude(system, prompt, model, workdir, schema=None):
    claude = shutil.which('claude')
    if not claude:
        raise RuntimeError('claude tidak ditemukan di PATH')
    # System prompt lewat berkas, bukan argumen: karakter seperti < > " pada argumen
    # dapat rusak di Windows (claude bisa berupa shim .cmd) dan batas panjang argumen kecil.
    prompt_file = Path(workdir) / ('system-' + secrets.token_hex(4) + '.txt')
    prompt_file.write_text(system, encoding='utf-8')
    cmd = [claude, '-p', '--output-format', 'json', '--tools', '', '--no-session-persistence',
           '--disable-slash-commands', '--strict-mcp-config', '--setting-sources', '',
           '--system-prompt-file', str(prompt_file), '--model', model]
    if schema is not None:
        cmd += ['--json-schema', json.dumps(schema)]
    try:
        done = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding='utf-8',
                              timeout=110, cwd=workdir, creationflags=0x08000000)
    finally:
        prompt_file.unlink(missing_ok=True)
    if done.returncode != 0:
        raise RuntimeError('claude gagal')
    data = json.loads(done.stdout)
    if schema is not None and isinstance(data.get('structured_output'), dict):
        return json.dumps(data['structured_output'], ensure_ascii=False)
    if data.get('is_error') or not isinstance(data.get('result'), str):
        raise RuntimeError('claude tidak mengembalikan teks')
    return data['result']


def make_handler(token, expires, default_model, workdir):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):  # isi percakapan tidak boleh masuk log
            pass

        def reply(self, status, data):
            encoded = json.dumps(data).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_POST(self):
            supplied = self.headers.get('Authorization', '').encode('utf-8')
            if self.headers.get('Origin') or not hmac.compare_digest(supplied, ('Bearer ' + token).encode('utf-8')) \
                    or time.monotonic() > expires:
                return self.reply(403, {'error': 'Access denied'})
            if self.path != '/generate':
                return self.reply(404, {'error': 'Not found'})
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= MAX_BODY:
                    return self.reply(413, {'error': 'Invalid size'})
                body = json.loads(self.rfile.read(size))
                system, prompt = body.get('system'), body.get('prompt')
                if not isinstance(system, str) or not isinstance(prompt, str) or not prompt.strip():
                    raise ValueError()
                model = body.get('model', default_model)
                if model not in MODELS:
                    raise ValueError()
                schema = body.get('schema')
                if schema is not None and not isinstance(schema, dict):
                    raise ValueError()
                self.reply(200, {'text': run_claude(system, prompt, model, workdir, schema)})
            except subprocess.TimeoutExpired:
                self.reply(504, {'error': 'Claude terlalu lama merespons'})
            except Exception:
                self.reply(400, {'error': 'Generate failed'})
    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', default='haiku', choices=sorted(MODELS))
    parser.add_argument('--minutes', type=int, default=120)
    args = parser.parse_args()
    if not 1 <= args.minutes <= 480:
        parser.error('--minutes must be 1..480')
    token = token_from_env()
    expires = time.monotonic() + args.minutes * 60
    with tempfile.TemporaryDirectory(prefix='aihub-claude-') as workdir:
        server = ThreadingHTTPServer(('127.0.0.1', 4113), make_handler(token, expires, args.model, workdir))
        server.timeout = 1
        print(f'Claude bridge aktif {args.minutes} menit, model {args.model}. Ctrl+C untuk berhenti.', flush=True)
        try:
            while time.monotonic() < expires:
                server.handle_request()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()


if __name__ == '__main__':
    main()
