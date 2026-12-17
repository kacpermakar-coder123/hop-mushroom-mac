"""HMSetting - osobny program ustawien HOP MUSHROOM (Command Prompt Games)."""
import sys, random
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QComboBox,
                               QCheckBox, QSlider, QPushButton, QDialog, QLineEdit, QMessageBox, QFrame)
from hm import core
from hm.i18n import LANGS, CODES, tr

QSS = """
QWidget { background: #141c38; color: #ffffff; font-family: 'Segoe UI', 'Microsoft YaHei UI', Arial; font-size: 15px; }
QLabel#title { font-size: 22px; font-weight: 700; color: #ffd84a; }
QLabel#sub { color: #9fb0e8; font-size: 12px; }
QLabel#ok { color: #58d27a; font-weight: 600; }
QLabel#bad { color: #ff7a85; font-weight: 600; }
QFrame#line { background: #2c3a6e; max-height: 2px; min-height: 2px; }
QComboBox { background: #1f2b52; border: 2px solid #5a6bd8; border-radius: 8px; padding: 6px 10px; min-height: 24px; }
QComboBox QAbstractItemView { background: #1f2b52; selection-background-color: #5a6bd8; border: 1px solid #5a6bd8; }
QCheckBox { spacing: 10px; }
QCheckBox::indicator { width: 22px; height: 22px; border-radius: 6px; border: 2px solid #5a6bd8; background: #1f2b52; }
QCheckBox::indicator:checked { background: #58d27a; border-color: #58d27a; }
QSlider::groove:horizontal { height: 8px; background: #2c3a6e; border-radius: 4px; }
QSlider::sub-page:horizontal { background: #5a6bd8; border-radius: 4px; }
QSlider::handle:horizontal { background: #ffffff; width: 20px; margin: -7px 0; border-radius: 10px; }
QPushButton { background: #4f62d6; border: 2px solid #c9d2ff; border-radius: 10px; padding: 9px 14px; font-weight: 700; min-height: 24px; }
QPushButton:hover { background: #6578ee; }
QPushButton:pressed { background: #3e4fb8; }
QPushButton#danger { background: #c9404f; border-color: #ffc2c8; }
QPushButton#danger:hover { background: #e2525f; }
QPushButton#repair { background: #2d3a6a; border-color: #7f93d6; }
QPushButton#repair:hover { background: #3b4a82; }
QLineEdit { background: #1f2b52; border: 2px solid #5a6bd8; border-radius: 8px; padding: 6px 10px; font-size: 20px; }
"""

class ResetDialog(QDialog):
    """Zadanie matematyczne (suma do 200) -> 10 s odliczania -> reset pamieci gry."""
    def __init__(self, parent, lang):
        super().__init__(parent)
        self.lang = lang
        self.setWindowTitle(tr(lang, "reset"))
        self.setFixedSize(420, 270)
        self.a = random.randint(20, 120); self.b = random.randint(10, 200 - self.a)
        self.left = 10
        lay = QVBoxLayout(self); lay.setContentsMargins(24, 20, 24, 20); lay.setSpacing(12)
        self.info = QLabel(tr(lang, "reset_task")); self.info.setAlignment(Qt.AlignCenter); self.info.setWordWrap(True)
        self.task = QLabel(f"{self.a} + {self.b} = ?"); self.task.setObjectName("title"); self.task.setAlignment(Qt.AlignCenter)
        self.edit = QLineEdit(); self.edit.setAlignment(Qt.AlignCenter); self.edit.setPlaceholderText(tr(lang, "answer"))
        self.edit.returnPressed.connect(self.check)
        self.msg = QLabel(""); self.msg.setAlignment(Qt.AlignCenter); self.msg.setObjectName("bad")
        row = QHBoxLayout(); row.setSpacing(12)
        self.ok = QPushButton("OK"); self.ok.clicked.connect(self.check)
        self.cancel = QPushButton(tr(lang, "cancel")); self.cancel.clicked.connect(self.reject)
        row.addWidget(self.ok); row.addWidget(self.cancel)
        for w in (self.info, self.task, self.edit, self.msg): lay.addWidget(w)
        lay.addLayout(row)
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick)

    def check(self):
        try:
            good = int(self.edit.text().strip()) == self.a + self.b
        except ValueError:
            good = False
        if not good:
            self.msg.setText(tr(self.lang, "wrong")); self.edit.clear(); return
        self.edit.setEnabled(False); self.ok.setEnabled(False); self.task.setText("")
        self.info.setText(""); self.msg.setObjectName("bad"); self.msg.setStyleSheet("font-size: 22px;")
        self.msg.setText(tr(self.lang, "reset_wait", n=self.left)); self.timer.start(1000)

    def tick(self):
        self.left -= 1
        if self.left <= 0:
            self.timer.stop(); core.reset_progress(); self.accept()
        else:
            self.msg.setText(tr(self.lang, "reset_wait", n=self.left))

class Settings(QWidget):
    def __init__(self):
        super().__init__()
        self.s = core.load_settings()
        self.lang = self.s["language"]
        ico = core.res_dir() / "Ikona.ico"
        if ico.exists(): self.setWindowIcon(QIcon(str(ico)))
        self.setFixedSize(480, 590)
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 24, 30, 24); lay.setSpacing(12)
        self.title = QLabel(); self.title.setObjectName("title"); self.title.setAlignment(Qt.AlignCenter)
        sub = QLabel("Command Prompt Games"); sub.setObjectName("sub"); sub.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.title); lay.addWidget(sub); lay.addWidget(self.line())
        grid = QGridLayout(); grid.setHorizontalSpacing(16); grid.setVerticalSpacing(14); grid.setColumnStretch(1, 1)
        self.l_lang, self.l_res, self.l_vol = QLabel(), QLabel(), QLabel()
        self.lang_box = QComboBox()
        for code, name in LANGS: self.lang_box.addItem(name, code)
        self.lang_box.setCurrentIndex(CODES.index(self.lang) if self.lang in CODES else 0)
        self.res_box = QComboBox()
        self.sound = QCheckBox()
        self.sound.setChecked(bool(self.s["sound"]))
        self.vol = QSlider(Qt.Horizontal); self.vol.setRange(0, 100); self.vol.setValue(int(self.s["volume"]))
        self.vol_lbl = QLabel(f"{self.vol.value()}%"); self.vol_lbl.setMinimumWidth(46); self.vol_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.vol.valueChanged.connect(lambda v: self.vol_lbl.setText(f"{v}%"))
        vrow = QHBoxLayout(); vrow.addWidget(self.vol, 1); vrow.addWidget(self.vol_lbl)
        grid.addWidget(self.l_lang, 0, 0); grid.addWidget(self.lang_box, 0, 1)
        grid.addWidget(self.l_res, 1, 0); grid.addWidget(self.res_box, 1, 1)
        grid.addWidget(self.sound, 2, 0, 1, 2)
        grid.addWidget(self.l_vol, 3, 0); grid.addLayout(vrow, 3, 1)
        lay.addLayout(grid)
        self.status = QLabel(""); self.status.setObjectName("ok"); self.status.setAlignment(Qt.AlignCenter); self.status.setMinimumHeight(22)
        lay.addSpacing(4); lay.addWidget(self.status)
        self.btn_save = QPushButton(); self.btn_save.clicked.connect(self.save)
        self.btn_reset = QPushButton(); self.btn_reset.setObjectName("danger"); self.btn_reset.clicked.connect(self.reset)
        lay.addWidget(self.btn_save); lay.addWidget(self.line()); lay.addWidget(self.btn_reset)
        self.btn_repair = QPushButton(); self.btn_repair.setObjectName("repair"); self.btn_repair.clicked.connect(self.repair)
        lay.addWidget(self.btn_repair); lay.addStretch(1)
        self.lang_box.currentIndexChanged.connect(self.on_lang)
        self.retranslate()
        self.setStyleSheet(QSS)

    def line(self):
        f = QFrame(); f.setObjectName("line"); return f

    def T(self, k, **kw): return tr(self.lang, k, **kw)

    def on_lang(self):
        self.lang = self.lang_box.currentData(); self.retranslate()

    def retranslate(self):
        self.setWindowTitle("HMSetting - " + self.T("settings"))
        self.title.setText(self.T("set_title"))
        self.l_lang.setText(self.T("language")); self.l_res.setText(self.T("resolution")); self.l_vol.setText(self.T("volume"))
        self.sound.setText(self.T("sound"))
        cur = self.res_box.currentData() or self.s["resolution"]
        self.res_box.blockSignals(True); self.res_box.clear()
        for r in core.RESOLUTIONS:
            self.res_box.addItem(self.T("fullscreen") if r == "fullscreen" else r.replace("x", " × "), r)
        self.res_box.setCurrentIndex(core.RESOLUTIONS.index(cur) if cur in core.RESOLUTIONS else 1)
        self.res_box.blockSignals(False)
        self.btn_save.setText(self.T("save")); self.btn_reset.setText(self.T("reset")); self.btn_repair.setText(self.T("repair"))
        self.status.setText("")

    def save(self):
        self.s = {"language": self.lang_box.currentData(), "resolution": self.res_box.currentData(),
                  "sound": self.sound.isChecked(), "volume": self.vol.value()}
        core.save_settings(self.s); self.lang = self.s["language"]
        self.status.setText("✔ " + self.T("saved")); QTimer.singleShot(2500, lambda: self.status.setText(""))

    def reset(self):
        dlg = ResetDialog(self, self.lang)
        if dlg.exec() == QDialog.Accepted:
            self.status.setText("✔ " + self.T("reset_done"))

    def repair(self):
        """Odinstaluj / napraw: bez potwierdzenia przenosi do setup.exe."""
        if not core.launch_setup():
            QMessageBox.warning(self, "HMSetting", self.T("setup_missing"))

def main():
    app = QApplication(sys.argv)
    w = Settings(); w.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
