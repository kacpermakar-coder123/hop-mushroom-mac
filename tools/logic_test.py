import os, sys
os.environ["QT_QPA_PLATFORM"] = "offscreen"; os.environ["APPDATA"] = "/tmp/hm_appdata2"
import shutil; shutil.rmtree("/tmp/hm_appdata2", ignore_errors=True)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtWidgets import QApplication
import main as M
from hm import physics as ph, core
app = QApplication([]); g = M.Game(); app.processEvents()
def run(n=120):
    for _ in range(n): g.sim(M.FIXED_DT)
def put(tx, ty):
    g.player.x, g.player.y = ph.Level.stand_pos(tx, ty); g.player.vx = g.player.vy = 0; g.player.inv = 0

# 1. start, moving right, jumping
g.start_level(1); g.player.inv = 0
g.keys.add(M.Qt.Key_Right); x0 = g.player.x; run(60); assert g.player.x > x0 + 100, "ruch"
g.jump_pressed = True; g.keys.add(M.Qt.Key_Space); run(10); assert g.player.vy < 0 or not g.player.on_ground, "skok"
g.keys.clear(); run(120)
# 2. smierc na kolcach -> licznik, respawn
lv = g.lv; spikes = [(x, y) for y, r in enumerate(lv.grid) for x, c in enumerate(r) if c == "^"]
sx, sy = spikes[0]; put(sx, sy); run(5); assert g.dead_t > 0 and g.prog["deaths"] == 1, "smierc"
run(120); assert g.dead_t <= 0 and abs(g.player.x - lv.spawn[0]) < 1, "respawn"
# 3. extra zycie chroni
g.prog["lives"] = 2; g.player.inv = 0; put(sx, sy); run(5)
assert g.prog["lives"] == 1 and g.prog["deaths"] == 1 and g.dead_t <= 0, "zycie"
# 4. przepasc
g.player.inv = 0; g.player.y = 700; run(3); assert g.prog["lives"] == 0 and g.player.y < 600, "przepasc+zycie"
# 5. monety + checkpoint
g.start_level(12); lv = g.lv; c = lv.coin_list[0]; put(*c); g.player.y -= 0; run(3)
assert g.pending, "moneta"
k = lv.checkpoints[0]; put(*k); run(3); assert g.cp_tile == k and not g.pending and g.prog["coins"] >= 1, "checkpoint"
cp = g.cp_pos; put(*[(x, y) for y, r in enumerate(lv.grid) for x, cc in enumerate(r) if cc == "^"][0]); run(3); run(120)
assert abs(g.player.x - cp[0]) < 1, "respawn na checkpoincie"
# 6. sekret
fy = [(x, y) for y, r in enumerate(lv.grid) for x, cc in enumerate(r) if cc == "F"]
before = g.prog["coins"]
if fy:
    put(*fy[0]); g.player.y += 8; run(3); assert g.n in g.prog["secrets"] and g.prog["coins"] == before + 10, "sekret"
# 7. wygrana
ex, ey = lv.exit; put(ex, ey); run(3); assert g.state == "done" and g.prog["unlocked"] == 13 and 12 in g.prog["completed"], "wygrana"
# 8. zapis na dysku
d = core.load_progress(); assert d["unlocked"] == 13 and d["deaths"] >= 2, "zapis"
# 9. sklep
g.prog["coins"] = 500; g.shop_char(1); assert "rubin" in g.prog["chars"] and g.prog["char"] == "rubin"; g.shop_life(); assert g.prog["lives"] >= 1
# 10. wszystkie poziomy ladowalne i renderowalne
for n in range(1, 101):
    g.start_level(n); g.grab()
print("OK: logika gry dziala; poziomow:", 100)
