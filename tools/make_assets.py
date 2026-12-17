"""Generuje dzwieki (assets/sounds/*.wav) oraz Ikona.ico. Oryginalne - wlasnosc Command Prompt Games."""
import math, struct, wave, random
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SR = 22050

def write(name, samples):
    p = ROOT / "assets" / "sounds" / f"{name}.wav"; p.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))

def tone(f0, f1, dur, vol=0.5, kind="sine", decay=3.0):
    n = int(SR * dur); out = []; ph = 0.0
    for i in range(n):
        t = i / n; f = f0 + (f1 - f0) * t
        ph += 2 * math.pi * f / SR
        v = math.sin(ph) if kind == "sine" else (1 if math.sin(ph) > 0 else -1) * 0.6 if kind == "square" else (2 * (ph / (2 * math.pi) % 1) - 1)
        out.append(v * vol * math.exp(-decay * t) * min(1, i / 120))
    return out

def seq(*parts):
    r = []
    for p in parts: r += p
    return r

def mix(a, b):
    n = max(len(a), len(b)); a = a + [0] * (n - len(a)); b = b + [0] * (n - len(b))
    return [x + y for x, y in zip(a, b)]

write("jump", tone(300, 640, 0.16, 0.45, "square", 4))
write("bounce", mix(tone(180, 760, 0.32, 0.5, "sine", 2.5), tone(360, 1100, 0.28, 0.2, "sine", 3)))
write("coin", seq(tone(988, 988, 0.06, 0.4, "square", 1), tone(1319, 1319, 0.16, 0.4, "square", 4)))
write("death", seq(tone(520, 380, 0.12, 0.5, "square", 1), tone(380, 90, 0.5, 0.5, "saw", 3)))
write("win", seq(*[tone(f, f, 0.14, 0.45, "square", 2) for f in (523, 659, 784)], tone(1047, 1047, 0.45, 0.45, "square", 3)))
write("click", tone(700, 500, 0.05, 0.35, "square", 5))
write("checkpoint", seq(tone(659, 659, 0.08, 0.4, "sine", 2), tone(880, 880, 0.2, 0.4, "sine", 4)))
write("secret", seq(*[tone(f, f, 0.1, 0.4, "sine", 2) for f in (392, 523, 659, 784, 1047)]))
write("land", tone(120, 70, 0.06, 0.25, "sine", 6))

# --- ikona: brazowy grzyb na zielonym tle
from PIL import Image, ImageDraw
S = 256
im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((8, 8, S - 8, S - 8), 44, fill=(86, 176, 96, 255))
d.rounded_rectangle((8, S // 2, S - 8, S - 8), 44, fill=(64, 140, 78, 255))
d.rectangle((8, S // 2, S - 8, S // 2 + 40), fill=(86, 176, 96, 255)); d.rounded_rectangle((8, 8, S - 8, S - 8), 44, outline=(30, 80, 40, 255), width=6)
d.rounded_rectangle((98, 128, 158, 204), 16, fill=(246, 226, 188, 255), outline=(120, 80, 40, 255), width=4)
d.pieslice((40, 56, 216, 176), 180, 360, fill=(150, 92, 46, 255), outline=(80, 48, 22, 255), width=5)
d.rectangle((40, 116, 216, 126), fill=(150, 92, 46, 255))
for (cx, cy, r) in ((90, 100, 14), (130, 84, 12), (168, 104, 12)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(214, 168, 112, 255))
d.ellipse((112, 150, 124, 166), fill=(40, 30, 20, 255)); d.ellipse((134, 150, 146, 166), fill=(40, 30, 20, 255))
im.save(ROOT / "Ikona.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
im.save(ROOT / "assets" / "icon.png")
print("assets ok")
