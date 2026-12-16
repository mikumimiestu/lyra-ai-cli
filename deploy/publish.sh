#!/usr/bin/env bash
# Mengunggah rilis Amagi CLI ke VPS lewat rsync/SSH, lengkap dengan SHA256SUMS.
# Pakai (dari akar repo):   VPS='root@alamat-vps' PORT=22 bash deploy/publish.sh
# Uji tanpa mengunggah:     DRY_RUN=1 bash deploy/publish.sh
set -euo pipefail

cd "$(dirname "$0")/.."
VPS="${VPS:-}"
PORT="${PORT:-22}"
WEBROOT="${WEBROOT:-/var/www/astbyte}"
FILES=(app.py styling.py spinner.py tools.py config.py memory.py reminder.py connect.py setup.py install.sh install.ps1)

[ "${DRY_RUN:-0}" = "1" ] || [ -n "$VPS" ] || { echo "Isi VPS, contoh: VPS='root@alamat-vps' PORT=22 bash deploy/publish.sh" >&2; exit 1; }
for f in "${FILES[@]}" version.txt; do [ -f "$f" ] || { echo "File tidak ada: $f" >&2; exit 1; }; done

# Yang dirilis adalah isi COMMIT TERAKHIR (HEAD), bukan isi folder kerja. Dengan begitu perubahan yang belum di-commit
# (fitur yang masih dikerjakan) tidak pernah ikut ke server, dan server selalu sama dengan yang ada di GitHub.
git rev-parse --git-dir >/dev/null 2>&1 || { echo "Jalankan dari dalam repositori git." >&2; exit 1; }
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
for f in "${FILES[@]}" version.txt; do
    git show "HEAD:$f" > "$STAGE/$f" 2>/dev/null || { echo "File tidak ada di commit terakhir: $f" >&2; exit 1; }
done
DIRTY="$(git status --porcelain -- "${FILES[@]}" version.txt | sed 's/^...//' | tr '\n' ' ')"
[ -z "$DIRTY" ] || echo "Catatan: perubahan belum di-commit TIDAK ikut dirilis: $DIRTY" >&2

# Versi di version.txt harus sama dengan config.py (keduanya dari commit yang sama), supaya klien tidak menarik versi yang salah.
CONFIG_VERSION="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' "$STAGE/config.py")"
FILE_VERSION="$(tr -d '[:space:]' < "$STAGE/version.txt")"
[ "$CONFIG_VERSION" = "$FILE_VERSION" ] || { echo "version.txt ($FILE_VERSION) berbeda dari config.py ($CONFIG_VERSION)." >&2; exit 1; }

if command -v sha256sum >/dev/null 2>&1; then HASH=(sha256sum); else HASH=(shasum -a 256); fi
( cd "$STAGE" && "${HASH[@]}" "${FILES[@]}" version.txt > SHA256SUMS )
chmod 644 "$STAGE"/*      # rsync -a membawa izin ini ke server; flag --chmod tidak didukung rsync bawaan macOS
echo "Rilis $FILE_VERSION disiapkan:"; cat "$STAGE/SHA256SUMS"

if [ "${DRY_RUN:-0}" = "1" ]; then echo "DRY_RUN: tidak ada yang diunggah."; exit 0; fi

# Satu koneksi SSH dipakai ulang untuk kedua tahap, jadi password hanya diminta sekali.
SSH_OPTS="ssh -p $PORT -o ControlMaster=auto -o ControlPath=/tmp/amagi-publish-%C -o ControlPersist=60"
RSYNC=(rsync -az -e "$SSH_OPTS")
# Dua tahap: file dulu, lalu version.txt dan SHA256SUMS, agar klien tidak melihat versi baru sebelum filenya lengkap.
"${RSYNC[@]}" "${FILES[@]/#/$STAGE/}" "$VPS:$WEBROOT/"
"${RSYNC[@]}" "$STAGE/SHA256SUMS" "$STAGE/version.txt" "$VPS:$WEBROOT/"
$SSH_OPTS -O exit "$VPS" 2>/dev/null || true
echo "Terunggah. Memeriksa server..."
LIVE="$(curl -fsS --max-time 15 https://astbyte.my.id/version.txt || true)"
if [ "$LIVE" = "$FILE_VERSION" ]; then
    echo "Selesai: https://astbyte.my.id menyajikan versi $LIVE"
else
    echo "PERINGATAN: server menjawab versi '${LIVE:-tidak ada}', seharusnya $FILE_VERSION. Jalankan ulang skrip ini." >&2
    exit 1
fi
