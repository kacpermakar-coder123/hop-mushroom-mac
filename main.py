"""HOP MUSHROOM - Command Prompt Games. Gra platformowa 2D (Windows, PySide6)."""
import sys, math, random
from PySide6.QtCore import Qt, QTimer, QElapsedTimer, QRectF, QPointF, QEvent
from PySide6.QtGui import QPainter, QIcon, QPainterPath, QFontMetrics, QColor, QPen, QBrush
from PySide6.QtWidgets import QApplication, QWidget

from hm import core, levels, physics as ph, render as R
from hm.audio import Sfx
from hm.i18n import tr, world_name

W, H = R.W, R.H
LIFE_PRICE, LIFE_MAX = 25, 9
FIXED_DT = 1 / 120

class Game(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = core.load_settings()
        self.prog = core.load_progress()
        self.lang = self.settings["language"]
        self.sfx = Sfx(self.settings["sound"], self.settings["volume"])
        self.state = "menu"
        self.sel = 0
        self.lv_sel = min(self.prog["unlocked"], 100) - 1
        self.keys = set()
        self.jump_pressed = False
        self.t = 0.0
        self.toasts = []
        self.particles = []
        self.items = []
        self.confirm_kind = None
        self.bg_cache = {}
        self.lv = None
        self.static = None
        self.scale, self.ox, self.oy = 1.0, 0.0, 0.0
        self.setWindowTitle("Hop Mushroom - Command Prompt Games")
        ico = core.res_dir() / "Ikona.ico"
        if ico.exists():
            self.setWindowIcon(QIcon(str(ico)))
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.apply_window()
        self.clock = QElapsedTimer(); self.clock.start()
        self.acc = 0.0
        self.timer = QTimer(self); self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.tick); self.timer.start(15)

    # ------------------------------------------------------------ okno / ustawienia
    def T(self, key, **kw):
        return tr(self.lang, key, **kw)

    def apply_window(self):
        res = self.settings["resolution"]
        if res == "fullscreen":
            self.setMinimumSize(0, 0); self.setMaximumSize(16777215, 16777215)
            self.showFullScreen()
            return
        w, h = (int(v) for v in res.split("x"))
        scr = QApplication.primaryScreen().availableGeometry()
        k = min(1.0, (scr.width() - 40) / w, (scr.height() - 90) / h)
        w, h = int(w * k), int(h * k)
        if self.isFullScreen():
            self.showNormal()
        self.setFixedSize(w, h)
        self.show()

    def reload_settings(self):
        new = core.load_settings()
        old_res = self.settings["resolution"]
        self.settings = new
        self.lang = new["language"]
        self.sfx.configure(new["sound"], new["volume"])
        if new["resolution"] != old_res:
            self.apply_window()
        prog = core.load_progress()
        if self.state in ("play", "pause", "done", "dying") and (prog["unlocked"] < self.prog["unlocked"] or prog["deaths"] < self.prog["deaths"]):
            self.state = "menu"; self.sel = 0
        self.prog = prog

    def event(self, e):
        if e.type() == QEvent.WindowActivate:
            self.reload_settings()
        return super().event(e)

    def closeEvent(self, e):
        core.save_progress(self.prog)
        super().closeEvent(e)

    # ------------------------------------------------------------ poziomy
    def start_level(self, n):
        n = max(1, min(100, n))
        self.n = n
        self.lv = levels.load_level(n)
        bi = levels.world_of(n)
        self.bi = bi
        if getattr(self, "_static_n", None) != n:
            self.static = R.make_static(self.lv, bi); self._static_n = n
        if bi not in self.bg_cache:
            self.bg_cache = {bi: R.make_background(bi)}
        self.bg = self.bg_cache[bi]
        self.dyn = {}
        for ty, row in enumerate(self.lv.grid):
            for tx, ch in enumerate(row):
                if ch in "oiKEct":
                    self.dyn.setdefault(tx, []).append((ty, ch))
        self.collected = set(self.prog["collected"].get(str(n), []))
        self.pending = set()
        self.cp_pos = self.lv.spawn
        self.cp_tile = None
        self.level_deaths = 0
        self.level_coins = 0
        self.revealed_keep = set()
        self.prog["attempts"][str(n)] = self.prog["attempts"].get(str(n), 0) + 1
        self.spawn_player()
        self.cam = max(0.0, min(self.lv.w * ph.TILE - W, self.player.x - W * 0.3))
        self.banner = 2.4
        self.hint = 6.0 if n <= 3 else 0.0
        self.particles = []
        self.state = "play"
        core.save_progress(self.prog)

    def spawn_player(self):
        keep = getattr(getattr(self, "world", None), "revealed", set()) if getattr(self, "world", None) and self.world.lv is self.lv else set()
        self.world = ph.World(self.lv)
        self.world.revealed = set(keep)
        x, y = self.cp_pos
        self.player = ph.Player(x, y)
        self.safe = (x, y); self.safe_t = 0.0
        self.dead_t = 0.0
        self.player.inv = 0.8

    def commit_coins(self):
        if self.pending:
            self.prog["coins"] += len(self.pending)
            self.level_coins += len(self.pending)
            self.collected |= self.pending
            self.prog["collected"][str(self.n)] = sorted(self.collected)
            self.pending = set()
            core.save_progress(self.prog)

    def toast(self, s, ttl=2.2):
        self.toasts.append([s, ttl])

    def burst(self, x, y, color, n=18, speed=220):
        for _ in range(n):
            a = random.uniform(0, 6.283); v = random.uniform(40, speed)
            self.particles.append([x, y, math.cos(a) * v, math.sin(a) * v - 80, random.uniform(0.4, 0.9), color])

    # ------------------------------------------------------------ petla
    def tick(self):
        dt = min(0.05, self.clock.restart() / 1000.0)
        self.t += dt
        for tt in self.toasts:
            tt[1] -= dt
        self.toasts = [x for x in self.toasts if x[1] > 0]
        for q in self.particles:
            q[0] += q[2] * dt; q[1] += q[3] * dt; q[3] += 700 * dt; q[4] -= dt
        self.particles = [q for q in self.particles if q[4] > 0]
        if self.state == "play":
            self.banner = max(0.0, self.banner - dt); self.hint = max(0.0, self.hint - dt)
            self.acc += dt
            n = 0
            while self.acc >= FIXED_DT and n < 12:
                self.sim(FIXED_DT); self.acc -= FIXED_DT; n += 1
                if self.state != "play":
                    break
            if self.state == "play":
                tgt = self.player.x + ph.PW / 2 - W * 0.42
                tgt = max(0.0, min(self.lv.w * ph.TILE - W, tgt))
                self.cam += (tgt - self.cam) * min(1.0, dt * 9)
        self.update()

    def sim(self, dt):
        w, p, lv = self.world, self.player, self.lv
        if self.dead_t > 0:
            self.dead_t -= dt
            if self.dead_t <= 0:
                self.spawn_player()
            return
        kl = self.keys
        left = Qt.Key_Left in kl or Qt.Key_A in kl
        right = Qt.Key_Right in kl or Qt.Key_D in kl
        held = Qt.Key_Space in kl or Qt.Key_Up in kl or Qt.Key_W in kl
        pressed = self.jump_pressed; self.jump_pressed = False
        ev = ph.step(w, p, dt, left, right, held, pressed)
        w.update(dt, p)
        for e in ev:
            if e in ("jump", "bounce", "land"):
                if e != "land":
                    self.sfx.play(e)
                if e == "bounce":
                    self.burst(p.x + ph.PW / 2, p.y + ph.PH, "#c89a5a", 10, 160)
        if "dead" in ev or "pit" in ev:
            self.die("pit" if "pit" in ev else "dead")
            return
        # bezpieczna pozycja
        if p.on_ground and w.tile(int((p.x + ph.PW / 2) // ph.TILE), int((p.y + ph.PH + 1) // ph.TILE)) in "#=":
            self.safe_t += dt
            if self.safe_t > 0.3:
                self.safe = (p.x, p.y)
        else:
            self.safe_t = 0.0
        # kafelki wokol gracza
        x0, x1 = int(p.x // ph.TILE) - 1, int((p.x + ph.PW) // ph.TILE) + 1
        y0, y1 = int(p.y // ph.TILE) - 1, int((p.y + ph.PH) // ph.TILE) + 1
        pc = (p.x + ph.PW / 2, p.y + ph.PH / 2)
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                ch = w.tile(tx, ty)
                if ch in "oi":
                    idx = lv.coin_index.get((tx, ty))
                    if idx is not None and idx not in self.collected and idx not in self.pending:
                        cx, cy = tx * ph.TILE + 18, ty * ph.TILE + 18
                        if (cx - pc[0]) ** 2 + (cy - pc[1]) ** 2 < 24 ** 2:
                            self.pending.add(idx); self.sfx.play("coin"); self.burst(cx, cy, "#ffd23f", 6, 120)
                elif ch in "Fh" and ph._overlap((p.x, p.y, ph.PW, ph.PH), (tx * ph.TILE, ty * ph.TILE, ph.TILE, ph.TILE)):
                    self.try_reveal(tx, ty)
                elif ch == "K" and (tx, ty) != self.cp_tile and ph._overlap((p.x, p.y, ph.PW, ph.PH), (tx * ph.TILE, ty * ph.TILE, ph.TILE, ph.TILE)):
                    self.cp_tile = (tx, ty); self.cp_pos = ph.Level.stand_pos(tx, ty)
                    self.commit_coins(); self.sfx.play("checkpoint"); self.toast(self.T("checkpoint"))
                elif ch == "i" and ph._overlap((p.x, p.y, ph.PW, ph.PH), (tx * ph.TILE, ty * ph.TILE, ph.TILE, ph.TILE)):
                    self.try_reveal(tx, ty)
        ex, ey = lv.exit
        if ph._overlap((p.x, p.y, ph.PW, ph.PH), (ex * ph.TILE + 4, (ey - 1) * ph.TILE, ph.TILE - 8, ph.TILE * 2)):
            self.win()

    def try_reveal(self, tx, ty):
        if self.world.reveal(tx, ty) and self.n not in self.prog["secrets"]:
            self.prog["secrets"].append(self.n); self.prog["coins"] += 10; self.level_coins += 10
            core.save_progress(self.prog); self.sfx.play("secret"); self.toast(self.T("secret"), 3.0)

    def die(self, kind):
        p = self.player
        if self.prog["lives"] > 0:
            self.prog["lives"] -= 1; core.save_progress(self.prog)
            if kind == "pit":
                p.x, p.y = self.safe; p.vx = p.vy = 0.0
            else:
                p.vy = ph.BOUNCE * 0.8; p.vx = -p.face * 120.0
            p.inv = 1.8
            self.sfx.play("bounce"); self.toast("-1 ♥", 1.4)
            self.burst(p.x + 11, p.y + 16, "#ff4d5e", 12, 200)
        else:
            self.prog["deaths"] += 1; self.level_deaths += 1
            core.save_progress(self.prog)
            self.sfx.play("death")
            self.burst(p.x + 11, p.y + 16, R.char_by_id(self.prog["char"])["shirt"], 26, 320)
            self.dead_t = 0.75
            self.pending = set()

    def win(self):
        self.commit_coins()
        if self.n not in self.prog["completed"]:
            self.prog["completed"].append(self.n)
        self.prog["unlocked"] = max(self.prog["unlocked"], min(100, self.n + 1))
        core.save_progress(self.prog)
        self.sfx.play("win")
        self.state = "done"; self.sel = 0
        self.burst(self.player.x + 11, self.player.y, "#ffd23f", 30, 300)

    # ------------------------------------------------------------ uklad przyciskow
    def vlayout(self, labels_acts, y0, w=380, h=46, gap=12):
        x = (W - w) / 2
        return [dict(rect=QRectF(x, y0 + i * (h + gap), w, h), label=l, act=a, enabled=True) for i, (l, a) in enumerate(labels_acts)]

    def build_items(self):
        s = self.state
        T = self.T
        if s == "menu":
            return self.vlayout([(T("play"), lambda: self.start_level(self.prog["unlocked"])),
                                 (T("levels"), lambda: self.goto("levels")),
                                 (T("shop"), lambda: self.goto("shop")),
                                 (T("settings"), self.open_settings),
                                 (T("quit"), lambda: self.ask("quit"))], 214)
        if s == "pause":
            return self.vlayout([(T("resume"), lambda: self.set_state("play")),
                                 (T("restart"), lambda: self.start_level(self.n)),
                                 (T("settings"), self.open_settings),
                                 (T("main_menu"), lambda: self.ask("menu"))], 158, w=320)
        if s == "done":
            its = [(T("next"), lambda: self.start_level(self.n + 1))] if self.n < 100 else []
            its += [(T("levels"), lambda: self.goto("levels")), (T("main_menu"), lambda: self.goto("menu"))]
            return self.vlayout(its, 268, w=300, h=44, gap=10)
        if s == "confirm":
            return [dict(rect=QRectF(290, 296, 180, 46), label=T("yes"), act=self.confirm_yes, enabled=True),
                    dict(rect=QRectF(490, 296, 180, 46), label=T("no"), act=self.confirm_no, enabled=True)]
        if s == "levels":
            its = []
            x0, y0, cw, ch, gx, gy = 276, 76, 62, 34, 4, 4
            for i in range(100):
                r, c = divmod(i, 10)
                n = i + 1
                its.append(dict(rect=QRectF(x0 + c * (cw + gx), y0 + r * (ch + gy), cw, ch), label=str(n), n=n,
                                act=(lambda n=n: self.pick_level(n)), enabled=n <= self.prog["unlocked"]))
            its.append(dict(rect=QRectF((W - 240) / 2, 482, 240, 44), label=T("back"), act=lambda: self.goto("menu"), enabled=True))
            return its
        if s == "shop":
            its = []
            cw, chh, gap = 250, 136, 20
            x0 = (W - (3 * cw + 2 * gap)) / 2
            for i, ch in enumerate(R.CHARS):
                r, c = divmod(i, 3)
                its.append(dict(rect=QRectF(x0 + c * (cw + gap), 84 + r * (chh + 12), cw, chh), label=ch["id"], act=(lambda i=i: self.shop_char(i)), enabled=True, ch=ch))
            its.append(dict(rect=QRectF(x0, 84 + 2 * (chh + 12), 3 * cw + 2 * gap, 54), label="life", act=self.shop_life, enabled=True))
            its.append(dict(rect=QRectF((W - 240) / 2, 484, 240, 44), label=self.T("back"), act=lambda: self.goto("menu"), enabled=True))
            return its
        return []

    def set_state(self, s):
        self.state = s
        if s == "play":
            self.keys.clear(); self.acc = 0.0
            self.clock.restart()

    def goto(self, s):
        self.sfx.play("click")
        self.state = s; self.sel = 0
        if s == "levels":
            self.lv_sel = min(self.prog["unlocked"], 100) - 1; self.sel = self.lv_sel
        if s == "menu":
            self.keys.clear()

    def ask(self, kind):
        self.confirm_kind = kind; self.prev_state = self.state; self.state = "confirm"; self.sel = 1

    def confirm_yes(self):
        if self.confirm_kind == "quit":
            self.close(); QApplication.quit()
        else:
            self.goto("menu")

    def confirm_no(self):
        self.state = self.prev_state; self.sel = 0

    def pick_level(self, n):
        if n <= self.prog["unlocked"]:
            self.sfx.play("click"); self.start_level(n)
        else:
            self.toast(self.T("locked"), 1.2)

    def open_settings(self):
        self.sfx.play("click")
        if not core.launch_settings():
            self.toast("HMSetting.exe ?", 2.0)

    def shop_char(self, i):
        ch = R.CHARS[i]
        if ch["id"] in self.prog["chars"]:
            self.prog["char"] = ch["id"]; self.sfx.play("click")
        elif self.prog["coins"] >= ch["price"]:
            self.prog["coins"] -= ch["price"]; self.prog["chars"].append(ch["id"]); self.prog["char"] = ch["id"]
            self.sfx.play("secret")
        else:
            self.toast(self.T("no_coins"), 1.5); return
        core.save_progress(self.prog)

    def shop_life(self):
        if self.prog["lives"] >= LIFE_MAX:
            return
        if self.prog["coins"] >= LIFE_PRICE:
            self.prog["coins"] -= LIFE_PRICE; self.prog["lives"] += 1; self.sfx.play("checkpoint"); core.save_progress(self.prog)
        else:
            self.toast(self.T("no_coins"), 1.5)

    # ------------------------------------------------------------ wejscie
    def nav(self, dx, dy):
        s = self.state
        n = len(self.items)
        if s in ("menu", "pause", "done"):
            self.sel = (self.sel + dy + dx) % n
        elif s == "confirm":
            self.sel = (self.sel + dx + dy) % 2
        elif s == "levels":
            back = 100
            if self.sel == back:
                if dy < 0: self.sel = self.lv_sel
                return
            c = self.sel + dx + dy * 10
            if dy > 0 and c >= 100: self.sel = back; return
            if 0 <= c < 100: self.sel = c; self.lv_sel = c
        elif s == "shop":
            i = self.sel
            if i < 6:
                r, c = divmod(i, 3)
                if dx: c = max(0, min(2, c + dx))
                if dy > 0: r += 1
                if dy < 0: r = max(0, r - 1)
                self.sel = 6 if r >= 2 else r * 3 + c
            elif i == 6:
                if dy < 0: self.sel = 3
                elif dy > 0: self.sel = 7
            else:
                if dy < 0: self.sel = 6
        self.sfx.play("click") if s != "play" else None

    def keyPressEvent(self, e):
        k = e.key()
        s = self.state
        if s == "play":
            if e.isAutoRepeat():
                return
            if k == Qt.Key_Escape:
                self.state = "pause"; self.sel = 0; return
            if k in (Qt.Key_Space, Qt.Key_Up, Qt.Key_W):
                self.jump_pressed = True
            self.keys.add(k)
            return
        self.items = self.build_items()
        if k == Qt.Key_Escape:
            if s == "menu": self.ask("quit")
            elif s in ("levels", "shop"): self.goto("menu")
            elif s == "pause": self.set_state("play")
            elif s == "confirm": self.confirm_no()
            return
        if k in (Qt.Key_Left, Qt.Key_A): self.nav(-1, 0)
        elif k in (Qt.Key_Right, Qt.Key_D): self.nav(1, 0)
        elif k in (Qt.Key_Up, Qt.Key_W): self.nav(0, -1)
        elif k in (Qt.Key_Down, Qt.Key_S): self.nav(0, 1)
        elif k in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space) and not e.isAutoRepeat():
            if 0 <= self.sel < len(self.items):
                it = self.items[self.sel]
                if it["enabled"] or s == "levels": it["act"]()

    def keyReleaseEvent(self, e):
        self.keys.discard(e.key())

    def focusOutEvent(self, e):
        self.keys.clear()
        if self.state == "play":
            self.state = "pause"; self.sel = 0
        super().focusOutEvent(e)

    def to_logical(self, pos):
        return QPointF((pos.x() - self.ox) / self.scale, (pos.y() - self.oy) / self.scale)

    def mouseMoveEvent(self, e):
        if self.state == "play":
            return
        pt = self.to_logical(e.position())
        for i, it in enumerate(self.build_items()):
            if it["rect"].contains(pt):
                if i != self.sel:
                    self.sel = i
                    if self.state == "levels" and i < 100: self.lv_sel = i
                break

    def mousePressEvent(self, e):
        if self.state == "play" or e.button() != Qt.LeftButton:
            return
        pt = self.to_logical(e.position())
        for i, it in enumerate(self.build_items()):
            if it["rect"].contains(pt):
                self.sel = i
                it["act"]()
                break

    # ------------------------------------------------------------ rysowanie
    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
        p.fillRect(self.rect(), QColor("#000000"))
        self.scale = min(self.width() / W, self.height() / H)
        self.ox = (self.width() - W * self.scale) / 2; self.oy = (self.height() - H * self.scale) / 2
        p.translate(self.ox, self.oy); p.scale(self.scale, self.scale)
        p.setClipRect(QRectF(0, 0, W, H))
        s = self.state
        self.items = self.build_items()
        if s == "menu": self.draw_menu(p)
        elif s == "levels": self.draw_levels(p)
        elif s == "shop": self.draw_shop(p)
        else:
            self.draw_play(p)
            if s == "pause": self.draw_pause(p)
            elif s == "done": self.draw_done(p)
            elif s == "confirm": self.draw_confirm(p)
        self.draw_toasts(p)
        p.end()

    def menu_bg(self, p, bi=0):
        if bi not in self.bg_cache:
            self.bg_cache = {bi: R.make_background(bi)}
        R.draw_background(p, self.bg_cache[bi], self.t * 60)

    def stat_bar(self, p):
        R.coin_icon(p, 34, 26, 10)
        R.text(p, f"{self.T('coins')}: {self.prog['coins']}", 52, 10, 260, 32, 19, align=Qt.AlignLeft | Qt.AlignVCenter)
        R.text(p, f"{self.T('deaths')}: {self.prog['deaths']}", W - 312, 10, 278, 32, 19, align=Qt.AlignRight | Qt.AlignVCenter)

    def outlined(self, p, s, cx, cy, size, fill, stroke, width=7):
        f = R.font(size, True); fm = QFontMetrics(f)
        path = QPainterPath(); path.addText(cx - fm.horizontalAdvance(s) / 2, cy + fm.ascent() / 2 - 4, f, s)
        p.setPen(QPen(R.C(stroke), width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush); p.drawPath(path)
        p.setPen(Qt.NoPen); p.setBrush(R.C(fill)); p.drawPath(path)

    def draw_menu(self, p):
        self.menu_bg(p, 0)
        b = levels.BIOMES[0]
        p.setPen(Qt.NoPen); p.setBrush(R.C(b["body"])); p.drawRect(0, 506, W, 34)
        p.setBrush(R.C(b["top"])); p.drawRect(0, 506, W, 10)
        R.draw_mushroom(p, 118, 470, "#8a5527", "#e8c38a")
        R.draw_mushroom(p, W - 118 - 36, 470, "#e1332f", "#ffffff")
        R.draw_char(p, 190, 506, self.prog["char"], 1, self.t * 40, True)
        R.draw_char(p, W - 190, 506, self.prog["char"], -1, self.t * 40 + 20, True)
        # godlo i tytul
        p.save(); p.translate(W / 2, 54 + math.sin(self.t * 3) * 3); p.scale(1.7, 1.7)
        R.draw_mushroom(p, -18, -18, "#8a5527", "#e8c38a"); p.restore()
        self.outlined(p, "HOP MUSHROOM", W / 2, 118, 62, "#ffd84a", "#6a3b14")
        R.text(p, "Command Prompt Games", 0, 150, W, 26, 17, "#ffffff", False)
        for i, it in enumerate(self.items):
            R.button(p, it["rect"], it["label"], i == self.sel)
        self.stat_bar(p)

    def draw_levels(self, p):
        self.menu_bg(p, min(9, levels.world_of(self.lv_sel + 1)))
        p.setPen(Qt.NoPen); p.setBrush(R.C("#0a1030", 150)); p.drawRect(0, 0, W, H)
        R.text(p, self.T("select_level"), 0, 14, W, 44, 32)
        for w in range(10):
            y = 76 + w * 38
            b = levels.BIOMES[w]
            p.setPen(QPen(R.C("#ffffff", 150), 1.5)); p.setBrush(R.C(b["top"])); p.drawRoundedRect(QRectF(96, y + 5, 24, 24), 6, 6)
            R.text(p, f"{w + 1}. {world_name(self.lang, w)}", 128, y, 140, 34, R.fit_size(world_name(self.lang, w), 110, 17), align=Qt.AlignLeft | Qt.AlignVCenter)
        for i, it in enumerate(self.items[:100]):
            n = it["n"]; sel = (i == self.sel); locked = not it["enabled"]; done = n in self.prog["completed"]
            r = it["rect"]
            base = "#3d4358" if locked else ("#2f9e55" if done else "#4f62d6")
            p.setPen(QPen(R.C("#ffffff" if sel else "#c9d2ff", 255 if sel else 110), 3 if sel else 1.5))
            p.setBrush(R.C(QColor(base).lighter(130 if sel else 100).name()))
            p.drawRoundedRect(r, 8, 8)
            R.text(p, str(n), r.x(), r.y(), r.width(), r.height(), 17, "#8a90a6" if locked else "#ffffff", shadow=not locked)
            if n in self.prog["secrets"]:
                p.setPen(Qt.NoPen); p.setBrush(R.C("#ffd23f")); p.drawEllipse(QPointF(r.right() - 7, r.y() + 7), 3.2, 3.2)
        R.button(p, self.items[100]["rect"], self.items[100]["label"], self.sel == 100)
        self.stat_bar(p)

    def draw_shop(self, p):
        self.menu_bg(p, 1)
        p.setPen(Qt.NoPen); p.setBrush(R.C("#101830", 150)); p.drawRect(0, 0, W, H)
        R.text(p, self.T("shop"), 0, 14, W, 44, 32)
        R.text(p, self.T("characters"), 0, 54, W, 24, 15, "#cfd8ff", False)
        for i, it in enumerate(self.items):
            r = it["rect"]; sel = i == self.sel
            if "ch" in it:
                ch = it["ch"]; owned = ch["id"] in self.prog["chars"]; cur = self.prog["char"] == ch["id"]
                R.panel(p, r.x(), r.y(), r.width(), r.height(), "#26345e" if sel else "#1c2540", 235, "#ffffff" if sel else ("#58d27a" if cur else "#7f93d6"))
                R.draw_char(p, r.x() + 62, r.y() + 104, ch["id"], 1, self.t * 40 if sel else 0, True, 0, 255, 1.6)
                R.text(p, R.CHAR_NAMES[ch["id"]], r.x() + 112, r.y() + 12, 130, 30, 22, align=Qt.AlignLeft | Qt.AlignVCenter)
                if cur: lbl, col = self.T("selected"), "#58d27a"
                elif owned: lbl, col = self.T("choose"), "#9ec1ff"
                else: lbl, col = self.T("buy"), "#ffd23f"
                if owned:
                    R.text(p, lbl, r.x() + 112, r.y() + 76, 130, 26, R.fit_size(lbl, 126, 17), col, align=Qt.AlignLeft | Qt.AlignVCenter)
                else:
                    R.coin_icon(p, r.x() + 124, r.y() + 62, 9)
                    R.text(p, str(ch["price"]), r.x() + 140, r.y() + 48, 100, 28, 22, "#ffd23f" if self.prog["coins"] >= ch["price"] else "#ff8a8a", align=Qt.AlignLeft | Qt.AlignVCenter)
                    R.text(p, lbl, r.x() + 112, r.y() + 88, 130, 26, 17, "#cfd8ff", align=Qt.AlignLeft | Qt.AlignVCenter)
            elif it["label"] == "life":
                R.panel(p, r.x(), r.y(), r.width(), r.height(), "#26345e" if sel else "#1c2540", 235, "#ffffff" if sel else "#ff8a99")
                R.heart(p, r.x() + 38, r.y() + 27, 12)
                R.text(p, f"{self.T('extra_life')}  ({self.T('lives')}: {self.prog['lives']})", r.x() + 70, r.y() + 4, 420, 28, 20, align=Qt.AlignLeft | Qt.AlignVCenter)
                R.text(p, self.T("extra_life_desc"), r.x() + 70, r.y() + 28, 420, 22, 14, "#cfd8ff", False, Qt.AlignLeft | Qt.AlignVCenter)
                R.coin_icon(p, r.right() - 96, r.y() + 27, 9)
                R.text(p, str(LIFE_PRICE), r.right() - 80, r.y() + 10, 70, 34, 22, "#ffd23f" if self.prog["coins"] >= LIFE_PRICE else "#ff8a8a", align=Qt.AlignLeft | Qt.AlignVCenter)
            else:
                R.button(p, r, it["label"], sel)
        self.stat_bar(p)

    def draw_play(self, p):
        lv, w, pl = self.lv, self.world, self.player
        cam = int(self.cam)
        R.draw_background(p, self.bg, cam, self.t)
        p.save(); p.translate(-cam, 0)
        p.drawPixmap(QPointF(cam, 0), self.static, QRectF(cam, 0, W, H))
        c0, c1 = max(0, cam // ph.TILE - 1), min(lv.w - 1, (cam + W) // ph.TILE + 1)
        for tx in range(c0, c1 + 1):
            for ty, ch in self.dyn.get(tx, ()):
                x, y = tx * ph.TILE, ty * ph.TILE
                if ch in "oi":
                    idx = lv.coin_index[(tx, ty)]
                    if idx in self.collected or idx in self.pending: continue
                    if ch == "i" and (tx, ty) not in w.revealed: continue
                    R.draw_coin(p, x + 18, y + 18, self.t, tx * 0.7)
                elif ch == "K": R.draw_checkpoint(p, x, y, self.cp_tile == (tx, ty), self.t)
                elif ch == "E": R.draw_exit(p, x, y, self.t)
                elif ch == "c":
                    if (tx, ty) in w.fallen: continue
                    R.draw_crumble(p, x, y, w.crumble.get((tx, ty), 0) / w.CRUMBLE_T)
                elif ch == "t": R.draw_timed(p, x, y, w.tspike_on(tx), w.tspike_warn(tx), self.t)
        p.setPen(Qt.NoPen); p.setBrush(R.C("#120c1c", 175))
        for (tx, ty) in w.revealed:
            if c0 <= tx <= c1: p.drawRect(QRectF(tx * ph.TILE, ty * ph.TILE, ph.TILE, ph.TILE))
        for e in w.enemies: R.draw_enemy(p, e)
        if self.dead_t <= 0:
            blink = pl.inv > 0 and int(self.t * 16) % 2 == 0
            if not blink:
                R.draw_char(p, pl.x + ph.PW / 2, pl.y + ph.PH, self.prog["char"], pl.face, pl.anim, pl.on_ground, pl.vy)
        p.setPen(Qt.NoPen)
        for q in self.particles:
            p.setBrush(R.C(q[5], int(255 * min(1, q[4] * 2)))); p.drawRect(QRectF(q[0] - 3, q[1] - 3, 6, 6))
        p.restore()
        # HUD
        p.setPen(Qt.NoPen); p.setBrush(R.C("#000000", 110)); p.drawRect(0, 0, W, 38)
        R.coin_icon(p, 30, 19, 10)
        R.text(p, f"{self.prog['coins'] + len(self.pending)}", 46, 3, 200, 32, 20, align=Qt.AlignLeft | Qt.AlignVCenter)
        R.text(p, f"{self.T('level')} {self.n}  ·  {world_name(self.lang, self.bi)}", 0, 3, W, 32, 20)
        rx = W - 20
        R.text(p, f"{self.T('deaths')}: {self.level_deaths}", rx - 200, 3, 200, 32, 18, align=Qt.AlignRight | Qt.AlignVCenter)
        if self.prog["lives"] > 0:
            R.heart(p, rx - 228, 19, 8)
            R.text(p, f"x{self.prog['lives']}", rx - 270, 3, 32, 32, 16, "#ffb3bd", align=Qt.AlignRight | Qt.AlignVCenter)
        if self.banner > 0 and self.state == "play":
            a = min(1.0, self.banner)
            p.setOpacity(a)
            R.panel(p, 270, 200, 420, 96, "#101830", 210)
            R.text(p, f"{self.T('level')} {self.n}", 270, 206, 420, 48, 34)
            R.text(p, world_name(self.lang, self.bi), 270, 250, 420, 36, 22, "#ffd84a")
            p.setOpacity(1.0)
        if self.hint > 0 and self.state == "play":
            p.setOpacity(min(1.0, self.hint))
            R.panel(p, 190, 478, 580, 40, "#101830", 200)
            R.text(p, self.T("hint_play"), 190, 478, 580, 40, R.fit_size(self.T("hint_play"), 556, 18), "#ffffff", False)
            p.setOpacity(1.0)

    def dim(self, p, a=140):
        p.setPen(Qt.NoPen); p.setBrush(R.C("#000000", a)); p.drawRect(0, 0, W, H)

    def draw_pause(self, p):
        self.dim(p)
        R.panel(p, 290, 64, 380, 350, "#141c38", 240)
        R.text(p, self.T("paused"), 290, 82, 380, 56, 38)
        for i, it in enumerate(self.items): R.button(p, it["rect"], it["label"], i == self.sel)

    def draw_done(self, p):
        self.dim(p, 110)
        R.panel(p, 240, 70, 480, 400, "#141c38", 242)
        R.text(p, self.T("level_done"), 240, 86, 480, 54, R.fit_size(self.T("level_done"), 440, 34), "#ffd84a")
        R.coin_icon(p, 420, 176, 11)
        R.text(p, f"+{self.level_coins}", 440, 160, 140, 32, 24, "#ffd23f", align=Qt.AlignLeft | Qt.AlignVCenter)
        R.text(p, f"{self.T('deaths')}: {self.level_deaths}", 240, 196, 480, 32, 22)
        R.text(p, f"{self.T('level')} {self.n}  ·  {world_name(self.lang, self.bi)}", 240, 228, 480, 28, 17, "#cfd8ff", False)
        for i, it in enumerate(self.items): R.button(p, it["rect"], it["label"], i == self.sel)

    def draw_confirm(self, p):
        self.dim(p, 170)
        R.panel(p, 200, 160, 560, 206, "#141c38", 245)
        msg = self.T("confirm_quit") if self.confirm_kind == "quit" else self.T("confirm_menu")
        R.text(p, msg, 224, 176, 512, 100, 21, wrap=True)
        for i, it in enumerate(self.items): R.button(p, it["rect"], it["label"], i == self.sel, accent="#d84a5a" if i == 0 else "#5a6bd8")

    def draw_toasts(self, p):
        for i, (s, ttl) in enumerate(self.toasts[-3:]):
            p.setOpacity(min(1.0, ttl * 2))
            wdt = max(220, QFontMetrics(R.font(20)).horizontalAdvance(s) + 50)
            R.panel(p, (W - wdt) / 2, 56 + i * 44, wdt, 38, "#101830", 225, "#ffd84a", 10)
            R.text(p, s, (W - wdt) / 2, 56 + i * 44, wdt, 38, 20)
        p.setOpacity(1.0)

def main():
    app = QApplication(sys.argv)
    g = Game()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
