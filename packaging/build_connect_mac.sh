#!/bin/bash
# Membangun Amagi Connect.app dan AmagiConnect-mac.dmg (tanpa tanda tangan Apple; ditandai ad-hoc).
# Pemakaian: packaging/build_connect_mac.sh [python]
set -e
cd "$(dirname "$0")/.."
PY="${1:-python3}"
"$PY" -m PyInstaller --noconfirm --clean --windowed --name "Amagi Connect" \
  --icon packaging/AmagiConnect.icns --osx-bundle-identifier com.astbyte.amagiconnect \
  --add-data connect_icon.png:. --add-data connect_icon_mac.png:. \
  --hidden-import pystray._darwin --distpath dist-connect --workpath build-connect connect_app.py
APP="dist-connect/Amagi Connect.app"
VERSION=$(cat version.txt)
# ikon hanya di menu bar, tanpa ikon di Dock
plutil -replace LSUIElement -bool true "$APP/Contents/Info.plist"
plutil -replace CFBundleShortVersionString -string "$VERSION" "$APP/Contents/Info.plist"
codesign --force --deep --sign - "$APP"
rm -rf dist-connect/dmg && mkdir -p dist-connect/dmg && cp -R "$APP" dist-connect/dmg/ && ln -s /Applications dist-connect/dmg/Applications
ARCH=$(uname -m)
hdiutil create -volname "Amagi Connect" -srcfolder dist-connect/dmg -ov -format UDZO "dist-connect/AmagiConnect-mac-$ARCH.dmg"
echo "Selesai: dist-connect/AmagiConnect-mac-$ARCH.dmg"
