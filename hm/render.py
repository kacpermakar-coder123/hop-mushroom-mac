"""Rysowanie: tla swiatow, kafelki, postacie, elementy interfejsu (logiczne 960x540)."""
import math, random
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (QPainter, QColor, QFont, QPen, QBrush, QPixmap, QLinearGradient,
                           QPainterPath, QPolygonF, QFontMetrics)
from .physics import TILE, PW, PH
from .levels import BIOMES

W, H = 960, 540
FAMILIES = ["Segoe UI", "Microsoft YaHei UI", "Arial", "Noto Sans", "DejaVu Sans"]

def C(h, a=255):
    c = QColor(h); c.setAlpha(a); return c

_fonts = {}
def font(size, bold=True):
    k = (size, bold)
    if k not in _fonts:
        f = QFont(); f.setFamilies(FAMILIES); f.setPixelSize(size); f.setBold(bold)
        _fonts[k] = f
    return _fonts[k]

def _flags(a, wrap=False):
    v = getattr(a, "value", a)
    if wrap:
        v |= Qt.TextWordWrap.value
    return int(v)

def text(p, s, x, y, w, h, size=20, color="#ffffff", bold=True, align=Qt.AlignCenter, shadow=True, wrap=False):
    p.setFont(font(size, bold))
    r = QRectF(x, y, w, h)
    fl = _flags(align, wrap)
    if shadow:
        p.setPen(C("#000000", 110)); p.drawText(r.translated(0, 2), fl, s)
    p.setPen(C(color)); p.drawText(r, fl, s)

def fit_size(s, width, size, bold=True):
    """Zmniejsza czcionke, jesli napis nie miesci sie w danej szerokosci."""
    while size > 11 and QFontMetrics(font(size, bold)).horizontalAdvance(s) > width:
        size -= 1
    return size

def heart(p, cx, cy, s, color="#ff4d5e"):
    path = QPainterPath()
    path.moveTo(cx, cy + s * 0.9)
    path.cubicTo(cx - s * 1.5, cy - s * 0.1, cx - s * 0.6, cy - s * 1.1, cx, cy - s * 0.3)
    path.cubicTo(cx + s * 0.6, cy - s * 1.1, cx + s * 1.5, cy - s * 0.1, cx, cy + s * 0.9)
    p.setPen(QPen(C("#7a1020"), 1.5)); p.setBrush(C(color)); p.drawPath(path)

def coin_icon(p, cx, cy, r=9):
    p.setPen(QPen(C("#a8741a"), 2)); p.setBrush(C("#ffd23f")); p.drawEllipse(QPointF(cx, cy), r, r)
    p.setPen(QPen(C("#e0a420"), 2)); p.drawEllipse(QPointF(cx, cy), r * 0.5, r * 0.5)

# ------------------------------------------------------------------ przyciski / panele
def panel(p, x, y, w, h, fill="#1c2540", alpha=225, border="#7f93d6", radius=14):
    p.setPen(QPen(C(border), 2.5)); p.setBrush(C(fill, alpha)); p.drawRoundedRect(QRectF(x, y, w, h), radius, radius)

def button(p, r: QRectF, label, selected=False, enabled=True, size=22, accent="#5a6bd8"):
    base = accent if enabled else "#4a4f63"
    g = QLinearGradient(r.topLeft(), r.bottomLeft())
    top = QColor(base).lighter(135 if selected else 112); bot = QColor(base).darker(118 if selected else 135)
    g.setColorAt(0, top); g.setColorAt(1, bot)
    p.setPen(QPen(C("#ffffff" if selected else "#c9d2ff", 255 if selected else 150), 3 if selected else 2))
    p.setBrush(QBrush(g)); p.drawRoundedRect(r, 12, 12)
    size = fit_size(label, r.width() - 24, size)
    text(p, label, r.x(), r.y(), r.width(), r.height(), size, "#ffffff" if enabled else "#9aa0b4")

# ------------------------------------------------------------------ postacie
CHARS = [
    dict(id="hop",   price=0,   shirt="#3fae5a", pants="#6b4a2b", hat="#d9383a", skin="#f2c9a0", extra=None),
    dict(id="rubin", price=30,  shirt="#d93a3a", pants="#27376b", hat="#ffd23f", skin="#f2c9a0", extra=None),
    dict(id="blue",  price=80,  shirt="#3a7bd9", pants="#2d2d3a", hat="#f4f4f4", skin="#e6b98f", extra=None),
    dict(id="ninja", price=160, shirt="#22232b", pants="#22232b", hat="#22232b", skin="#f2c9a0", extra="band"),
    dict(id="gold",  price=320, shirt="#f0b92a", pants="#b8791d", hat="#ffd84a", skin="#f2c9a0", extra="crown"),
    dict(id="alien", price=600, shirt="#9aa4c4", pants="#6f7898", hat="#9aa4c4", skin="#7fe08a", extra="antenna"),
]
CHAR_NAMES = {"hop": "Hop", "rubin": "Rubin", "blue": "Blue", "ninja": "Ninja", "gold": "Gold", "alien": "Alien"}

def char_by_id(cid):
    return next((c for c in CHARS if c["id"] == cid), CHARS[0])

def draw_char(p, cx, bottom, cid, face=1, anim=0.0, on_ground=True, vy=0.0, alpha=255, scale=1.0):
    """cx - srodek, bottom - stopy. Hitbox 22x32 -> rysunek zajmuje ok. 24x34 * scale."""
    ch = char_by_id(cid)
    p.save(); p.translate(cx, bottom); p.scale(scale * face, scale)
    sw = math.sin(anim * 0.22) if on_ground else 0.0
    air = -0.35 if (not on_ground and vy < 0) else (0.25 if not on_ground else 0)
    def col(h): return C(h, alpha)
    outline = QPen(col("#2a1d12"), 1.6)
    # nogi
    p.setPen(outline); p.setBrush(col(ch["pants"]))
    p.drawRoundedRect(QRectF(-8 + sw * 4 + air * 4, -11, 7, 11), 2, 2)
    p.drawRoundedRect(QRectF(1 - sw * 4 - air * 4, -11, 7, 11), 2, 2)
    # tulow
    p.setBrush(col(ch["shirt"])); p.drawRoundedRect(QRectF(-9, -25, 18, 16), 4, 4)
    p.setBrush(col(ch["skin"])); p.drawEllipse(QPointF(-9 - 1 + sw * -2, -16 + air * 6), 2.6, 2.6); p.drawEllipse(QPointF(9 + 1 + sw * 2, -16 + air * 6), 2.6, 2.6)
    # glowa
    p.setBrush(col(ch["skin"])); p.drawEllipse(QPointF(0, -29), 9, 8.5)
    # czapka
    p.setBrush(col(ch["hat"]))
    path = QPainterPath(); path.moveTo(-9.5, -30); path.cubicTo(-9, -41, 9, -41, 9.5, -30); path.lineTo(13, -29); path.lineTo(-9.5, -30)
    p.drawPath(path)
    # oczy
    p.setPen(Qt.NoPen); p.setBrush(col("#ffffff")); p.drawEllipse(QPointF(2, -28), 2.6, 3.2); p.drawEllipse(QPointF(6.2, -28), 2.2, 2.8)
    p.setBrush(col("#1b1b1b")); p.drawEllipse(QPointF(3, -28), 1.2, 1.7); p.drawEllipse(QPointF(6.6, -28), 1.1, 1.5)
    if ch["extra"] == "crown":
        p.setPen(outline); p.setBrush(col("#ffe066"))
        p.drawPolygon(QPolygonF([QPointF(-7, -37), QPointF(-7, -44), QPointF(-3, -40), QPointF(0, -46), QPointF(3, -40), QPointF(7, -44), QPointF(7, -37)]))
    elif ch["extra"] == "antenna":
        p.setPen(QPen(col("#cfd6f0"), 1.6)); p.drawLine(QPointF(-3, -37), QPointF(-5, -46)); p.drawLine(QPointF(3, -37), QPointF(5, -46))
        p.setPen(Qt.NoPen); p.setBrush(col("#ff5ac8")); p.drawEllipse(QPointF(-5, -46), 2.2, 2.2); p.drawEllipse(QPointF(5, -46), 2.2, 2.2)
    elif ch["extra"] == "band":
        p.setPen(Qt.NoPen); p.setBrush(col("#d93a3a")); p.drawRect(QRectF(-9.5, -33.5, 19, 3.2))
    p.restore()

# ------------------------------------------------------------------ grzyby / elementy
def draw_mushroom(p, x, y, cap, spots, kind_big=True, bob=0.0):
    """x,y - lewy gorny rog kafelka 36x36."""
    p.setPen(QPen(C("#3b2a1a"), 1.6)); p.setBrush(C("#f3e4c4"))
    p.drawRoundedRect(QRectF(x + 12, y + 20, 12, 16), 4, 4)
    p.setBrush(C(cap))
    path = QPainterPath(); path.moveTo(x + 1.5, y + 25 - bob)
    path.cubicTo(x + 1, y + 2 - bob, x + 35, y + 2 - bob, x + 34.5, y + 25 - bob)
    path.quadTo(x + 18, y + 31 - bob, x + 1.5, y + 25 - bob)
    p.drawPath(path)
    p.setPen(Qt.NoPen); p.setBrush(C(spots))
    for dx, dy, r in ((10, 15, 3.6), (21, 9, 3.2), (27, 17, 3.0), (17, 19, 2.2)):
        p.drawEllipse(QPointF(x + dx, y + dy - bob), r, r)

def draw_spikes(p, x, y, kind):
    p.setPen(QPen(C("#566074"), 1.4)); p.setBrush(C("#d5dbe6"))
    for i in range(3):
        o = i * 12
        if kind == "^": pts = [(x + o, y + 36), (x + o + 6, y + 14), (x + o + 12, y + 36)]
        elif kind == "v": pts = [(x + o, y), (x + o + 6, y + 22), (x + o + 12, y)]
        elif kind == "<": pts = [(x, y + o), (x + 22, y + o + 6), (x, y + o + 12)]
        else: pts = [(x + 36, y + o), (x + 14, y + o + 6), (x + 36, y + o + 12)]
        p.drawPolygon(QPolygonF([QPointF(a, b) for a, b in pts]))

def draw_ground_tile(p, x, y, bi, top_open, rnd, platform=False, fake=False, edges=(False, False, False)):
    b = BIOMES[bi]
    p.setPen(Qt.NoPen); p.setBrush(C(b["body"])); p.drawRect(QRectF(x, y, TILE, TILE))
    p.setBrush(C(b["dark"], 110))
    for _ in range(3):
        p.drawRoundedRect(QRectF(x + rnd.randint(2, 24), y + rnd.randint(10, 28), rnd.randint(5, 9), rnd.randint(3, 5)), 2, 2)
    if platform:
        p.setPen(QPen(C(b["dark"]), 2)); p.setBrush(Qt.NoBrush); p.drawRect(QRectF(x + 1, y + 1, TILE - 2, TILE - 2))
    if top_open:
        p.setPen(Qt.NoPen); p.setBrush(C(b["top"])); p.drawRect(QRectF(x, y, TILE, 9))
        p.setBrush(C(b["dark"], 150)); p.drawRect(QRectF(x, y + 9, TILE, 2))
        p.setBrush(C(b["top"]))
        for i in range(4):
            if rnd.random() < 0.7:
                p.drawEllipse(QPointF(x + 4 + i * 9, y + 9), 3.5, 3.2)
    left, right, bottom = edges
    p.setPen(QPen(C(b["dark"], 235), 2.4)); 
    if left: p.drawLine(QPointF(x + 1, y), QPointF(x + 1, y + TILE))
    if right: p.drawLine(QPointF(x + TILE - 1, y), QPointF(x + TILE - 1, y + TILE))
    if bottom: p.drawLine(QPointF(x, y + TILE - 1), QPointF(x + TILE, y + TILE - 1))
    if top_open:
        p.setPen(QPen(C(b["dark"], 235), 2.4)); p.drawLine(QPointF(x, y + 1), QPointF(x + TILE, y + 1))
    if fake:
        p.setPen(Qt.NoPen); p.setBrush(C("#000000", 26)); p.drawRect(QRectF(x, y, TILE, TILE))

# ------------------------------------------------------------------ statyczna warstwa poziomu
def make_static(level, bi):
    pm = QPixmap(level.w * TILE, level.h * TILE); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.Antialiasing)
    rnd = random.Random(level.number * 31 + 7)
    g = level.grid
    def at(tx, ty):
        return g[ty][tx] if 0 <= tx < level.w and 0 <= ty < level.h else "#"
    for ty in range(level.h):
        for tx in range(level.w):
            ch = g[ty][tx]; x, y = tx * TILE, ty * TILE
            if ch in "#=Fhi":
                solid_like = "#=cFhi"
                ed = (at(tx - 1, ty) not in solid_like, at(tx + 1, ty) not in solid_like, ty + 1 < level.h and at(tx, ty + 1) not in solid_like)
                draw_ground_tile(p, x, y, bi, at(tx, ty - 1) not in solid_like, rnd, platform=(ch == "="), fake=(ch == "F"), edges=ed)
            elif ch in "^v<>":
                draw_spikes(p, x, y, ch)
            elif ch == "B":
                draw_mushroom(p, x, y, "#8a5527", "#e8c38a")
            elif ch == "M":
                draw_mushroom(p, x, y, "#e1332f", "#ffffff")
    p.end()
    return pm

# ------------------------------------------------------------------ tla
def make_background(bi):
    """Zwraca (niebo, daleki, bliski) - dwie warstwy do przesuwania (szerokosc 2*W, petla)."""
    b = BIOMES[bi]; rnd = random.Random(bi * 977 + 5)
    sky = QPixmap(W, H); p = QPainter(sky); p.setRenderHint(QPainter.Antialiasing)
    g = QLinearGradient(0, 0, 0, H); g.setColorAt(0, C(b["sky"][0])); g.setColorAt(1, C(b["sky"][1])); p.fillRect(0, 0, W, H, QBrush(g))
    deco = b["deco"]
    if deco == "stars":
        p.setPen(Qt.NoPen)
        for _ in range(110):
            p.setBrush(C("#ffffff", rnd.randint(90, 255))); r = rnd.choice([1, 1, 1.5, 2]); p.drawEllipse(QPointF(rnd.randint(0, W), rnd.randint(0, 360)), r, r)
        p.setBrush(C("#fff7c9")); p.drawEllipse(QPointF(790, 90), 30, 30); p.setBrush(C(b["sky"][0])); p.drawEllipse(QPointF(802, 82), 26, 26)
    elif deco in ("hills", "peaks", "snow", "waves", "clouds", "dunes"):
        p.setPen(Qt.NoPen); p.setBrush(C("#ffffff", 190 if deco != "clouds" else 235))
        for _ in range(7 if deco != "clouds" else 12):
            cx, cy, s = rnd.randint(0, W), rnd.randint(30, 230), rnd.uniform(0.7, 1.5)
            for dx, dy, r in ((0, 0, 24), (24, -9, 20), (50, 0, 24), (24, 6, 22)): p.drawEllipse(QPointF(cx + dx * s, cy + dy * s), r * s, r * s * 0.8)
        if deco in ("dunes", "waves", "hills"):
            p.setBrush(C("#fff3a0", 230)); p.drawEllipse(QPointF(130, 90), 34, 34)
    elif deco == "lava":
        p.setPen(Qt.NoPen)
        for _ in range(26): p.setBrush(C("#ff9a3c", rnd.randint(40, 120))); r = rnd.randint(2, 4); p.drawEllipse(QPointF(rnd.randint(0, W), rnd.randint(40, 500)), r, r)
    elif deco == "swamp":
        p.setPen(Qt.NoPen); p.setBrush(C("#d9e8c8", 60))
        for _ in range(8): p.drawEllipse(QPointF(rnd.randint(0, W), rnd.randint(260, 470)), rnd.randint(80, 160), rnd.randint(18, 34))
    p.end()
    def layer(color, base, amp, freq, kind, alpha=255):
        pm = QPixmap(W * 2, H); pm.fill(Qt.transparent); q = QPainter(pm); q.setRenderHint(QPainter.Antialiasing); q.setPen(Qt.NoPen); q.setBrush(C(color, alpha))
        ph = [rnd.uniform(0, 6.28) for _ in range(3)]
        pts = [QPointF(0, H)]
        for x in range(0, W * 2 + 8, 8):
            t = x / (W * 2) * 6.2832
            if kind == "tri":
                v = abs(math.sin(t * freq + ph[0])) * amp + abs(math.sin(t * freq * 2.3 + ph[1])) * amp * 0.4
            elif kind == "cave":
                v = amp * (0.5 + 0.5 * math.sin(t * freq + ph[0])) * (0.6 + 0.4 * math.sin(t * freq * 3 + ph[1]))
            else:
                v = amp * (0.55 + 0.3 * math.sin(t * freq + ph[0]) + 0.15 * math.sin(t * freq * 2.7 + ph[1]))
            pts.append(QPointF(x, base - v))
        pts.append(QPointF(W * 2, H)); q.drawPolygon(QPolygonF(pts))
        if kind == "cave":
            pts = [QPointF(0, 0)]
            for x in range(0, W * 2 + 8, 8):
                t = x / (W * 2) * 6.2832; pts.append(QPointF(x, 40 + 70 * abs(math.sin(t * 9 + ph[2])) ** 1.5))
            pts.append(QPointF(W * 2, 0)); q.drawPolygon(QPolygonF(pts))
        q.end(); return pm
    if deco in ("peaks", "snow"):
        far = layer(b["far"], 440, 250, 4, "tri"); near = layer(b["near"], 500, 150, 6, "tri")
    elif deco == "cave":
        far = layer(b["far"], 520, 200, 5, "cave"); near = layer(b["near"], 540, 110, 7, "cave")
    elif deco == "dunes":
        far = layer(b["far"], 470, 150, 3, "hill"); near = layer(b["near"], 520, 100, 5, "hill")
    elif deco == "waves":
        far = layer(b["far"], 440, 70, 8, "hill", 255); near = layer(b["near"], 500, 40, 11, "hill", 255)
    elif deco == "clouds":
        far = layer(b["far"], 470, 60, 6, "hill", 200); near = layer(b["near"], 520, 40, 9, "hill", 220)
    else:
        far = layer(b["far"], 450, 170, 3, "hill"); near = layer(b["near"], 510, 110, 5, "hill")
    return sky, far, near

def draw_background(p, bg, cam, t=0.0):
    sky, far, near = bg
    p.drawPixmap(0, 0, sky)
    for pm, k in ((far, 0.15), (near, 0.35)):
        off = int(cam * k) % (W * 2)
        p.drawPixmap(-off, 0, pm)
        if off > W:
            p.drawPixmap(-off + W * 2, 0, pm)

# ------------------------------------------------------------------ elementy dynamiczne
def draw_coin(p, x, y, t, ph=0.0):
    w = max(3.0, 8.5 * abs(math.cos(t * 4 + ph)))
    p.setPen(QPen(C("#a8741a"), 1.8)); p.setBrush(C("#ffd23f")); p.drawEllipse(QPointF(x, y), w, 9)
    p.setPen(Qt.NoPen); p.setBrush(C("#fff1a8", 200)); p.drawEllipse(QPointF(x - w * 0.25, y - 3), w * 0.3, 3)

def draw_checkpoint(p, x, y, active, t):
    p.setPen(QPen(C("#5b4630"), 3)); p.drawLine(QPointF(x + 18, y + 36), QPointF(x + 18, y - 22))
    p.setPen(QPen(C("#1f3d27" if active else "#444"), 1.5)); p.setBrush(C("#3ddc6b" if active else "#9aa0aa"))
    wv = math.sin(t * 5) * 3 if active else 0
    p.drawPolygon(QPolygonF([QPointF(x + 19, y - 22), QPointF(x + 40 + wv, y - 15), QPointF(x + 19, y - 6)]))

def draw_exit(p, x, y, t):
    top = y - TILE
    gl = 0.5 + 0.5 * math.sin(t * 3)
    p.setPen(Qt.NoPen); p.setBrush(C("#7fb8ff", int(50 + 50 * gl))); p.drawRoundedRect(QRectF(x - 6, top - 6, TILE + 12, TILE * 2 + 6), 20, 20)
    p.setPen(QPen(C("#2e3f7a"), 3)); g = QLinearGradient(x, top, x, y + TILE); g.setColorAt(0, C("#8be1ff")); g.setColorAt(1, C("#4a5fe0")); p.setBrush(QBrush(g))
    p.drawRoundedRect(QRectF(x + 1, top, TILE - 2, TILE * 2), 16, 16)
    p.setPen(Qt.NoPen); p.setBrush(C("#ffffff", 150))
    for i in range(3): p.drawEllipse(QPointF(x + 18 + math.sin(t * 2 + i * 2) * 7, top + 14 + ((t * 20 + i * 22) % 56)), 2.2, 2.2)

def draw_crumble(p, x, y, prog):
    sh = math.sin(prog * 90) * 2 if prog else 0
    p.setPen(QPen(C("#5a4430"), 2)); p.setBrush(C("#b88b5a", 255 if not prog else int(255 - prog * 110)))
    p.drawRoundedRect(QRectF(x + 1 + sh, y + 1, TILE - 2, TILE - 2), 4, 4)
    p.setPen(QPen(C("#5a4430", 160), 1.5)); p.drawLine(QPointF(x + 6 + sh, y + 8), QPointF(x + 16 + sh, y + 20)); p.drawLine(QPointF(x + 16 + sh, y + 20), QPointF(x + 12 + sh, y + 30)); p.drawLine(QPointF(x + 24 + sh, y + 6), QPointF(x + 30 + sh, y + 16))

def draw_timed(p, x, y, on, warn, t):
    p.setPen(QPen(C("#3a3f4d"), 1.5)); p.setBrush(C("#59606f")); p.drawRect(QRectF(x + 2, y + 30, TILE - 4, 6))
    if on:
        p.setPen(QPen(C("#566074"), 1.4)); p.setBrush(C("#e9eef7"))
        for i in range(3):
            o = i * 12; p.drawPolygon(QPolygonF([QPointF(x + o, y + 30), QPointF(x + o + 6, y + 12), QPointF(x + o + 12, y + 30)]))
    elif warn and int(t * 14) % 2 == 0:
        p.setPen(QPen(C("#ff6a4d"), 2)); p.setBrush(C("#d9dde7"))
        for i in range(3):
            o = i * 12; p.drawPolygon(QPolygonF([QPointF(x + o + 1, y + 30), QPointF(x + o + 6, y + 23), QPointF(x + o + 11, y + 30)]))

def draw_enemy(p, e):
    x, y = e.x, e.y
    p.save(); p.translate(x + e.W / 2, y + e.H); p.scale(e.dir, 1)
    step = math.sin(e.t * 9) * 3
    p.setPen(QPen(C("#3b2a1a"), 1.5)); p.setBrush(C("#f3e4c4"))
    p.drawEllipse(QPointF(-6 + step, -3), 5, 3.2); p.drawEllipse(QPointF(6 - step, -3), 5, 3.2)
    p.drawRoundedRect(QRectF(-7, -14, 14, 11), 4, 4)
    p.setBrush(C("#e1332f"))
    path = QPainterPath(); path.moveTo(-14, -12); path.cubicTo(-14, -30, 14, -30, 14, -12); path.quadTo(0, -8, -14, -12); p.drawPath(path)
    p.setPen(Qt.NoPen); p.setBrush(C("#ffffff"))
    for dx, dy, r in ((-6, -21, 2.8), (3, -24, 2.4), (8, -17, 2.2)): p.drawEllipse(QPointF(dx, dy), r, r)
    p.setBrush(C("#1b1b1b")); p.drawEllipse(QPointF(3, -9), 1.3, 1.6); p.drawEllipse(QPointF(7, -9), 1.3, 1.6)
    p.restore()
