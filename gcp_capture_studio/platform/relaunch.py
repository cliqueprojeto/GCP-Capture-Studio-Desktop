"""Reabertura do programa e instalação do aplicativo do macOS na pasta Aplicativos."""
from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys

APP_DIR = "/Applications"


def bundle() -> str:
    """Pasta .app em execução ('' fora do aplicativo empacotado do macOS)."""
    if sys.platform != "darwin" or not getattr(sys, "frozen", False):
        return ""
    path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sys.executable))))
    return path if path.endswith(".app") else ""


def _clean_env() -> dict:
    private = ("QT_", "QML", "GST_", "GI_", "_PYI", "_MEI", "DYLD_")
    return {k: v for k, v in os.environ.items() if not k.upper().startswith(private)}


def after_exit(script: str) -> None:
    """Executa um trecho de shell assim que este processo terminar."""
    wait = f"n=0; while kill -0 {os.getpid()} 2>/dev/null && [ $n -lt 150 ]; do sleep 0.2; n=$((n+1)); done; "
    subprocess.Popen(
        ["/bin/sh", "-c", wait + script], start_new_session=True, env=_clean_env(), cwd="/",
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def relaunch() -> bool:
    """Agenda a reabertura do programa; quem chama deve encerrá-lo em seguida."""
    if sys.platform.startswith("win"):
        return False
    app = bundle()
    if app:
        after_exit(f"/usr/bin/open {shlex.quote(app)}")
    elif shutil.which("gcp-capture-studio"):
        after_exit("exec gcp-capture-studio")
    else:
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        after_exit(f"cd {shlex.quote(root)} && exec {shlex.quote(sys.executable)} -m gcp_capture_studio")
    return True


def outside_applications() -> bool:
    """O aplicativo foi aberto direto da imagem .dmg ou de uma cópia temporária do sistema."""
    app = bundle()
    return bool(app) and (app.startswith("/Volumes/") or "/AppTranslocation/" in app)


def writable_target(name: str) -> str:
    """Destino do aplicativo: a pasta Aplicativos do sistema ou, sem permissão de escrita, a do usuário."""
    base = APP_DIR
    target = os.path.join(base, name)
    if not os.access(base, os.W_OK) or (os.path.isdir(target) and not os.access(target, os.W_OK)):
        base = os.path.expanduser("~/Applications")
        os.makedirs(base, exist_ok=True)
    return os.path.join(base, name)


def swap_script(staged: str, target: str) -> str:
    """Troca o aplicativo pelo novo e o abre; se algo falhar, devolve o anterior ao lugar."""
    new, dst, old = shlex.quote(staged), shlex.quote(target), shlex.quote(target + ".anterior")
    return (
        f"rm -rf {old}; if [ -d {dst} ]; then mv {dst} {old} || exit 1; fi; "
        f"if mv {new} {dst}; then rm -rf {old}; else mv {old} {dst}; fi; /usr/bin/open {dst}"
    )


def install_to_applications() -> str:
    """Copia o aplicativo em execução para Aplicativos e agenda a abertura da cópia. Devolve '' ou o erro."""
    app = bundle()
    target = writable_target(os.path.basename(app))
    staged = target + ".novo"
    shutil.rmtree(staged, ignore_errors=True)
    res = subprocess.run(["/usr/bin/ditto", app, staged], capture_output=True, text=True)
    if res.returncode != 0:
        shutil.rmtree(staged, ignore_errors=True)
        return res.stderr.strip() or "não foi possível copiar o aplicativo"
    # o usuário já autorizou este aplicativo ao abri-lo: a cópia não precisa perguntar de novo
    subprocess.run(["/usr/bin/xattr", "-dr", "com.apple.quarantine", staged], capture_output=True)
    after_exit(swap_script(staged, target))
    return ""
