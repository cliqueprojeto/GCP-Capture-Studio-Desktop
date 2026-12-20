"""Ponte para o módulo nativo do macOS (packaging/macos/native/gcpmac.swift).

Oferece a captura pelo ScreenCaptureKit, as permissões do sistema e o controle das janelas flutuantes.
Sem o módulo (ou em outro sistema) `available()` é falso e o programa usa os caminhos de reserva.
"""
from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys

SCREEN, MICROPHONE, CAMERA, INPUT = 0, 1, 2, 3
UNKNOWN, DENIED, GRANTED = 0, 1, 2

_PANES = {SCREEN: "Privacy_ScreenCapture", MICROPHONE: "Privacy_Microphone", CAMERA: "Privacy_Camera", INPUT: "Privacy_ListenEvent"}
_lib = None
_gst_bound = False


def _load():
    if sys.platform != "darwin":
        return None
    here = os.path.dirname(os.path.abspath(__file__))
    inner = getattr(sys, "_MEIPASS", "")
    for path in (os.path.join(here, "libgcpmac.dylib"), os.path.join(inner, "libgcpmac.dylib")):
        if os.path.isfile(path):
            try:
                lib = ctypes.CDLL(path)
            except OSError as exc:
                sys.stderr.write(f"[macnative] {exc}\n")
                continue
            vp, i32, u32, dbl = ctypes.c_void_p, ctypes.c_int32, ctypes.c_uint32, ctypes.c_double
            lib.gcp_bind_gst.argtypes = [vp] * 4
            lib.gcp_bind_gst.restype = None
            lib.gcp_capture_start.argtypes = [u32, dbl, dbl, dbl, dbl, i32, i32, i32, i32, vp, vp, vp, i32]
            lib.gcp_capture_stop.restype = None
            lib.gcp_capture_exclude.argtypes = [vp, i32]
            lib.gcp_capture_exclude.restype = None
            lib.gcp_capture_state.argtypes = [ctypes.c_char_p, i32]
            lib.gcp_capture_frames.restype = ctypes.c_int64
            lib.gcp_permission_request.restype = None
            lib.gcp_window_id.argtypes = [vp]
            lib.gcp_window_id.restype = u32
            lib.gcp_window_float.argtypes = [vp, i32, i32]
            lib.gcp_window_float.restype = u32
            lib.gcp_windows.argtypes = [ctypes.c_char_p, i32]
            lib.gcp_focus_previous.restype = None
            lib.gcp_key_char.argtypes = [i32]
            lib.gcp_key_char.restype = u32
            return lib
    return None


_lib = _load()


def available() -> bool:
    return _lib is not None


def can_capture() -> bool:
    """ScreenCaptureKit com som do sistema: macOS 13 ou mais novo."""
    return _lib is not None and bool(_lib.gcp_capture_supported())


# -- captura ----------------------------------------------------------------------------
def _bind_gst() -> bool:
    """Entrega ao módulo nativo as funções da mesma biblioteca do GStreamer já carregada pelo programa."""
    global _gst_bound
    if _gst_bound:
        return True
    libc = ctypes.CDLL(None)
    libc._dyld_image_count.restype = ctypes.c_uint32
    libc._dyld_get_image_name.restype = ctypes.c_char_p
    libc._dyld_get_image_name.argtypes = [ctypes.c_uint32]
    core = app = None
    for i in range(libc._dyld_image_count()):
        path = (libc._dyld_get_image_name(i) or b"").decode("utf-8", "replace")
        base = os.path.basename(path)
        if base.startswith("libgstreamer-1.0"):
            core = path
        elif base.startswith("libgstapp-1.0"):
            app = path
    if not core or not app:
        return False
    c, a = ctypes.CDLL(core), ctypes.CDLL(app)
    ptr = [ctypes.cast(f, ctypes.c_void_p) for f in (c.gst_buffer_new_allocate, c.gst_buffer_fill, a.gst_app_src_push_buffer, c.gst_element_get_base_time)]
    _lib.gcp_bind_gst(*ptr)
    _gst_bound = True
    return True


def _ids(ids) -> tuple:
    ids = [i for i in ids if i]
    return (ctypes.c_uint32 * max(1, len(ids)))(*ids), len(ids)


def start_capture(display: int, rect, size, fps: int, cursor: bool, video, audio=None, excluded=()) -> bool:
    """Inicia a captura. `rect` em pontos, relativo ao monitor; `video`/`audio` são elementos appsrc."""
    if not can_capture() or not _bind_gst():
        return False
    arr, n = _ids(excluded)
    # o hash de um GObject no PyGObject é o endereço do próprio objeto
    return bool(_lib.gcp_capture_start(
        display, *[float(v) for v in rect], size[0], size[1], fps, int(cursor), hash(video), hash(audio) if audio is not None else None, arr, n,
    ))


def stop_capture() -> None:
    if _lib is not None:
        _lib.gcp_capture_stop()


def exclude(ids) -> None:
    if _lib is not None:
        _lib.gcp_capture_exclude(*_ids(ids))


def capture_state() -> tuple[int, str]:
    buf = ctypes.create_string_buffer(1024)
    state = _lib.gcp_capture_state(buf, 1024)
    return state, buf.value.decode("utf-8", "replace")


def capture_frames() -> int:
    return int(_lib.gcp_capture_frames())


# -- permissões ---------------------------------------------------------------------------
def permission(kind: int) -> int:
    return _lib.gcp_permission(kind) if _lib is not None else GRANTED


def request_permission(kind: int) -> None:
    if _lib is not None:
        _lib.gcp_permission_request(kind)


def open_privacy_pane(kind: int) -> None:
    subprocess.Popen(["open", f"x-apple.systempreferences:com.apple.preference.security?{_PANES[kind]}"])


def fresh_permission(kind: int) -> int:
    """Permissão lida por um processo novo: o macOS guarda a resposta antiga no processo que já estava aberto."""
    if getattr(sys, "frozen", False):
        cmd = [sys.executable, "--permissao", str(kind)]
    else:
        cmd = [sys.executable, "-c", f"import sys; from gcp_capture_studio.platform import macnative as m; sys.exit(m.permission({kind}))"]
    try:
        return subprocess.run(cmd, capture_output=True, timeout=10).returncode
    except Exception:  # noqa: BLE001
        return permission(kind)


# -- janelas e teclado ----------------------------------------------------------------------
def window_id(widget) -> int:
    return int(_lib.gcp_window_id(int(widget.winId()))) if _lib is not None else 0


def setup_panels() -> bool:
    """Faz as janelas flutuantes aparecerem também sobre programas em tela cheia (após criar o QApplication)."""
    return _lib is not None and bool(_lib.gcp_panels_setup())


def float_window(widget, level: int = 0, click_through: bool = False) -> int:
    return int(_lib.gcp_window_float(int(widget.winId()), level, int(click_through))) if _lib is not None else 0


def windows() -> list[dict]:
    if _lib is None:
        return []
    buf = ctypes.create_string_buffer(1 << 20)
    if not _lib.gcp_windows(buf, 1 << 20):
        return []
    # vêm da frente para o fundo: a primeira sob o ponteiro é a que o usuário está vendo
    return [{**w, "active": True} for w in json.loads(buf.value.decode("utf-8", "replace"))]


def focus_previous() -> None:
    if _lib is not None:
        _lib.gcp_focus_previous()


def key_char(code: int) -> str:
    """Caractere da tecla no layout de teclado ativo ('' se não houver)."""
    value = _lib.gcp_key_char(code) if _lib is not None else 0
    return chr(value) if value > 32 else ""
