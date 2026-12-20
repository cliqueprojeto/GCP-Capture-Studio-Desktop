#!/bin/sh
# Baixa o FFmpeg e o ffprobe incluídos no aplicativo (compilações estáticas, versão fixa) e confere o SHA-256.
# Uso: ffmpeg.sh <x86_64|arm64> <destino>
set -e
DEST="$2"
BASE=https://ffmpeg.martin-riedl.de/download/macos
case "$1" in
  arm64)
    URL="$BASE/arm64/1795207104_9.1"
    FFMPEG=1f66e9a690a7f1c9e60b012379f8869c11818d1797f45b21dbb2f2564ba61ae1
    FFPROBE=6ef2df5f575042923a28537ab37adf936f28bf3e7b85de23a1447ed447ec1dbd ;;
  x86_64)
    URL="$BASE/amd64/1795212433_9.1"
    FFMPEG=35b3d82cccc2c1d644d49d15f5e57eb913a08ef68f798042c90eecec62c51f1e
    FFPROBE=41ca7b7cba7992e33f1da3f1bf54db8ec103a4d387b1bfac3162062e8b1074ad ;;
  *) echo "arquitetura desconhecida: $1" >&2; exit 2 ;;
esac
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DEST"
for item in "ffmpeg $FFMPEG" "ffprobe $FFPROBE"; do
  set -- $item
  curl -fsSL --retry 4 --retry-delay 5 -o "$TMP/$1.zip" "$URL/$1.zip"
  echo "$2  $TMP/$1.zip" | shasum -a 256 -c - >/dev/null || { echo "SHA-256 inesperado: $1" >&2; exit 1; }
  unzip -q -o "$TMP/$1.zip" "$1" -d "$DEST"
  chmod 755 "$DEST/$1"
done
cat > "$DEST/LICENSE-FFmpeg.txt" <<'TXT'
FFmpeg 9.1 — https://ffmpeg.org — distribuído sob a GNU GPL versão 3 ou posterior.
Código-fonte: https://ffmpeg.org/download.html — compilação: https://ffmpeg.martin-riedl.de
TXT
