"""Amagi Connect: jembatan antara Amagi Code di browser dan komputer ini.

`amagi connect` menyalakan server kecil yang hanya mendengar di 127.0.0.1 (tidak bisa diakses dari jaringan).
Hanya situs Amagi yang diterima (dicek dari header Origin, yang tidak bisa dipalsukan browser). Pertama kali
situs itu menyambung, pengguna ditanya lewat dialog sistem "Izinkan Amagi ...?"; setelah diizinkan situs itu
mendapat kunci rahasia dan bisa:

- memilih folder lewat dialog sistem (folder yang dipilih = folder yang boleh diakses),
- membaca, menulis, dan menghapus file di folder itu (file rahasia seperti .env tidak pernah dibuka),
- menjalankan perintah dan proses latar (server dev) di folder itu.

Izin per perintah ditanyakan di halaman Code sebelum permintaan dikirim ke sini.
"""
import hashlib
import json
import os
import platform
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from config import VERSION, load_config, save_config

PORT = 21490
ALLOWED_ORIGINS = {
    'https://chat.astbyte.com',
    'http://localhost:5176',
    'http://localhost:5173',
    'http://127.0.0.1:5176',
}

MAX_FILES = 3000
MAX_FILE_BYTES = 400_000
MAX_BODY = 2_000_000

IGNORED_DIRS = {
    '.git', '.hg', '.svn', 'node_modules', 'bower_components', 'dist', 'build', 'out', 'target', 'vendor',
    '.next', '.nuxt', '.svelte-kit', '.angular', '.turbo', '.cache', '.parcel-cache', 'coverage',
    '__pycache__', '.venv', 'venv', '.mypy_cache', '.pytest_cache', '.gradle', '.idea', '.dart_tool', 'Pods',
    'DerivedData', '.ssh', '.aws', '.gnupg',
}
BINARY_RE = re.compile(r'\.(png|jpe?g|gif|webp|avif|bmp|ico|icns|tiff?|psd|ai|sketch|fig|mp3|wav|ogg|flac|m4a|mp4|mov|avi|'
                       r'webm|mkv|zip|gz|tgz|bz2|xz|7z|rar|jar|war|apk|aab|ipa|dmg|iso|exe|dll|so|dylib|bin|o|a|class|pyc|'
                       r'pdf|docx?|xlsx?|pptx?|woff2?|ttf|otf|eot|sqlite3?|db|mdb|wasm|map)$', re.IGNORECASE)
SECRET_RE = re.compile(r'^(\.env(\..+)?|\.npmrc|\.pypirc|\.netrc|\.htpasswd|id_(rsa|dsa|ecdsa|ed25519)(\.pub)?|'
                       r'credentials(\..+)?|secrets?\.(json|ya?ml|toml|ini|txt)|service[-_]?account.*\.json|'
                       r'.*\.(pem|key|p12|pfx|keystore|jks|ppk|asc))$', re.IGNORECASE)
SAFE_ENV_RE = re.compile(r'^\.env\.(example|sample|template|dist)$', re.IGNORECASE)

_LOCK = threading.Lock()
_DIALOG_LOCK = threading.Lock()


def is_secret(name):
    return bool(SECRET_RE.match(name)) and not SAFE_ENV_RE.match(name)


def device_name():
    return socket.gethostname().replace('.local', '')[:40] or 'komputer ini'


# ---------------------------------------------------------------- dialog sistem

def _osascript(script):
    result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=600)
    return result.returncode, result.stdout.strip()


def _quote_applescript(text):
    return '"' + str(text).replace('\\', '\\\\').replace('"', '\\"') + '"'


def ask_yes_no(title, message):
    """Dialog sistem Izinkan/Tolak. True bila pengguna mengizinkan."""
    with _DIALOG_LOCK:
        system = platform.system()
        try:
            if system == 'Darwin':
                code, out = _osascript(
                    f'display dialog {_quote_applescript(message)} with title {_quote_applescript(title)} '
                    f'buttons {{"Tolak", "Izinkan"}} default button "Izinkan" cancel button "Tolak" with icon caution')
                return code == 0 and 'Izinkan' in out
            if system == 'Windows':
                import ctypes
                # MB_YESNO | MB_ICONQUESTION | MB_TOPMOST | MB_SETFOREGROUND
                return ctypes.windll.user32.MessageBoxW(0, message, title, 0x04 | 0x20 | 0x40000 | 0x10000) == 6
            for tool in (['zenity', '--question', f'--title={title}', f'--text={message}', '--ok-label=Izinkan', '--cancel-label=Tolak'],
                         ['kdialog', '--title', title, '--yesno', message]):
                try:
                    return subprocess.run(tool, timeout=600).returncode == 0
                except FileNotFoundError:
                    continue
        except Exception:
            pass
        # tanpa dialog grafis: tanya di terminal tempat `amagi connect` dijalankan
        if sys.stdin and sys.stdin.isatty():
            print(f'\n  {title}\n  {message}')
            return input('  Izinkan? (y/n) ❯ ').strip().lower() in ('y', 'ya', 'yes')
        return False


def choose_folder():
    """Dialog sistem pemilih folder. Path absolut, atau None bila dibatalkan."""
    with _DIALOG_LOCK:
        system = platform.system()
        try:
            if system == 'Darwin':
                code, out = _osascript('POSIX path of (choose folder with prompt "Pilih folder proyek yang boleh dikerjakan Amagi")')
                return out.rstrip('/') or '/' if code == 0 and out else None
            if system == 'Windows':
                script = ('Add-Type -AssemblyName System.Windows.Forms; $d = New-Object System.Windows.Forms.FolderBrowserDialog; '
                          '$d.Description = "Pilih folder proyek yang boleh dikerjakan Amagi"; $d.ShowNewFolderButton = $true; '
                          'if ($d.ShowDialog((New-Object System.Windows.Forms.Form -Property @{TopMost=$true})) -eq "OK") { $d.SelectedPath }')
                out = subprocess.run(['powershell', '-NoProfile', '-STA', '-Command', script], capture_output=True, text=True, timeout=600).stdout.strip()
                return out or None
            for tool in (['zenity', '--file-selection', '--directory', '--title=Pilih folder proyek'],
                         ['kdialog', '--getexistingdirectory', os.path.expanduser('~')]):
                try:
                    result = subprocess.run(tool, capture_output=True, text=True, timeout=600)
                    return result.stdout.strip() or None if result.returncode == 0 else None
                except FileNotFoundError:
                    continue
        except Exception:
            pass
        if sys.stdin and sys.stdin.isatty():
            path = input('\n  Folder proyek (path lengkap) ❯ ').strip()
            return os.path.abspath(os.path.expanduser(path)) if path else None
        return None


# ---------------------------------------------------------------- izin yang tersimpan

def _digest(secret):
    return hashlib.sha256(secret.encode()).hexdigest()


def _state():
    config = load_config()
    return config, config.setdefault('connect', {'pairs': {}, 'roots': []})


def _remember_pair(secret, origin, email):
    with _LOCK:
        config, state = _state()
        state['pairs'][_digest(secret)] = {'origin': origin, 'email': email, 'created': int(time.time())}
        save_config(config)


def _paired(secret, origin):
    if not secret:
        return False
    _, state = _state()
    pair = state['pairs'].get(_digest(secret))
    return bool(pair) and pair.get('origin') == origin


def _allow_root(root):
    with _LOCK:
        config, state = _state()
        roots = [r for r in state['roots'] if r != root]
        state['roots'] = [root] + roots[:19]
        save_config(config)


def _allowed_roots():
    _, state = _state()
    return list(state['roots'])


def revoke_all():
    with _LOCK:
        config, state = _state()
        state['pairs'] = {}
        state['roots'] = []
        state.pop('relay', None)
        save_config(config)


# ---------------------------------------------------------------- berkas

class Refused(Exception):
    pass


def _root(value):
    root = os.path.realpath(str(value or ''))
    if not root or root not in [os.path.realpath(r) for r in _allowed_roots()]:
        raise Refused('Folder ini belum diizinkan. Pilih foldernya lagi dari Amagi Code.')
    if not os.path.isdir(root):
        raise Refused('Folder itu tidak ada lagi.')
    return root


def _inside(root, relative):
    relative = str(relative or '').replace('\\', '/').strip()
    parts = [p for p in relative.split('/') if p not in ('', '.')]
    if not parts or any(p == '..' for p in parts) or os.path.isabs(relative):
        raise Refused(f'Path tidak diizinkan: {relative}')
    if any(p in IGNORED_DIRS for p in parts[:-1]) or is_secret(parts[-1]):
        raise Refused(f'File rahasia atau folder terlarang: {relative}')
    full = os.path.realpath(os.path.join(root, *parts))
    if full != root and not full.startswith(root + os.sep):
        raise Refused(f'Path keluar dari folder proyek: {relative}')
    return full


def list_files(root):
    files, skipped, partial = [], 0, False
    for current, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS and not os.path.islink(os.path.join(current, d)))
        for name in sorted(names):
            full = os.path.join(current, name)
            rel = os.path.relpath(full, root).replace(os.sep, '/')
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            if is_secret(name) or BINARY_RE.search(name) or size > MAX_FILE_BYTES or os.path.islink(full):
                skipped += 1
                continue
            if len(files) >= MAX_FILES:
                partial = True
                break
            files.append({'path': rel, 'size': size})
        if partial:
            break
    return {'name': os.path.basename(root) or root, 'files': files, 'skipped': skipped, 'partial': partial}


def read_text(root, path):
    full = _inside(root, path)
    if not os.path.isfile(full):
        return None
    if os.path.getsize(full) > MAX_FILE_BYTES:
        raise Refused('File terlalu besar.')
    with open(full, 'rb') as handle:
        data = handle.read()
    if b'\0' in data:
        raise Refused('File ini bukan teks.')
    return data.decode('utf-8', errors='replace')


def write_text(root, path, content):
    full = _inside(root, path)
    if len(content.encode('utf-8')) > MAX_FILE_BYTES:
        raise Refused('Isinya terlalu besar.')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    temp = f'{full}.amagi-{secrets.token_hex(4)}'
    with open(temp, 'w', encoding='utf-8', newline='') as handle:
        handle.write(content)
    os.replace(temp, full)


def delete_file(root, path):
    full = _inside(root, path)
    if os.path.isfile(full):
        os.remove(full)


# ---------------------------------------------------------------- perintah

def _tools():
    import tools
    # izin per perintah sudah ditanyakan di halaman Code sebelum permintaannya dikirim ke sini
    tools.REMOTE_APPROVER = lambda *_args, **_kwargs: True
    return tools


def run_command(root, command, timeout):
    tools = _tools()
    try:
        timeout = max(5, min(int(timeout or 120), 600))
    except (TypeError, ValueError):
        timeout = 120
    return tools.execute_command(command, timeout=timeout, cwd=root)


def _plain(text):
    # petunjuk untuk agen CLI tidak berlaku di Amagi Code
    return re.sub(r'\n?Baca log dengan read_process.*$', '', str(text), flags=re.M)


def start_process(root, command, name):
    return _plain(_tools().start_process(command, name=name or None, cwd=root, wait=4))


def read_process(name):
    return _plain(_tools().read_process(name or None, lines=60))


def stop_process(name):
    return _tools().stop_process(name or None)


def git_info(root):
    try:
        branch = subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=root, capture_output=True, text=True, timeout=5)
        if branch.returncode != 0:
            return None
        status = subprocess.run(['git', 'status', '--porcelain'], cwd=root, capture_output=True, text=True, timeout=10)
        return {'branch': branch.stdout.strip(), 'changed': len([l for l in status.stdout.splitlines() if l.strip()])}
    except Exception:
        return None


# ---------------------------------------------------------------- PATH seperti di terminal

def _extra_dirs():
    home = os.path.expanduser('~')
    dirs = ['/opt/homebrew/bin', '/opt/homebrew/sbin', '/usr/local/bin', '/usr/local/sbin',
            os.path.join(home, '.volta', 'bin'), os.path.join(home, '.bun', 'bin'), os.path.join(home, '.cargo', 'bin'),
            os.path.join(home, 'go', 'bin'), os.path.join(home, '.local', 'bin'), os.path.join(home, '.deno', 'bin'),
            os.path.join(home, 'Library', 'pnpm'), os.path.join(home, '.pyenv', 'shims')]
    nvm = os.path.join(home, '.nvm', 'versions', 'node')
    if os.path.isdir(nvm):
        versions = sorted(os.listdir(nvm), key=lambda v: [int(x) if x.isdigit() else 0 for x in v.lstrip('v').split('.')], reverse=True)
        dirs[:0] = [os.path.join(nvm, v, 'bin') for v in versions[:1]]
    return [d for d in dirs if os.path.isdir(d)]


def use_login_path():
    """Aplikasi yang dibuka dari Finder atau saat login hanya mendapat PATH minimal (/usr/bin:/bin), sehingga npm,
    node, python dari Homebrew atau nvm tidak ditemukan. PATH diambil dari shell login pengguna, seperti di terminal."""
    if platform.system() == 'Windows':
        return
    parts = []
    shell = os.environ.get('SHELL') or ('/bin/zsh' if platform.system() == 'Darwin' else '/bin/bash')
    try:
        out = subprocess.run([shell, '-ilc', 'printf "__AMAGI__%s__AMAGI__" "$PATH"'], capture_output=True, text=True,
                             timeout=10, stdin=subprocess.DEVNULL).stdout
        found = re.search(r'__AMAGI__(.*?)__AMAGI__', out, re.S)
        if found:
            parts = [p for p in found.group(1).split(':') if p]
    except Exception:
        pass
    for path in _extra_dirs() + os.environ.get('PATH', '').split(':'):
        if path and path not in parts:
            parts.append(path)
    os.environ['PATH'] = ':'.join(parts)


# ---------------------------------------------------------------- server

class Handler(BaseHTTPRequestHandler):
    server_version = f'AmagiConnect/{VERSION}'

    def log_message(self, *_args):
        pass

    def _origin(self):
        origin = self.headers.get('Origin', '')
        return origin if origin in ALLOWED_ORIGINS else None

    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        origin = self._origin()
        if origin:
            self.send_header('Access-Control-Allow-Origin', origin)
            self.send_header('Vary', 'Origin')
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        origin = self._origin()
        self.send_response(204 if origin else 403)
        if origin:
            self.send_header('Access-Control-Allow-Origin', origin)
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Amagi-Secret')
            # Chrome: situs https yang memanggil alamat lokal butuh izin ini (Private Network Access)
            self.send_header('Access-Control-Allow-Private-Network', 'true')
            self.send_header('Access-Control-Max-Age', '600')
            self.send_header('Vary', 'Origin')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        if not self._origin():
            return self._send(403, {'ok': False, 'message': 'Situs ini tidak diizinkan.'})
        if self.path.split('?')[0] == '/hello':
            secret = self.headers.get('X-Amagi-Secret', '')
            return self._send(200, {'ok': True, 'app': 'amagi-connect', 'version': VERSION, 'device': device_name(),
                                    'os': platform.system(), 'paired': _paired(secret, self._origin()),
                                    'relay': _state()[1].get('relay', {}).get('id')})
        return self._send(404, {'ok': False, 'message': 'Tidak ada.'})

    def do_POST(self):
        origin = self._origin()
        if not origin:
            return self._send(403, {'ok': False, 'message': 'Situs ini tidak diizinkan.'})
        try:
            length = int(self.headers.get('Content-Length') or 0)
            if length > MAX_BODY:
                return self._send(413, {'ok': False, 'message': 'Permintaan terlalu besar.'})
            body = json.loads(self.rfile.read(length) or b'{}')
        except Exception:
            return self._send(400, {'ok': False, 'message': 'Permintaan tidak bisa dibaca.'})
        route = self.path.split('?')[0]
        try:
            if route == '/pair':
                return self._send(200, self._pair(origin, body))
            if not _paired(self.headers.get('X-Amagi-Secret', ''), origin):
                return self._send(401, {'ok': False, 'message': 'Belum diizinkan. Sambungkan lagi dari Amagi Code.'})
            return self._send(200, {'ok': True, **self._route(route, body)})
        except Refused as error:
            return self._send(400, {'ok': False, 'message': str(error)})
        except Exception as error:
            return self._send(500, {'ok': False, 'message': f'Gagal: {error}'})

    def _pair(self, origin, body):
        email = str(body.get('email') or '').strip().lower()
        owner = str(load_config().get('cli_user') or '').strip().lower()
        if owner and email and owner != email:
            return {'ok': False, 'message': f'Komputer ini login Amagi sebagai akun lain. Login dengan akun yang sama dulu.'}
        who = f' (akun {email})' if email else ''
        site = origin.replace('https://', '').replace('http://', '')
        if not ask_yes_no('Amagi Connect', f'Izinkan Amagi{who} dari {site} mengakses komputer ini?\n\n'
                                            'Amagi hanya bisa membuka folder yang kamu pilih, dan selalu minta izin '
                                            'sebelum menjalankan perintah.'):
            return {'ok': False, 'message': 'Tidak diizinkan di komputer.'}
        secret = secrets.token_urlsafe(32)
        _remember_pair(secret, origin, email)
        relay = body.get('relay') or {}
        if relay.get('token') and relay.get('api'):
            set_relay(str(relay['api']), str(relay['token']), relay.get('id'))
        print(f'  ✓ Amagi Code tersambung{who}.')
        return {'ok': True, 'secret': secret, 'device': device_name()}

    def _route(self, route, body):
        return dispatch(route, body)


def dispatch(route, body, relay=False):
    """Satu permintaan dari Amagi Code, langsung (127.0.0.1) atau lewat server (relay)."""
    if route == '/folder/recent':
        folders = [r for r in _allowed_roots() if os.path.isdir(r)]
        return {'folders': [{'root': r, 'name': os.path.basename(r) or r} for r in folders]}
    if route == '/relay/set':
        if relay:
            raise Refused('Tidak diizinkan.')
        set_relay(str(body.get('api') or ''), str(body.get('token') or ''), body.get('id'))
        return {}
    if route == '/folder/pick':
        if relay:
            raise Refused('Memilih folder baru hanya bisa dari komputer itu sendiri.')
        path = choose_folder()
        if not path:
            return {'cancelled': True}
        root = os.path.realpath(path)
        _allow_root(root)
        print(f'  ✓ Folder dibuka: {root}')
        return {'root': root, 'name': os.path.basename(root) or root, 'git': git_info(root)}
    if route == '/folder/check':
        root = _root(body.get('root'))
        return {'root': root, 'name': os.path.basename(root) or root, 'git': git_info(root)}
    root = _root(body.get('root'))
    if route == '/fs/list':
        return list_files(root)
    if route == '/fs/read':
        return {'content': read_text(root, body.get('path'))}
    if route == '/fs/write':
        write_text(root, body.get('path'), str(body.get('content') or ''))
        return {}
    if route == '/fs/delete':
        delete_file(root, body.get('path'))
        return {}
    if route == '/run':
        print(f'  ▸ {body.get("command")}')
        return {'output': run_command(root, str(body.get('command') or ''), body.get('timeout'))}
    if route == '/proc/start':
        print(f'  ▸ (latar) {body.get("command")}')
        return {'output': start_process(root, str(body.get('command') or ''), str(body.get('name') or ''))}
    if route == '/proc/read':
        return {'output': read_process(str(body.get('name') or ''))}
    if route == '/proc/stop':
        return {'output': stop_process(str(body.get('name') or ''))}
    if route == '/git':
        return {'git': git_info(root)}
    raise Refused('Perintah tidak dikenal.')


# ---------------------------------------------------------------- relay lewat server

RELAY_APIS = {'https://authx.astbyte.com', 'http://127.0.0.1:5000', 'http://localhost:5000'}
_relay_thread = [None]


def set_relay(api, token, device_id=None):
    if api.rstrip('/') not in RELAY_APIS:
        return
    with _LOCK:
        config, state = _state()
        state['relay'] = {'api': api.rstrip('/'), 'token': token, 'id': device_id}
        save_config(config)
    start_relay()


def start_relay():
    if _relay_thread[0] and _relay_thread[0].is_alive():
        return
    relay = _state()[1].get('relay') or {}
    if not relay.get('token'):
        return
    thread = threading.Thread(target=_relay_loop, daemon=True)
    _relay_thread[0] = thread
    thread.start()


def _relay_loop():
    import requests
    wait = 2
    while True:
        relay = _state()[1].get('relay') or {}
        if not relay.get('token'):
            return
        headers = {'X-Connect-Token': relay['token'], 'User-Agent': f'AmagiConnect/{VERSION}'}
        try:
            response = requests.post(f"{relay['api']}/api/connect/agent/next", headers=headers, json={}, timeout=40)
            if response.status_code == 401:
                # token dicabut dari akun: berhenti sampai diizinkan lagi
                with _LOCK:
                    config, state = _state()
                    state.pop('relay', None)
                    save_config(config)
                return
            job = (response.json() or {}).get('job') if response.ok else None
            wait = 2
        except Exception:
            time.sleep(wait)
            wait = min(wait * 2, 60)
            continue
        if not job:
            continue
        threading.Thread(target=_relay_job, args=(relay, headers, job), daemon=True).start()


def _relay_job(relay, headers, job):
    import requests
    try:
        result = {'ok': True, **dispatch(job.get('route', ''), job.get('body') or {}, relay=True)}
    except Refused as error:
        result = {'ok': False, 'message': str(error), '_http': 400}
    except Exception as error:
        result = {'ok': False, 'message': f'Gagal: {error}', '_http': 500}
    try:
        requests.post(f"{relay['api']}/api/connect/agent/reply", headers=headers, json={'id': job.get('id'), 'result': result}, timeout=30)
    except Exception:
        pass


def serve(port=PORT, folder=None):
    """Jalankan Amagi Connect sampai dihentikan (Ctrl+C)."""
    if folder:
        root = os.path.realpath(folder)
        if os.path.isdir(root):
            _allow_root(root)
    try:
        server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    except OSError:
        print(f'  Amagi Connect sudah berjalan di komputer ini (port {port}). Buka Amagi Code di browser.')
        return 0
    server.daemon_threads = True
    use_login_path()
    start_relay()
    print(f'\n  Amagi Connect {VERSION} aktif di {device_name()}.')
    print('  Buka Amagi Code di browser lalu pilih "Kerjakan di komputer ini".')
    print('  Biarkan jendela ini terbuka. Tekan Ctrl+C untuk berhenti.\n')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n  Amagi Connect berhenti.')
    finally:
        server.server_close()
        try:
            _tools().stop_all_processes()
        except Exception:
            pass
    return 0


if __name__ == '__main__':
    sys.exit(serve(folder=sys.argv[1] if len(sys.argv) > 1 else None))
