import os
import sys
import json
import ctypes
import subprocess
import threading
import time
import urllib.request
import webbrowser
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QSplashScreen, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QFont


def resource_path(rel_path: str) -> str:
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, rel_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), rel_path)


def app_dir() -> str:
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


HUB_QSS = """
QMainWindow, QWidget {
    background-color: #11100C;
    color: #FFFFFF;
    font-family: "Segoe UI", sans-serif;
}
QFrame#Card {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #231D0B, stop:1 #15130D);
    border: 2px solid #D4AF37;
    border-radius: 10px;
}
QFrame#Card:hover {
    border: 2px solid #00A86B;
}
QPushButton#LaunchBtn {
    background-color: #006847;
    color: #FFFFFF;
    border: 1.5px solid #D4AF37;
    border-radius: 6px;
    padding: 10px 18px;
    font-size: 11pt;
    font-weight: 700;
}
QPushButton#LaunchBtn:hover {
    background-color: #00855B;
    border: 1.5px solid #FFFFFF;
}
QPushButton#LaunchBtn:pressed {
    background-color: #D4AF37;
    color: #0D0D0D;
}
"""


class HalconesPCBHub(QMainWindow):
    update_available = pyqtSignal(str, str, str, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Halcones Dorados PCB — Suite CAM & CNC")
        self.setFixedSize(780, 480)
        self.update_available.connect(self._prompt_update)
        QTimer.singleShot(800, self._check_updates_auto)

        ico = resource_path(os.path.join("assets", "pcb_icon.ico"))
        if os.path.exists(ico):
            self.setWindowIcon(QIcon(ico))

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(24, 20, 24, 16)
        root.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        lbl_logo = QLabel()
        pix = QPixmap(resource_path(os.path.join("assets", "pcb_icon.png")))
        if not pix.isNull():
            lbl_logo.setPixmap(pix.scaled(72, 72, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        hdr.addWidget(lbl_logo)

        title_col = QVBoxLayout()
        lbl_title = QLabel("HALCONES DORADOS PCB")
        lbl_title.setStyleSheet("color: #E5B80B; font-size: 20pt; font-weight: 800; letter-spacing: 1px;")
        lbl_sub = QLabel("Suite Profesional para Generación de G-Code y Fresado / Perforado CNC")
        lbl_sub.setStyleSheet("color: #E5E5E5; font-size: 10pt;")
        title_col.addWidget(lbl_title)
        title_col.addWidget(lbl_sub)
        hdr.addLayout(title_col, 1)

        btn_upd = QPushButton("Buscar Actualizaciones")
        btn_upd.setStyleSheet(
            "QPushButton { background-color: #1C1910; color: #E5B80B; border: 1.5px solid #D4AF37; "
            "border-radius: 5px; padding: 6px 12px; font-weight: 700; }"
            "QPushButton:hover { background-color: #006847; color: #FFFFFF; }"
        )
        btn_upd.clicked.connect(self._check_updates)
        hdr.addWidget(btn_upd)
        root.addLayout(hdr)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setStyleSheet("background-color: #D4AF37; max-height: 2px;")
        root.addWidget(div)

        # Cards row
        cards = QHBoxLayout()
        cards.setSpacing(20)

        cards.addWidget(self._make_card(
            "Halcones Dorados G-CODE",
            "assets/gcode_icon.png",
            "Convierte archivos Gerber y Excellon en G-Code listo para tu CNC.\nIncluye aislamiento, taladrado y recorte de placa.",
            "Abrir G-CODE",
            self._launch_gcode
        ))

        cards.addWidget(self._make_card(
            "Halcones Dorados CNC",
            "assets/cnc_icon.png",
            "Controlador GRBL 1.1 con Sonda Z, Autonivelado Heightmap\ny Alineación por 4 Esquinas para PCBs chuecas.",
            "Abrir CNC",
            self._launch_cnc
        ))

        root.addLayout(cards, 1)

        # Footer
        lbl_foot = QLabel("POWER BY:  HUGO VH   |   TESVG (Club de Robótica)   |   ANTIGRAVITY IA   |   FLATCAM EVO")
        lbl_foot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_foot.setStyleSheet("color: #D4AF37; font-size: 9pt; font-weight: 700; padding-top: 4px;")
        root.addWidget(lbl_foot)

    def _make_card(self, title, icon_rel, desc, btn_text, callback):
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(10)

        lbl_ic = QLabel()
        lbl_ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pix = QPixmap(resource_path(icon_rel))
        if not pix.isNull():
            lbl_ic.setPixmap(pix.scaled(96, 96, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        lay.addWidget(lbl_ic)

        lbl_t = QLabel(title)
        lbl_t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_t.setStyleSheet("color: #E5B80B; font-size: 13pt; font-weight: 700;")
        lay.addWidget(lbl_t)

        lbl_d = QLabel(desc)
        lbl_d.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_d.setWordWrap(True)
        lbl_d.setStyleSheet("color: #DCDCDC; font-size: 9.5pt;")
        lay.addWidget(lbl_d, 1)

        btn = QPushButton(btn_text)
        btn.setObjectName("LaunchBtn")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(callback)
        lay.addWidget(btn)
        return card

    def _focus_window_by_prefix(self, prefix: str) -> bool:
        found = []
        user32 = ctypes.windll.user32
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def enum_cb(hwnd, lparam):
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buf, length + 1)
                    if buf.value.startswith(prefix):
                        found.append(hwnd)
                        return False
            return True

        user32.EnumWindows(WNDENUMPROC(enum_cb), 0)
        if found:
            user32.ShowWindow(found[0], 9)
            user32.SetForegroundWindow(found[0])
            return True
        return False

    def _launch_exe(self, candidates, name, win_prefix):
        if self._focus_window_by_prefix(win_prefix):
            return
        for p in candidates:
            if os.path.exists(p):
                subprocess.Popen([p], cwd=os.path.dirname(p))
                return
        QMessageBox.warning(
            self,
            "Halcones Dorados PCB",
            f"No se encontró el módulo '{name}'.\n\n"
            "Si descargaste el código fuente (.zip), recuerda instalar la versión completa usando\n"
            "Halcones_Dorados_PCB_Setup.exe desde GitHub Releases."
        )

    def _launch_gcode(self):
        base = app_dir()
        candidates = [os.path.join(base, "GCode", "Halcones_Dorados_GCODE.exe")]
        if not getattr(sys, 'frozen', False):
            candidates.append(os.path.abspath(os.path.join(base, "..", "Halcones_Dorados_PCB", "dist", "Halcones_Dorados_PCB", "GCode", "Halcones_Dorados_GCODE.exe")))
        self._launch_exe(candidates, "Halcones Dorados G-CODE", "Halcones Dorados G-CODE")

    def _launch_cnc(self):
        base = app_dir()
        candidates = [os.path.join(base, "CNC", "Halcones_Dorados_CNC.exe")]
        if not getattr(sys, 'frozen', False):
            candidates.append(os.path.abspath(os.path.join(base, "..", "Halcones_Dorados_CNC", "dist", "Halcones_Dorados_CNC", "Halcones_Dorados_CNC.exe")))
        self._launch_exe(candidates, "Halcones Dorados CNC", "Halcones Dorados CNC")

    def _read_update_config(self):
        cfg_path = resource_path(os.path.join("assets", "update_config.json"))
        cur_ver = "1.0.0"
        url = ""
        try:
            with open(cfg_path, "r", encoding="utf-8-sig") as f:
                cfg = json.load(f)
                cur_ver = cfg.get("current_version", "1.0.0")
                url = cfg.get("update_manifest_url", "").strip()
        except Exception:
            pass
        return cur_ver, url

    def _prompt_update(self, cur_ver: str, latest: str, dl_url: str, notes: str):
        res = QMessageBox.question(
            self,
            "Nueva versión disponible",
            f"Versión actual: v{cur_ver}\nNueva versión: v{latest}\n\n{notes}\n\n¿Deseas descargar la actualización ahora?"
        )
        if res == QMessageBox.StandardButton.Yes:
            webbrowser.open(dl_url)

    def _check_updates_auto(self):
        cur_ver, url = self._read_update_config()
        if not url:
            return

        def worker():
            try:
                with urllib.request.urlopen(url, timeout=6) as resp:
                    data = json.loads(resp.read().decode("utf-8-sig"))
                latest = data.get("version", cur_ver)
                dl_url = data.get("url", "")
                notes = data.get("notes", "")
                if latest != cur_ver and dl_url:
                    self.update_available.emit(cur_ver, latest, dl_url, notes)
            except Exception:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def _check_updates(self):
        cur_ver, url = self._read_update_config()

        if not url:
            QMessageBox.information(
                self,
                "Actualizaciones — Halcones Dorados PCB",
                f"Versión instalada: v{cur_ver}\n\n"
                "El canal de actualizaciones en línea aún no tiene una URL configurada.\n"
                "Cuando publiques tus nuevas versiones en GitHub Releases o un servidor,\n"
                "solo coloca la URL de tu version.json en 'assets/update_config.json'."
            )
            return

        try:
            with urllib.request.urlopen(url, timeout=6) as resp:
                data = json.loads(resp.read().decode("utf-8-sig"))
            latest = data.get("version", cur_ver)
            dl_url = data.get("url", "")
            notes = data.get("notes", "")
            if latest != cur_ver and dl_url:
                self._prompt_update(cur_ver, latest, dl_url, notes)
            else:
                QMessageBox.information(self, "Actualizaciones", f"Ya tienes la última versión (v{cur_ver}).")
        except Exception as e:
            QMessageBox.warning(self, "Actualizaciones", f"No se pudo conectar al servidor de actualizaciones:\n{e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(HUB_QSS)

    sp_pix = QPixmap(resource_path(os.path.join("assets", "splash.png")))
    splash = None
    if not sp_pix.isNull():
        splash = QSplashScreen(sp_pix)
        splash.show()
        app.processEvents()
        time.sleep(1.5)

    win = HalconesPCBHub()
    win.show()
    if splash:
        splash.finish(win)
    sys.exit(app.exec())
