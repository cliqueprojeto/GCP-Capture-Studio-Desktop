"""Janela mostrada ao terminar a gravação: abrir no editor padrão, "Abrir com…", pasta ou só guardar."""
from __future__ import annotations

import os

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QCheckBox, QDialog, QFileDialog, QHBoxLayout, QMenu, QProgressBar, QVBoxLayout

from .. import APP_NAME
from ..editor import bridge
from ..updater import EditorInstaller
from .widgets import button, label


def pick_program(parent) -> str:
    """Escolha de qualquer programa do computador ('' se cancelada ou inválida)."""
    if bridge.WINDOWS:
        start, filters = os.environ.get("ProgramFiles", "C:\\"), "Programas e atalhos (*.exe *.lnk);;Todos os arquivos (*)"
    elif bridge.MACOS:
        start, filters = "/Applications", "Aplicativos (*.app);;Todos os arquivos (*)"
    else:
        start, filters = "/usr/share/applications", "Atalhos e programas (*.desktop *.AppImage *.appimage);;Todos os arquivos (*)"
    path, _ = QFileDialog.getOpenFileName(parent, "Abrir com…", start, filters)
    return path if path and bridge.custom_command(path) is not None else ""


class EditorSetup(QDialog):
    """Instala a última versão do GCP-Video Editor, com progresso, sem sair do programa."""

    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.setWindowTitle("GCP-Video Editor")
        self.setFixedWidth(480)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 18)
        lay.setSpacing(10)
        lay.addWidget(label("Instalando o GCP-Video Editor", "title"))
        self.text = label("Procurando a última versão…", "muted", wrap=True)
        lay.addWidget(self.text)
        self.bar = QProgressBar()
        self.bar.setRange(0, 0)
        lay.addWidget(self.bar)
        row = QHBoxLayout()
        row.addStretch(1)
        self.close_btn = button("Cancelar")
        self.close_btn.clicked.connect(self.reject)
        row.addWidget(self.close_btn)
        lay.addLayout(row)
        self.installer = EditorInstaller(settings, self)
        self.installer.checked.connect(self._found)
        self.installer.progress.connect(self._progress)
        self.installer.installed.connect(self._installed)
        self.installer.check()

    def _found(self, info: dict) -> None:
        if info.get("status") == "current":
            self._end("Você já tem a última versão.", True)
        elif info.get("status") != "newer" or not self.installer.can_install(info):
            self._end(info.get("message") or "Não há instalador para este sistema na página do editor.", False)
        else:
            self.text.setText(f"Baixando a versão {info['version']}…")
            self.bar.setRange(0, 100)
            self.installer.download_and_install(info)

    def _progress(self, pct: int) -> None:
        self.bar.setValue(pct)
        if pct >= 100:
            self.bar.setRange(0, 0)
            self.text.setText("Conferindo e instalando…")

    def _installed(self, ok: bool, message: str) -> None:
        if ok:
            self.accept()
        else:
            self._end(message, False)

    def _end(self, text: str, ok: bool) -> None:
        if ok:
            self.accept()
            return
        self.bar.hide()
        self.text.setText(text)
        self.close_btn.setText("Fechar")

    def done(self, code: int) -> None:
        self.installer.abort()
        super().done(code)


class FinishedDialog(QDialog):
    opened = Signal()  # a gravação foi entregue a um programa

    def __init__(self, settings, video: str, parent=None):
        super().__init__(parent)
        self.s = settings
        self.video = video
        self.setWindowTitle(f"Gravação pronta — {APP_NAME}")
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        self.setMinimumWidth(560)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(26, 22, 26, 18)
        lay.setSpacing(10)
        lay.addWidget(label("Gravação pronta", "title"))
        info = bridge.probe(video)
        secs = int(round(info["duration"]))
        size = os.path.getsize(video) / 1e6
        lay.addWidget(label(os.path.basename(video), wrap=True))
        lay.addWidget(label(f"{secs // 60}:{secs % 60:02d} · {info['width']} × {info['height']} · {size:.1f} MB", "muted"))
        lay.addSpacing(6)
        row = QHBoxLayout()
        row.setSpacing(10)
        self.main = button("", "film", "primary")
        self.main.clicked.connect(self._open_default)
        row.addWidget(self.main)
        self.other = button("Abrir com…", "external")
        self.menu = QMenu(self)
        self.other.setMenu(self.menu)
        row.addWidget(self.other)
        folder = button("Mostrar na pasta", "folder")
        folder.clicked.connect(self._folder)
        row.addWidget(folder)
        row.addStretch(1)
        lay.addLayout(row)
        self.status = label("", "small", wrap=True)
        lay.addWidget(self.status)
        foot = QHBoxLayout()
        self.always = QCheckBox("Da próxima vez, abrir direto no editor")
        foot.addWidget(self.always)
        foot.addStretch(1)
        close = button("Fechar")
        close.clicked.connect(self.reject)
        foot.addWidget(close)
        lay.addLayout(foot)
        self._sync()

    def _current(self) -> tuple[str, str]:
        return self.s.get("editor.app"), self.s.get("editor.custom_path") or ""

    def _sync(self) -> None:
        app, custom = self._current()
        ready = bridge.editor_command(app, custom) is not None
        name = bridge.editor_name(app, custom)
        self.needs_install = not ready and app == bridge.DEFAULT
        self.main.setText(f"Instalar e abrir no {name}" if self.needs_install else f"Abrir no {name}")
        self.main.setEnabled(ready or self.needs_install)
        self.menu.clear()
        for key in bridge.installed_editors():
            self.menu.addAction(bridge.EDITORS[key][0], lambda k=key: self._open(k, ""))
        if custom and bridge.custom_command(custom):
            self.menu.addAction(bridge.custom_name(custom), lambda: self._open(bridge.CUSTOM, custom))
        self.menu.addAction("Reprodutor de vídeo do sistema", self._player)
        self.menu.addSeparator()
        self.menu.addAction("Escolher outro programa…", self._pick)

    def _open_default(self) -> None:
        if self.needs_install:
            if EditorSetup(self.s, self).exec() != QDialog.Accepted or bridge.editor_command(bridge.DEFAULT) is None:
                self._sync()
                return
        self._open(*self._current())

    def _open(self, app: str, custom: str) -> None:
        ok, message = bridge.open_in_editor(self.video, app, custom)
        self.status.setText(message)
        if not ok:
            return
        if self.always.isChecked():
            self.s.set("editor.app", app)
            self.s.set("editor.auto_open", True)
        self.accept()
        self.opened.emit()

    def _pick(self) -> None:
        path = pick_program(self)
        if path:
            self.s.set("editor.custom_path", path)
            self._open(bridge.CUSTOM, path)

    def _player(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(self.video))

    def _folder(self) -> None:
        bridge.reveal(self.video)
