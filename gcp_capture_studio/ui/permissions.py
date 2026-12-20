"""Permissões do macOS num só lugar: o que cada uma libera, o estado atual e um botão para permitir."""
from __future__ import annotations

from PySide6.QtCore import Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QVBoxLayout

from .. import APP_NAME, theme
from ..platform import macnative as mac
from .widgets import button, label

_ROWS = [
    (mac.SCREEN, "monitor", "Gravação de tela e som do sistema", "Necessária para gravar. Inclui o som que toca no computador, sem instalar nada."),
    (mac.MICROPHONE, "mic", "Microfone", "Para gravar a sua voz junto com a tela."),
    (mac.CAMERA, "webcam", "Câmera", "Opcional: mostra a sua webcam no vídeo."),
    (mac.INPUT, "keyboard", "Monitoramento de entrada", "Opcional: mostra na tela combinações como ⌘C. Nada do que você digita é guardado."),
]


def needed() -> bool:
    """A gravação de tela ainda não foi autorizada (sem ela não há o que gravar)."""
    return mac.available() and mac.permission(mac.SCREEN) != mac.GRANTED


class _Check(QThread):
    """Consulta a permissão de tela num processo novo, sem travar a janela."""

    result = Signal(int)

    def run(self) -> None:
        self.result.emit(mac.fresh_permission(mac.SCREEN))


class PermissionsDialog(QDialog):
    restart = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Permissões — {APP_NAME}")
        self.setFixedWidth(660)
        self._asked: set[int] = set()
        self._screen_fresh = False
        self._check: _Check | None = None
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 20)
        root.setSpacing(10)
        root.addWidget(label("Vamos deixar tudo pronto para gravar", "title"))
        root.addWidget(label(
            "O macOS pede a sua autorização uma única vez. Clique em Permitir em cada item; esta janela se atualiza sozinha.",
            "muted", wrap=True,
        ))
        root.addSpacing(6)
        self.rows: dict[int, tuple[QLabel, object]] = {}
        for kind, icon, title, text in _ROWS:
            root.addWidget(self._row(kind, icon, title, text))
        self.help = label("", "small", wrap=True)
        self.help.setMinimumHeight(34)
        root.addWidget(self.help)
        foot = QHBoxLayout()
        foot.addStretch(1)
        self.later = button("Agora não")
        self.later.clicked.connect(self.reject)
        foot.addWidget(self.later)
        self.go = button("Concluir", "check", "primary")
        self.go.clicked.connect(self._finish)
        foot.addWidget(self.go)
        root.addLayout(foot)
        self.timer = QTimer(self)
        self.timer.setInterval(1200)
        self.timer.timeout.connect(self._poll)
        self.sync()

    def _row(self, kind: int, icon: str, title: str, text: str) -> QFrame:
        box = QFrame()
        box.setObjectName("perm")
        box.setStyleSheet(f"#perm {{ background: {theme.SURFACE}; border: 1px solid {theme.BORDER}; border-radius: 12px; }}")
        lay = QHBoxLayout(box)
        lay.setContentsMargins(16, 12, 14, 12)
        lay.setSpacing(14)
        pic = QLabel()
        pic.setPixmap(theme.pixmap(icon, theme.ACCENT, 24))
        lay.addWidget(pic)
        col = QVBoxLayout()
        col.setSpacing(2)
        head = label(title)
        head.setStyleSheet("font-weight: 600;")
        col.addWidget(head)
        col.addWidget(label(text, "small", wrap=True))
        lay.addLayout(col, 1)
        state = label("", "small")
        lay.addWidget(state)
        btn = button("Permitir", None, "primary")
        btn.setFixedWidth(130)
        btn.clicked.connect(lambda: self._allow(kind))
        lay.addWidget(btn)
        self.rows[kind] = (state, btn)
        return box

    # -- ações -----------------------------------------------------------------
    def _allow(self, kind: int) -> None:
        status = mac.permission(kind)
        first = kind not in self._asked and status == mac.UNKNOWN
        self._asked.add(kind)
        mac.request_permission(kind)  # também coloca o programa na lista dos Ajustes do Sistema
        if kind in (mac.MICROPHONE, mac.CAMERA) and first:
            self.help.setText("Responda à pergunta do macOS que acabou de aparecer.")
        else:
            # o macOS só pergunta uma vez: daí em diante, abre direto a tela certa dos Ajustes
            if not first:
                mac.open_privacy_pane(kind)
            self.help.setText(f"Nos Ajustes do Sistema, ligue a chave ao lado de “{APP_NAME}” e volte para esta janela.")
        self.sync()

    def _finish(self) -> None:
        if self._needs_restart():
            self.accept()
            self.restart.emit()
        else:
            self.accept()

    # -- estado ----------------------------------------------------------------
    def _needs_restart(self) -> bool:
        return self._screen_fresh and mac.permission(mac.SCREEN) != mac.GRANTED

    def _poll(self) -> None:
        if mac.permission(mac.SCREEN) != mac.GRANTED and not self._screen_fresh and (self._check is None or self._check.isFinished()):
            self._check = _Check(self)
            self._check.result.connect(self._checked)
            self._check.start()
        self.sync()

    def _checked(self, status: int) -> None:
        self._screen_fresh = status == mac.GRANTED
        self.sync()

    def sync(self) -> None:
        for kind, (state, btn) in self.rows.items():
            ok = mac.permission(kind) == mac.GRANTED or (kind == mac.SCREEN and self._screen_fresh)
            btn.setVisible(not ok)
            btn.setText("Abrir Ajustes" if not ok and (kind in self._asked or mac.permission(kind) == mac.DENIED) else "Permitir")
            state.setText("Permitido" if ok else "")
            state.setStyleSheet(f"color: {theme.OK}; font-weight: 600;")
        screen = mac.permission(mac.SCREEN) == mac.GRANTED or self._screen_fresh
        self.go.setEnabled(screen)
        self.later.setVisible(not screen)
        if self._needs_restart():
            self.go.setText("Reabrir e começar")
            self.help.setText("Tudo certo. O macOS aplica a permissão de tela quando o programa é reaberto — basta um clique.")
        else:
            self.go.setText("Concluir")

    def showEvent(self, ev) -> None:
        super().showEvent(ev)
        self.timer.start()

    def done(self, code: int) -> None:
        self.timer.stop()
        if self._check is not None:
            self._check.wait(3000)
        super().done(code)
