#!/bin/sh
# Gera o GCP Capture Studio.app e a imagem .dmg para a arquitetura deste Mac (Intel ou Apple Silicon).
# Pré-requisitos: Ferramentas de Linha de Comando do Xcode e um venv com packaging/macos/requirements.txt ativado.
set -e
cd "$(dirname "$0")/../.."
NAME="GCP Capture Studio"
VER=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' gcp_capture_studio/__init__.py)
ARCH=$(uname -m)
rm -rf build "dist/$NAME" "dist/$NAME.app" dist/macos
mkdir -p dist build

# ícone .icns a partir do logotipo
ICONSET=build/app.iconset
mkdir -p "$ICONSET"
python - "$ICONSET" <<'EOF'
import sys
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
app = QGuiApplication(["x", "-platform", "offscreen"])
svg = QSvgRenderer("gcp_capture_studio/assets/logo.svg")
for base in (16, 32, 128, 256, 512):
    for scale in (1, 2):
        px = base * scale
        img = QImage(px, px, QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        p = QPainter(img)
        svg.render(p, QRectF(0, 0, px, px))
        p.end()
        suffix = "" if scale == 1 else "@2x"
        img.save(f"{sys.argv[1]}/icon_{base}x{base}{suffix}.png")
EOF
iconutil -c icns "$ICONSET" -o build/app.icns
export APP_ICNS="$PWD/build/app.icns"

sh packaging/macos/native/build.sh
pyinstaller --noconfirm --clean --distpath dist --workpath build/pyi packaging/macos/app.spec

APP="dist/$NAME.app"
BUNDLE_ID=br.com.gestaoculturalpro.CaptureStudio
# ffmpeg e ffprobe numa pasta própria; o download fica guardado entre uma compilação e outra
FFCACHE="$HOME/Library/Caches/gcp-capture-build/ffmpeg-9.1-$ARCH"
[ -x "$FFCACHE/ffmpeg" ] && [ -x "$FFCACHE/ffprobe" ] || sh packaging/macos/ffmpeg.sh "$ARCH" "$FFCACHE"
FF="$APP/Contents/Frameworks/ffmpeg"
mkdir -p "$FF"
cp "$FFCACHE/ffmpeg" "$FFCACHE/ffprobe" "$FF/"
cp "$FFCACHE/LICENSE-FFmpeg.txt" LICENSE "$APP/Contents/Resources/"
codesign --force --sign - "$FF/ffmpeg" "$FF/ffprobe"
codesign --force --deep --sign - "$APP"
# o requisito fixo pelo identificador faz o macOS reconhecer as versões seguintes como o mesmo programa:
# as permissões concedidas continuam valendo depois de cada atualização
codesign --force --sign - --identifier "$BUNDLE_ID" -r="designated => identifier \"$BUNDLE_ID\"" "$APP"
codesign --verify --deep --strict "$APP" && echo "assinatura ok"

# imagem .dmg com atalho para a pasta Aplicativos
STAGE=dist/macos
mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Aplicativos"
# o nome da versão Intel vem antes na lista do GitHub: programas 1.5.0 (só Apple Silicon) usam o último .dmg
if [ "$ARCH" = x86_64 ]; then FILE="GCP-Capture-Studio-$VER-Intel-macOS.dmg"; else FILE="GCP-Capture-Studio-$VER-macOS-$ARCH.dmg"; fi
DMG="dist/$FILE"
rm -f "$DMG"
hdiutil create -volname "$NAME" -srcfolder "$STAGE" -ov -format UDZO "$DMG"
rm -rf "$STAGE"
ls -la "$DMG"
echo "ok: $DMG"
