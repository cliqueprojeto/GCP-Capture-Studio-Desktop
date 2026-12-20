#!/bin/sh
# Compila o módulo nativo do macOS para Intel e Apple Silicon (binário universal).
# Precisa só das Ferramentas de Linha de Comando do Xcode (xcode-select --install).
set -e
cd "$(dirname "$0")"
OUT="../../../gcp_capture_studio/platform/libgcpmac.dylib"
# nada mudou desde a última compilação: aproveita o que já existe
if [ -f "$OUT" ] && [ "$OUT" -nt gcpmac.swift ] && [ "$OUT" -nt build.sh ]; then lipo -archs "$OUT"; exit 0; fi
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
for arch in x86_64 arm64; do
  swiftc -O -swift-version 5 -emit-library -module-name gcpmac -target "$arch-apple-macos13.0" \
    -Xlinker -install_name -Xlinker @rpath/libgcpmac.dylib -o "$TMP/$arch.dylib" gcpmac.swift &
  eval "pid_$arch=$!"
done
wait "$pid_x86_64"; wait "$pid_arm64"
lipo -create "$TMP/x86_64.dylib" "$TMP/arm64.dylib" -output "$OUT"
codesign --force --sign - "$OUT"
lipo -archs "$OUT"
