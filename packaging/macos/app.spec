# Empacotamento do aplicativo do macOS (PyInstaller). Usado por packaging/macos/build.sh.
import glob
import importlib.util
import os
import platform
import re

from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.hooks import gi as gihooks

ROOT = os.path.abspath(os.path.join(SPECPATH, "..", ".."))  # noqa: F821 (definido pelo PyInstaller)
NAME = "GCP Capture Studio"
with open(os.path.join(ROOT, "gcp_capture_studio", "__init__.py"), encoding="utf-8") as fh:
    VERSION = re.search(r'__version__ = "([^"]+)"', fh.read()).group(1)

# módulo nativo (captura pelo ScreenCaptureKit, permissões e janelas); o ffmpeg vai à parte, no build.sh
binaries = [(os.path.join(ROOT, "gcp_capture_studio", "platform", "libgcpmac.dylib"), ".")]

# O GStreamer vem de pacotes do PyPI, divididos em várias pastas que o PyInstaller não procura sozinho
SITE = os.path.dirname(importlib.util.find_spec("gstreamer_libs").submodule_search_locations[0])
GST_DIRS = sorted(glob.glob(os.path.join(SITE, "gstreamer_*", "lib")))
_find = gihooks.findSystemLibrary


def _find_gst(name, *args):
    for folder in GST_DIRS:
        path = os.path.join(folder, os.path.basename(name))
        if os.path.isfile(path):
            return path
    return _find(name, *args)


gihooks.findSystemLibrary = _find_gst
gihooks._resolveCtypesImports = lambda names: [(os.path.basename(n), p, "BINARY") for n in names for p in [_find_gst(n)] if p]
# os pacotes já trazem as descrições (typelibs) prontas: copiar basta, sem recompilar
gihooks.gir_library_path_fix = lambda path: (path, "gi_typelibs")
binaries.append((os.path.join(SITE, "gstreamer_libs", "libexec", "gstreamer-1.0", "gst-plugin-scanner"), "."))

# apenas os plugins do GStreamer que a gravação usa (os demais trariam GTK, Qt e Python do sistema)
PLUGINS = [
    "coreelements", "app", "videoconvertscale", "videorate", "videocrop", "videotestsrc", "audiotestsrc",
    "audioconvert", "audioresample", "volume", "level", "audiomixer", "autodetect", "playback",
    "typefindfunctions", "matroska", "isomp4", "videoparsersbad", "audioparsers", "wavenc", "wavparse",
    "cairo", "applemedia", "osxaudio", "x264", "openh264",
]
for plugin in PLUGINS:
    found = [p for d in GST_DIRS for p in glob.glob(os.path.join(d, "gstreamer-1.0", f"libgst{plugin}.dylib"))]
    if not found:
        raise SystemExit(f"plugin do GStreamer não encontrado: {plugin}")
    binaries.append((found[0], "gst_plugins"))

a = Analysis(  # noqa: F821
    [os.path.join(ROOT, "packaging", "macos", "run.py")],
    pathex=[ROOT],
    binaries=binaries,
    datas=[(os.path.join(ROOT, "gcp_capture_studio", "assets"), "gcp_capture_studio/assets")],
    hiddenimports=collect_submodules("gcp_capture_studio") + ["gi", "cairo", "gi._gi_cairo"],
    hooksconfig={
        "gstreamer": {"include_plugins": []},  # já reunidos acima
        "gi": {"module-versions": {"Gst": "1.0"}},
    },
    excludes=["tkinter", "PyQt5", "PyQt6", "PySide2"],
)
pyz = PYZ(a.pure)  # noqa: F821
exe = EXE(  # noqa: F821
    pyz, a.scripts, [], exclude_binaries=True, name=NAME, console=False, argv_emulation=False,
    codesign_identity=None, target_arch=platform.machine(),
)
coll = COLLECT(exe, a.binaries, a.datas, name=NAME)  # noqa: F821
app = BUNDLE(  # noqa: F821
    coll,
    name=f"{NAME}.app",
    icon=os.environ.get("APP_ICNS"),
    bundle_identifier="br.com.gestaoculturalpro.CaptureStudio",
    version=VERSION,
    info_plist={
        "CFBundleName": NAME,
        "CFBundleDisplayName": NAME,
        "CFBundleShortVersionString": VERSION,
        "CFBundleVersion": VERSION,
        "CFBundleDevelopmentRegion": "pt-BR",
        "CFBundleLocalizations": ["pt-BR"],
        "LSMinimumSystemVersion": "13.0",
        "LSApplicationCategoryType": "public.app-category.video",
        "NSHighResolutionCapable": True,
        "NSHumanReadableCopyright": "Bruno Albertini · Gestão Cultural Pro · GPL-3.0-or-later",
        "NSMicrophoneUsageDescription": "O GCP Capture Studio grava o seu microfone junto com a tela.",
        "NSCameraUsageDescription": "O GCP Capture Studio mostra a sua webcam na gravação.",
        "NSScreenCaptureUsageDescription": "O GCP Capture Studio grava a sua tela e o som do computador.",
        "NSInputMonitoringUsageDescription": "O GCP Capture Studio mostra na tela as combinações de teclas que você usa.",
        "NSAudioCaptureUsageDescription": "O GCP Capture Studio grava o som do sistema junto com a tela.",
    },
)
