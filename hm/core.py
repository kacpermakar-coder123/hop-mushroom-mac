"""Sciezki, zapis postepu, ustawienia, uruchamianie innych programow."""
import os, sys, json, subprocess
from pathlib import Path

FROZEN = getattr(sys, "frozen", False)

def app_dir() -> Path:
    """Folder, w ktorym lezy HopMushroom.exe (lub projekt w trybie developerskim)."""
    if FROZEN:
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent

def res_dir() -> Path:
    """Folder z zasobami (assets, Ikona.ico)."""
    if FROZEN and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return app_dir()

def asset(*parts) -> Path:
    return res_dir() / "assets" / Path(*parts)

def data_dir() -> Path:
    """Zapis tylko na PC: %APPDATA%\\CommandPromptGames\\HopMushroom."""
    base = os.environ.get("APPDATA")
    d = (Path(base) / "CommandPromptGames" / "HopMushroom") if base else (app_dir() / "userdata")
    try:
        d.mkdir(parents=True, exist_ok=True)
    except OSError:
        d = app_dir() / "userdata"
        d.mkdir(parents=True, exist_ok=True)
    return d

SETTINGS_FILE = "settings.json"
SAVE_FILE = "progress.json"

DEFAULT_SETTINGS = {
    "language": "pl",
    "resolution": "1280x720",   # lub "fullscreen"
    "sound": True,
    "volume": 70,
}
DEFAULT_SAVE = {
    "unlocked": 1,
    "coins": 0,
    "deaths": 0,
    "lives": 0,
    "chars": ["hop"],
    "char": "hop",
    "collected": {},     # {"12": [indeksy monet]}
    "completed": [],
    "secrets": [],       # numery poziomow z odnalezionym sekretem
    "attempts": {},
}
RESOLUTIONS = ["960x540", "1280x720", "1600x900", "1920x1080", "fullscreen"]

def read_json(path: Path, default: dict) -> dict:
    data = dict(default)
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            data.update(loaded)
    except Exception:
        pass
    return data

def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)

def load_settings() -> dict:
    s = read_json(data_dir() / SETTINGS_FILE, DEFAULT_SETTINGS)
    if s["resolution"] not in RESOLUTIONS:
        s["resolution"] = DEFAULT_SETTINGS["resolution"]
    s["volume"] = max(0, min(100, int(s.get("volume", 70))))
    return s

def save_settings(s: dict) -> None:
    write_json(data_dir() / SETTINGS_FILE, s)

def load_progress() -> dict:
    p = read_json(data_dir() / SAVE_FILE, DEFAULT_SAVE)
    p["unlocked"] = max(1, min(100, int(p["unlocked"])))
    return p

def save_progress(p: dict) -> None:
    write_json(data_dir() / SAVE_FILE, p)

def reset_progress() -> None:
    save_progress(dict(DEFAULT_SAVE, chars=["hop"], collected={}, completed=[], secrets=[], attempts={}))

# ---------- uruchamianie innych programow ----------
def _spawn(cmd) -> bool:
    try:
        subprocess.Popen(cmd, cwd=str(app_dir()), close_fds=True)
        return True
    except Exception:
        return False

def launch_settings() -> bool:
    exe = app_dir() / "HMSetting.exe"
    if exe.exists():
        return _spawn([str(exe)])
    py = app_dir() / "hm_setting.py"
    if py.exists():
        return _spawn([sys.executable, str(py)])
    return False

def find_setup() -> Path | None:
    for d in (app_dir(), app_dir().parent):
        p = d / "setup.exe"
        if p.exists():
            return p
    return None

def launch_setup() -> bool:
    """Przenosi do setup.exe (odinstaluj / napraw). Zwraca False gdy go brak."""
    p = find_setup()
    if p is None:
        return False
    return _spawn([str(p)])
