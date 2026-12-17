"""Wczytywanie poziomow z assets/levels oraz definicje swiatow (biomow)."""
from .core import asset
from .physics import Level

# top,bottom nieba | gora dalekiego planu | blizszy plan | ziemia: korpus, gorna warstwa, ciemna | deco
BIOMES = [
    dict(sky=("#6fc3f2", "#dff4ff"), far="#8fcf9a", near="#5fae6c", body="#7a5230", top="#58b84f", dark="#3f2814", deco="hills"),
    dict(sky=("#f6c76a", "#fdeec6"), far="#ebc27c", near="#d9a85c", body="#c28c43", top="#edd08a", dark="#7f5524", deco="dunes"),
    dict(sky=("#17122b", "#3a2f58"), far="#2a2142", near="#3a2f58", body="#4b4160", top="#7d6f9c", dark="#352c47", deco="cave"),
    dict(sky=("#86addb", "#e0ebf6"), far="#9aa7bd", near="#7b8aa3", body="#6a6a78", top="#c9c9d6", dark="#43434f", deco="peaks"),
    dict(sky=("#b5e4ff", "#f6fcff"), far="#cfeaf8", near="#a7d6ec", body="#7fbfe0", top="#f2fbff", dark="#4d93b8", deco="snow"),
    dict(sky=("#5b7650", "#a9bd93"), far="#6d8660", near="#4c6844", body="#4b3b2b", top="#6a8a3e", dark="#33281c", deco="swamp"),
    dict(sky=("#2b0b0b", "#d8531e"), far="#5a1a14", near="#7a2418", body="#3b2a2a", top="#8d321d", dark="#241818", deco="lava"),
    dict(sky=("#0a1040", "#2f3f8f"), far="#16205e", near="#1d2c78", body="#2f2f55", top="#3f8e5d", dark="#1e1e3a", deco="stars"),
    dict(sky=("#4cc3f7", "#bdf0ff"), far="#5fd0d8", near="#3eb5c0", body="#d4bd78", top="#f5e8b8", dark="#9a8444", deco="waves"),
    dict(sky=("#5eadff", "#eaf5ff"), far="#ffffff", near="#dbe9f8", body="#b4c8e6", top="#ffffff", dark="#7d97c0", deco="clouds"),
]

_cache = {}
def load_level(n: int) -> Level:
    n = max(1, min(100, n))
    if n in _cache:
        return _cache[n]
    lines = asset("levels", f"level_{n:03d}.txt").read_text(encoding="utf-8").splitlines()
    if lines and lines[0].startswith("#HM"):
        lines = lines[1:]
    lv = Level([l for l in lines if l.strip()], number=n, world=(n - 1) // 10)
    _cache[n] = lv
    return lv

def world_of(n: int) -> int:
    return (n - 1) // 10
