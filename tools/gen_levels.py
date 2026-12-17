"""Generator + walidator 100 poziomow HOP MUSHROOM.
Uruchom:  python tools/gen_levels.py            (generuje assets/levels/level_001..100.txt)
Kazdy poziom jest sprawdzany symulacja ta sama fizyka co gra - jesli nie da sie go przejsc,
generator losuje kolejny wariant.
Legenda: # ziemia  = platforma  o moneta  ^ kolce  v kolce sufitowe  < > kolce boczne
         h/i ukryta komora (pusta / moneta)  B brazowy grzyb (trampolina)  M muchomor (smierc)  c kruszaca sie platforma
         t kolce czasowe  F falszywa sciana/podloga (sekret)  K checkpoint  E wyjscie
         S start  w chodzacy muchomor
"""
import sys, heapq, random
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hm.physics import *

R = 15
NAMES = ["Las", "Pustynia", "Jaskinie", "Gory", "Lod", "Bagno", "Wulkan", "Nocny las", "Plaza", "Niebo"]

# ---------------------------------------------------------------- budowniczy
class Builder:
    def __init__(s, rng, lvl):
        s.rng, s.lvl = rng, lvl
        s.d = (lvl - 1) / 99.0
        s.cols = []
        s.g = 12
        s.since_cp = 0
        s.world = (lvl - 1) // 10

    @property
    def x(s): return len(s.cols)
    def newcol(s):
        s.cols.append(["."] * R); return len(s.cols) - 1
    def put(s, x, y, ch):
        while len(s.cols) <= x: s.newcol()
        if 0 <= y < R: s.cols[x][y] = ch
    def get(s, x, y): return s.cols[x][y]
    def ground(s, n, g=None):
        g = s.g if g is None else g
        for _ in range(n):
            c = s.newcol()
            for y in range(g, R): s.cols[c][y] = "#"
        s.since_cp += n
    def air(s, n):
        for _ in range(n): s.newcol()
        s.since_cp += n
    def coins(s, x0, n, row, arc=0):
        for i in range(n):
            r = row - (arc if 0 < i < n - 1 else 0)
            s.put(x0 + i, r, "o")
    # ---- segmenty
    def flat(s, n, coin=0.55):
        x0 = s.x
        s.ground(n)
        if n >= 3 and s.rng.random() < coin:
            s.coins(x0 + 1, min(n - 2, 4), s.g - 2)
        if s.since_cp >= 38 and n >= 3:
            s.put(x0 + 1, s.g - 1, "K"); s.since_cp = 0
    def seg_gap(s):
        s.flat(2)
        hi = 3 if s.d < 0.6 else 4
        n = s.rng.choice([1, 2] if s.d < 0.12 else ([2, 3] if hi == 3 else [2, 3, 3, 4]))
        x0 = s.x; s.air(n)
        s.coins(x0, n, s.g - 2, arc=1)
        s.flat(2)
    def seg_step_up(s):
        k = s.rng.choice([1, 2])
        if s.g - k < 6: return s.seg_step_down()
        s.flat(2); s.g -= k; s.flat(3)
    def seg_step_down(s):
        k = min(s.rng.choice([1, 2, 3]), 12 - s.g)
        if k <= 0: return s.seg_step_up()
        s.flat(2); s.g += k; s.flat(3)
    def seg_spikes(s):
        s.flat(3)
        n = s.rng.choice([1, 2] if s.d < 0.2 else [1, 2, 3])
        x0 = s.x; s.ground(n)
        for i in range(n): s.put(x0 + i, s.g - 1, "^")
        s.coins(x0, n, s.g - 3, arc=1)
        s.flat(3)
    def seg_spike_pair(s):
        s.flat(3)
        for k in range(2):
            n = s.rng.choice([1, 2]); x0 = s.x; s.ground(n)
            for i in range(n): s.put(x0 + i, s.g - 1, "^")
            s.coins(x0, n, s.g - 3, arc=1)
            s.flat(3, coin=0.2)
    def seg_amanita(s):
        s.flat(3)
        for _ in range(s.rng.choice([1, 1, 2]) if s.d > 0.2 else 1):
            x0 = s.x; s.ground(1); s.put(x0, s.g - 1, "M")
            s.coins(x0 - 1, 3, s.g - 3, arc=1)
            s.flat(3, coin=0.2)
    def seg_pillar(s):
        s.flat(2)
        h = s.rng.choice([3, 4] if s.d < 0.3 else [3, 4, 5])
        b = s.x; s.ground(1); s.put(b, s.g - 1, "B")
        s.ground(2)
        w = s.rng.choice([2, 3])
        px = s.x; s.ground(w)
        for i in range(w):
            for y in range(s.g - h, s.g): s.put(px + i, y, "#")
        s.coins(px, w, s.g - h - 2)
        s.flat(3)
    def seg_bounce_gap(s):
        s.flat(3)
        w = s.rng.choice([4, 5])
        b = s.x; s.ground(1); s.put(b, s.g - 1, "B")
        s.air(w)
        s.coins(b + 2, w - 1, s.g - 6, arc=1)
        s.flat(3)
    def seg_floating(s):
        s.flat(2)
        n = s.rng.randint(2, 3 + int(s.d * 4))
        row = s.g
        prev_gap = 0
        for i in range(n):
            delta = s.rng.choice([-2, -1, -1, 0, 0, 1, 1, 2])
            if s.d < 0.2: delta = s.rng.choice([-1, 0, 0, 1])
            nr = max(5, min(12, row + delta))
            up = row - nr
            gmax = 1 if up >= 2 else (3 if up == 1 else (3 if s.d < 0.6 else 4))
            gap = s.rng.randint(1, gmax)
            if s.d < 0.3: gap = min(gap, 3)
            s.air(gap)
            wd = s.rng.choice([3, 4] if s.d < 0.35 else [2, 3])
            x0 = s.x
            for j in range(wd):
                c = s.newcol(); s.cols[c][nr] = "="
            if s.rng.random() < 0.6: s.coins(x0, wd, nr - 2)
            if s.d > 0.35 and wd >= 3 and s.rng.random() < 0.35:
                s.put(x0 + 1, nr - 1, s.rng.choice(["^", "M"]))
            row = nr
        gap = s.rng.randint(1, 2)
        down = 0
        s.air(gap)
        s.g = row
        s.ground(3)
        s.flat(2)
    def seg_crumble(s):
        s.flat(2)
        n = s.rng.randint(4, 6 + int(s.d * 3))
        x0 = s.x
        for i in range(n):
            c = s.newcol(); s.cols[c][s.g] = "c"
            if i % 2 == 0: s.cols[c][s.g - 2] = "o"
        s.flat(3)
    def seg_timed(s):
        s.flat(3)
        n = s.rng.randint(3, 4); x0 = s.x; s.ground(n)
        for i in range(n): s.put(x0 + i, s.g - 1, "t")
        s.coins(x0, n, s.g - 3)
        s.flat(3)
    def seg_tunnel(s):
        if s.g < 5: return s.seg_spikes()
        s.flat(2)
        n = s.rng.randint(6, 9); x0 = s.x
        s.ground(n)
        for i in range(n):
            s.put(x0 + i, s.g - 3, "#")
            if i % 2 == 1 and 0 < i < n - 1: s.put(x0 + i, s.g - 2, "v")
        s.coins(x0 + 1, n - 2, s.g - 1)
        if s.d > 0.55 and s.rng.random() < 0.5:
            k = x0 + n // 2
            for y in range(R): s.cols[k][y] = "." if y >= s.g else s.cols[k][y]
            s.cols[k][s.g - 2] = "."
        s.flat(3)
    def seg_patrol(s):
        s.flat(2)
        n = s.rng.randint(8, 10); x0 = s.x; s.ground(n)
        s.put(x0 + n // 2, s.g - 1, "w")
        s.coins(x0 + 1, 3, s.g - 3)
        s.flat(2)
    def seg_gauntlet(s):
        for k in range(3):
            s.rng.choice([s.mini_spike, s.mini_amanita, s.mini_gap, s.mini_spike])()
        s.flat(3)
    def mini_spike(s):
        s.flat(3); x0 = s.x; s.ground(1); s.put(x0, s.g - 1, "^")
    def mini_amanita(s):
        s.flat(3); x0 = s.x; s.ground(1); s.put(x0, s.g - 1, "M")
    def mini_gap(s):
        s.flat(3); s.air(s.rng.choice([2, 3]))
    def seg_secret(s):
        if s.g > 12: return s.flat(4)
        s.flat(3)
        x0 = s.x; s.ground(10)
        a = x0 + 1
        for i in range(8):
            s.cols[a + i][s.g + 1] = "i" if 1 <= i <= 6 else "h"
        s.cols[a][s.g] = "F"; s.cols[a + 7][s.g] = "F"
        s.flat(3)

SEGS = {  # nazwa: (poziom minimalny, waga)
    "gap": (1, 3), "step_up": (1, 2), "step_down": (1, 2), "spikes": (1, 3),
    "amanita": (3, 2), "pillar": (2, 2), "bounce_gap": (5, 1.5), "floating": (6, 2),
    "crumble": (12, 2), "patrol": (16, 2), "spike_pair": (14, 2), "timed": (22, 2),
    "tunnel": (28, 2), "gauntlet": (40, 2.5),
}
SIGNATURE = ["pillar", "crumble", "tunnel", "pillar", "floating", "patrol", "timed", "patrol", "bounce_gap", "gauntlet"]

def build(lvl, variant=0):
    seed = lvl * 7919 + variant * 104729
    rng = random.Random(seed)
    b = Builder(rng, lvl)
    b.ground(7)
    b.put(2, b.g - 1, "S")
    pool = [(k, w) for k, (mn, w) in SEGS.items() if lvl >= mn]
    sig = SIGNATURE[b.world]
    favs = rng.sample([k for k, _ in pool], min(3, len(pool)))
    weights = []
    for k, w in pool:
        w2 = w * (2.2 if k in favs else 1) * (2.0 if k == sig else 1)
        weights.append(w2)
    nseg = 10 + int(b.d * 15) + rng.randint(0, 3)
    secrets = 1 if rng.random() < 0.85 else 0
    secrets += 1 if (lvl > 20 and rng.random() < 0.4) else 0
    sec_at = set(rng.sample(range(2, nseg), min(secrets, nseg - 2)))
    last = None
    if lvl in (1, 2, 3):
        nseg = 7 + lvl
    for i in range(nseg):
        if i in sec_at:
            b.seg_secret(); continue
        if lvl >= 4 and i == 1 and "pillar" in dict(pool) and variant == 0 and b.world == 0:
            name = "pillar"
        else:
            name = rng.choices([k for k, _ in pool], weights)[0]
            if name == last: name = rng.choices([k for k, _ in pool], weights)[0]
        last = name
        getattr(b, "seg_" + name)()
    b.flat(3)
    ex = b.x + 3
    b.ground(9)
    b.put(ex, b.g - 1, "E")
    # zamien kolumny w wiersze
    rows = ["".join(b.cols[x][y] for x in range(len(b.cols))) for y in range(R)]
    return rows

# ---------------------------------------------------------------- walidator
PLANS = [  # (d1, t_switch, d2, jump, release)
    (1, 9, 1, True, None), (0, 9, 0, True, None), (-1, 9, -1, True, None),
    (1, 9, 1, True, 0.11), (1, 0.30, 0, True, None),
]
def sim(w, x, y, vx0, plan, walk):
    d1, tsw, d2, jump, rel = plan
    p = Player(x, y); p.vx = vx0; p.on_ground = True; p.coyote = COYOTE
    dt = 1 / 60; t = 0.0
    while t < 4.0:
        d = d1 if t < tsw else d2
        held = jump and (rel is None or t < rel)
        ev = step(w, p, dt, d < 0, d > 0, held, jump and t == 0)
        t += dt
        if "dead" in ev or "pit" in ev: return None
        if p.on_ground and t > dt * 3:
            if walk:
                if abs(p.x - x) >= 12 or t > 0.5: return p
            else:
                return p
        if walk and not p.on_ground and p.vy == 0 and False: return None
    return None

def solvable(rows):
    lv = Level(rows); w = World(lv, dynamic=False)
    ex, ey = lv.exit
    goal_x = ex * TILE - 6
    sx, sy = lv.spawn
    start = Player(sx, sy)
    # opusc na ziemie
    for _ in range(60): step(w, start, 1 / 60, 0, 0, False, False)
    seen = set(); heap = []
    def push(p):
        k = (int(p.x // 12), round(p.y))
        if k in seen: return
        seen.add(k); heapq.heappush(heap, (-p.x, k, p.x, p.y))
    push(start)
    steps = 0
    while heap and steps < 6000:
        _, _, x, y = heapq.heappop(heap); steps += 1
        if x >= goal_x and abs(y - ((ey + 1) * TILE - PH)) < 3: return True
        for dirn in (1, -1):
            q = sim(w, x, y, dirn * SPEED, (dirn, 9, dirn, False, None), True)
            if q: push(q)
        for pl in PLANS:
            q = sim(w, x, y, pl[0] * SPEED if pl[0] else 0.0, pl, False)
            if q: push(q)
    return False

def to_text(lvl, rows):
    world = (lvl - 1) // 10
    return f"#HM level={lvl} world={world + 1} name={NAMES[world]}\n" + "\n".join(rows) + "\n"

def make(lvl):
    for variant in range(40):
        rows = build(lvl, variant)
        if solvable(rows): return lvl, variant, rows
    raise RuntimeError(f"poziom {lvl} nie przeszedl walidacji")

if __name__ == "__main__":
    from multiprocessing import Pool
    a = [int(v) for v in sys.argv[1:]]
    lo, hi = (a[0], a[1]) if len(a) == 2 else (1, 100)
    out = ROOT / "assets" / "levels"; out.mkdir(parents=True, exist_ok=True)
    with Pool() as pool:
        for lvl, variant, rows in pool.imap_unordered(make, range(lo, hi + 1)):
            (out / f"level_{lvl:03d}.txt").write_text(to_text(lvl, rows), encoding="utf-8")
            print(f"level {lvl:3d} ok  wariant={variant} szerokosc={len(rows[0])}", flush=True)
