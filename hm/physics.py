"""Fizyka gry - czysty Python (bez Qt), uzywana tez przez walidator poziomow."""
TILE = 36
PW, PH = 22, 32            # hitbox gracza
GRAV = 1800.0
MAXFALL = 900.0
SPEED = 250.0
ACC_G, ACC_A, FRIC, DRAG = 2600.0, 1800.0, 2800.0, 500.0
JUMP = -592.0
BOUNCE = -880.0
JUMP_CUT = -230.0
COYOTE, JBUF = 0.09, 0.10

SOLID = "#="
HAZ_FLOOR = "^"

class Player:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.coyote = self.jbuf = 0.0
        self.face = 1
        self.anim = 0.0
        self.no_cut = False
        self.inv = 0.0
        self.alive = True

class Enemy:
    W, H = 28, 26
    def __init__(self, tx, ty):
        self.x = tx * TILE + (TILE - self.W) / 2
        self.y = (ty + 1) * TILE - self.H
        self.dir = -1
        self.t = 0.0
    def rect(self):
        return (self.x + 2, self.y + 2, self.W - 4, self.H - 2)

class Level:
    """Poziom wczytany z pliku tekstowego."""
    def __init__(self, rows, number=1, world=0):
        self.number, self.world = number, world
        self.h = len(rows)
        self.w = max(len(r) for r in rows)
        self.grid = [list(r.ljust(self.w, ".")) for r in rows]
        self.spawn = (TILE, TILE)
        self.exit = None
        self.checkpoints = []
        self.enemy_spawns = []
        self.coin_list = []
        self.secret_groups = 0
        for ty in range(self.h):
            for tx in range(self.w):
                ch = self.grid[ty][tx]
                if ch == "S":
                    self.spawn = self.stand_pos(tx, ty)
                    self.grid[ty][tx] = "."
                elif ch == "E":
                    self.exit = (tx, ty)
                elif ch == "K":
                    self.checkpoints.append((tx, ty))
                elif ch == "w":
                    self.enemy_spawns.append((tx, ty))
                    self.grid[ty][tx] = "."
                elif ch in "oi":
                    self.coin_list.append((tx, ty))
        self.coin_index = {c: i for i, c in enumerate(self.coin_list)}
    @staticmethod
    def stand_pos(tx, ty):
        return (tx * TILE + (TILE - PW) / 2, (ty + 1) * TILE - PH)

class World:
    """Stan dynamiczny poziomu: kruszace sie platformy, kolce czasowe, wrogowie."""
    CRUMBLE_T, RESPAWN_T = 0.45, 2.6
    def __init__(self, level: Level, dynamic=True):
        self.lv = level
        self.dyn = dynamic
        self.t = 0.0
        self.crumble = {}
        self.fallen = {}
        self.revealed = set()
        self.enemies = [Enemy(x, y) for x, y in level.enemy_spawns] if dynamic else []

    def tile(self, tx, ty):
        lv = self.lv
        if tx < 0 or tx >= lv.w or ty < 0:
            return "#"
        if ty >= lv.h:
            return "."
        return lv.grid[ty][tx]

    def solid(self, tx, ty):
        ch = self.tile(tx, ty)
        if ch in SOLID:
            return True
        return ch == "c" and (tx, ty) not in self.fallen

    def tspike_on(self, tx):
        if not self.dyn:
            return False
        ph = (self.t + tx * 0.37) % 2.6
        return ph >= 1.7

    def tspike_warn(self, tx):
        ph = (self.t + tx * 0.37) % 2.6
        return 1.35 <= ph < 1.7

    def update(self, dt, player=None):
        if not self.dyn:
            return
        self.t += dt
        for k in list(self.crumble):
            self.crumble[k] += dt
            if self.crumble[k] >= self.CRUMBLE_T:
                del self.crumble[k]
                self.fallen[k] = 0.0
        for k in list(self.fallen):
            self.fallen[k] += dt
            if self.fallen[k] >= self.RESPAWN_T:
                tx, ty = k
                if player is None or not _overlap((player.x, player.y, PW, PH), (tx * TILE, ty * TILE, TILE, TILE)):
                    del self.fallen[k]
        for e in self.enemies:
            e.t += dt
            e.x += e.dir * 55 * dt
            fx = e.x + (e.W if e.dir > 0 else 0) + e.dir * 2
            tx, ty = int(fx // TILE), int((e.y + e.H - 1) // TILE)
            if self.solid(tx, ty) or not self.solid(tx, ty + 1):
                e.dir = -e.dir
                e.x += e.dir * 55 * dt * 2

    def reveal(self, tx, ty):
        """Odslania cala grupe falszywych kafelkow. True gdy nowa grupa."""
        if (tx, ty) in self.revealed or self.tile(tx, ty) not in "Fhi":
            return False
        stack = [(tx, ty)]
        while stack:
            x, y = stack.pop()
            if (x, y) in self.revealed or self.tile(x, y) not in "Fhi":
                continue
            self.revealed.add((x, y))
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return True

def _overlap(a, b):
    return a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and a[1] < b[1] + b[3] and a[1] + a[3] > b[1]

def hazard_rects(w: World, tx, ty, ch):
    x, y = tx * TILE, ty * TILE
    if ch == "^" or (ch == "t" and w.tspike_on(tx)):
        return (x + 5, y + 14, TILE - 10, TILE - 14)
    if ch == "v":
        return (x + 5, y, TILE - 10, 22)
    if ch == "<":
        return (x, y + 5, 22, TILE - 10)
    if ch == ">":
        return (x + 14, y + 5, 22, TILE - 10)
    if ch == "M":
        return (x + 4, y + 8, TILE - 8, TILE - 8)
    return None

def step(w: World, p: Player, dt, left, right, held, pressed):
    """Jeden krok fizyki. Zwraca liste zdarzen: jump, bounce, dead, pit, land."""
    ev = []
    lv = w.lv
    d = (1 if right else 0) - (1 if left else 0)
    acc = ACC_G if p.on_ground else ACC_A
    if d:
        p.face = d
        tgt = d * SPEED
        a = acc * (1.6 if p.vx * d < 0 else 1.0) * dt
        if p.vx < tgt:
            p.vx = min(tgt, p.vx + a)
        elif p.vx > tgt:
            p.vx = max(tgt, p.vx - a)
    else:
        f = (FRIC if p.on_ground else DRAG) * dt
        p.vx = 0.0 if abs(p.vx) <= f else p.vx - f * (1 if p.vx > 0 else -1)

    p.jbuf = JBUF if pressed else max(0.0, p.jbuf - dt)
    p.coyote = COYOTE if p.on_ground else max(0.0, p.coyote - dt)
    if p.jbuf > 0 and p.coyote > 0:
        p.vy = JUMP
        p.jbuf = p.coyote = 0.0
        p.on_ground = False
        p.no_cut = False
        ev.append("jump")
    if not held and p.vy < JUMP_CUT and not p.no_cut:
        p.vy = JUMP_CUT
    if p.vy >= 0:
        p.no_cut = False
    p.vy = min(MAXFALL, p.vy + GRAV * dt)

    # --- ruch w poziomie
    p.x += p.vx * dt
    x0, x1 = int(p.x // TILE), int((p.x + PW - 0.001) // TILE)
    y0, y1 = int(p.y // TILE), int((p.y + PH - 0.001) // TILE)
    for ty in range(y0, y1 + 1):
        for tx in range(x0, x1 + 1):
            if w.solid(tx, ty):
                if p.vx > 0:
                    p.x = tx * TILE - PW
                elif p.vx < 0:
                    p.x = (tx + 1) * TILE
                p.vx = 0.0
                x0, x1 = int(p.x // TILE), int((p.x + PW - 0.001) // TILE)
    # --- ruch w pionie
    was_ground = p.on_ground
    p.on_ground = False
    p.y += p.vy * dt
    x0, x1 = int(p.x // TILE), int((p.x + PW - 0.001) // TILE)
    y0, y1 = int(p.y // TILE), int((p.y + PH - 0.001) // TILE)
    for ty in range(y0, y1 + 1):
        for tx in range(x0, x1 + 1):
            if w.solid(tx, ty):
                if p.vy > 0:
                    p.y = ty * TILE - PH
                    p.on_ground = True
                    if w.dyn and w.tile(tx, ty) == "c":
                        w.crumble.setdefault((tx, ty), 0.0)
                elif p.vy < 0:
                    p.y = (ty + 1) * TILE
                p.vy = 0.0
                y0, y1 = int(p.y // TILE), int((p.y + PH - 0.001) // TILE)
    if p.on_ground and not was_ground:
        ev.append("land")
    if p.on_ground and w.dyn:
        for tx in range(x0, x1 + 1):
            ty = int((p.y + PH + 1) // TILE)
            if w.tile(tx, ty) == "c" and (tx, ty) not in w.fallen:
                w.crumble.setdefault((tx, ty), 0.0)
    if p.on_ground:
        p.anim += abs(p.vx) * dt
    p.inv = max(0.0, p.inv - dt)

    # --- trampoliny, zagrozenia
    rect = (p.x + 3, p.y + 3, PW - 6, PH - 4)
    x0, x1 = int(p.x // TILE) - 1, int((p.x + PW) // TILE) + 1
    y0, y1 = int(p.y // TILE) - 1, int((p.y + PH) // TILE) + 1
    for ty in range(y0, y1 + 1):
        for tx in range(x0, x1 + 1):
            ch = w.tile(tx, ty)
            if ch == "B":
                if p.vy >= 0 and _overlap((p.x, p.y, PW, PH), (tx * TILE + 2, ty * TILE + 14, TILE - 4, TILE - 14)):
                    p.vy = BOUNCE
                    p.on_ground = False
                    p.no_cut = True
                    ev.append("bounce")
            elif p.inv <= 0 and ch in "^vt<>M":
                hr = hazard_rects(w, tx, ty, ch)
                if hr and _overlap(rect, hr):
                    ev.append("dead")
    if p.inv <= 0:
        for e in w.enemies:
            if _overlap(rect, e.rect()):
                ev.append("dead")
    if p.y > lv.h * TILE + 40:
        ev.append("pit")
    return ev
