"""Aplikasi desktop Amagi Connect (Mac dan Windows).

Ikon kecil di menu bar (Mac) atau system tray (Windows) yang menjalankan Amagi Connect di latar. Saat pertama
dibuka, aplikasi mendaftarkan dirinya agar menyala sendiri saat komputer dinyalakan, jadi pengguna cukup memasang
sekali. Semua izin tetap ditanyakan lewat dialog sistem (lihat connect.py).
"""
import os
import platform
import subprocess
import sys
import threading
import webbrowser

import connect

APP_NAME = 'Amagi Connect'
CODE_URL = 'https://chat.astbyte.com/chat?mode=code'
LABEL = 'com.astbyte.amagiconnect'


def _resource(name):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


INSTALLED_MAC = '/Applications/Amagi Connect.app/Contents/MacOS/Amagi Connect'


def _temporary_location():
    """Dibuka dari .dmg atau langsung dari Downloads: macOS menjalankannya dari salinan sementara (AppTranslocation)."""
    path = sys.executable
    return platform.system() == 'Darwin' and getattr(sys, 'frozen', False) and ('/AppTranslocation/' in path or path.startswith('/Volumes/'))


def _executable():
    """Perintah untuk menyalakan aplikasi ini lagi (versi terpaket atau dari kode)."""
    if getattr(sys, 'frozen', False):
        # salinan sementara hilang setelah komputer dinyalakan ulang: pakai yang di Applications
        if _temporary_location() and os.path.exists(INSTALLED_MAC):
            return [INSTALLED_MAC]
        return [sys.executable]
    return [sys.executable, os.path.abspath(__file__)]


# ---------------------------------------------------------------- menyala saat komputer dinyalakan

def _plist_path():
    return os.path.expanduser(f'~/Library/LaunchAgents/{LABEL}.plist')


def autostart_enabled():
    system = platform.system()
    if system == 'Darwin':
        return os.path.exists(_plist_path())
    if system == 'Windows':
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run') as key:
                winreg.QueryValueEx(key, APP_NAME)
                return True
        except OSError:
            return False
    return False


def set_autostart(enabled):
    system = platform.system()
    command = _executable()
    if system == 'Darwin':
        path = _plist_path()
        if not enabled:
            if os.path.exists(path):
                os.remove(path)
            return
        args = ''.join(f'<string>{part}</string>' for part in command)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as handle:
            handle.write(f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>{LABEL}</string>
<key>ProgramArguments</key><array>{args}</array>
<key>RunAtLoad</key><true/>
</dict></plist>
''')
    elif system == 'Windows':
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, subprocess.list2cmdline(command))
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except OSError:
                    pass


def _fix_autostart():
    """Autostart lama yang menunjuk ke lokasi sementara diarahkan ulang ke lokasi yang tetap."""
    try:
        if platform.system() == 'Darwin' and autostart_enabled():
            with open(_plist_path()) as handle:
                current = handle.read()
            if '/AppTranslocation/' in current or '/Volumes/' in current:
                set_autostart(True)
    except Exception:
        pass


def _ask_to_install():
    """Dibuka dari luar Applications dan belum terpasang: minta dipindahkan supaya bisa menyala sendiri."""
    if _temporary_location() and not os.path.exists(INSTALLED_MAC):
        message = ('Seret Amagi Connect ke folder Applications lalu buka dari sana, supaya bisa menyala sendiri saat '
                   'komputer dinyalakan. Untuk sekarang Amagi Connect tetap berjalan.')
        try:
            subprocess.run(['osascript', '-e', f'display dialog {connect._quote_applescript(message)} with title '
                            f'{connect._quote_applescript(APP_NAME)} buttons {{"Oke"}} default button "Oke"'], timeout=600)
        except Exception:
            pass


def _first_run():
    """Pertama kali dibuka: daftarkan menyala otomatis, dan buka Amagi Code supaya langsung tersambung."""
    _fix_autostart()
    config = connect.load_config()
    if config.get('connect_app_setup'):
        return
    _ask_to_install()
    try:
        set_autostart(True)
    except Exception:
        pass
    config['connect_app_setup'] = True
    connect.save_config(config)
    webbrowser.open(CODE_URL)


# ---------------------------------------------------------------- ikon dan menu

def _serve():
    import socket
    probe = socket.socket()
    try:
        probe.bind(('127.0.0.1', connect.PORT))
    except OSError:
        return False  # sudah ada Amagi Connect lain (misalnya `amagi connect` dari CLI)
    finally:
        probe.close()
    threading.Thread(target=connect.serve, daemon=True).start()
    return True


def main():
    import pystray
    from PIL import Image

    started = _serve()
    _first_run()

    def open_code(_icon=None, _item=None):
        webbrowser.open(CODE_URL)

    def toggle_autostart(_icon, _item):
        set_autostart(not autostart_enabled())

    def revoke(_icon, _item):
        if connect.ask_yes_no(APP_NAME, 'Cabut semua izin? Amagi Code harus minta izin lagi sebelum bisa mengakses komputer ini.'):
            connect.revoke_all()

    def quit_app(icon, _item):
        try:
            connect._tools().stop_all_processes()
        except Exception:
            pass
        icon.stop()

    status = f'Aktif di {connect.device_name()}' if started else 'Sudah berjalan dari Amagi CLI'
    menu = pystray.Menu(
        pystray.MenuItem(f'{APP_NAME} {connect.VERSION}', None, enabled=False),
        pystray.MenuItem(status, None, enabled=False),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem('Buka Amagi Code', open_code, default=True),
        pystray.MenuItem('Nyalakan saat komputer hidup', toggle_autostart, checked=lambda _item: autostart_enabled()),
        pystray.MenuItem('Cabut semua izin', revoke),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem('Keluar', quit_app),
    )
    icon_file = 'connect_icon_mac.png' if platform.system() == 'Darwin' else 'connect_icon.png'
    image = Image.open(_resource(icon_file))
    icon = pystray.Icon('amagi-connect', image, APP_NAME, menu)
    if platform.system() == 'Darwin':
        # ikon hitam-putih yang mengikuti mode gelap/terang menu bar
        icon._template = True  # noqa: SLF001
    icon.run()


if __name__ == '__main__':
    main()
