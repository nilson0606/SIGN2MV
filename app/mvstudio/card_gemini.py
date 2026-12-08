"""Gemini-authored minimalist picture cards (v3): shared semantic core & router.

Dispatches four completely independent, original drawing engines — each with
its own character proportions, wardrobe, 16-emotion facial-feature renderer,
and architectural/landscape world:

  - "modern"  (極簡_gemini・現代) -> card_gemini_modern.py
  - "ancient" (極簡_gemini・古風) -> card_gemini_ancient.py
  - "cute"    (極簡_gemini・可愛) -> card_gemini_cute.py
  - "scifi"   (極簡_gemini・科幻) -> card_gemini_scifi.py

All four share SIGN2MV's song plan (`w2|place|light|weather|subject|prop|frame|pos|n|extra`),
10 colour tones, 16 FACES emotions, quantities (1..5), family CAST (`who`),
verb/preposition frames (`give`/`under`/`toward`), 1,477 card_icons, ~500
card_emoji, and 105 card_parts landmarks.
"""
from __future__ import annotations

import colorsys
import math
import random
import re
import zlib
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

W, H = 1920, 1080
SW, SH = 2880, 1620
SC = SW / W

VARIANTS = ("modern", "ancient", "cute", "scifi")
# Backward-compatible aliases for earlier v2 variants if encountered in saved cards.json
VARIANT_ALIASES = {
    "sil": "modern",
    "geo": "modern",
    "mist": "ancient",
    "line": "scifi",
}

WATER_PLACES = {
    "sea", "lake", "pier", "riverbank", "bridge",
    "coast", "river", "harbor", "island", "boardwalk", "reeds", "waterfall", "pond",
}
INDOOR_PLACES = {"classroom", "room", "cafe", "library", "train"}
NEW_WORLDS: Tuple[str, ...] = (
    "amusement",
    "observatory",
    "lighthouse_cliff",
    "shrine_torii",
    "conservatory",
    "sakura_crossing",
    "concert_stage",
    "aquarium",
    "hotair_sky",
    "alley_shops",
    "windmill_valley",
    "cathedral_hall",
    "camp_bonfire",
    "metro_platform",
    "autumn_gorge",
    "rooftop_skyline",
)
WATER_NEW_WORLDS = frozenset({"lighthouse_cliff", "aquarium", "autumn_gorge", "rooftop_skyline"})
_EXTRA_RE = re.compile(r"^(-|[a-z]+)\.([1-5])\.([moafegcp])$")

_LEGACY_MAP: Dict[str, Tuple[str, str, str, str, str, str]] = {
    "opening": ("hill", "dawn", "clear", "none", "birds", "wide"),
    "ending": ("sea", "dusk", "clear", "none", "stars", "wide"),
    "sea": ("sea", "day", "clear", "duo_back", "birds", "wide"),
    "mountain": ("hill", "golden", "clear", "solo_back", "none", "wide"),
    "sunny_field": ("meadow", "day", "clear", "solo_open", "dandelion", "wide"),
    "rain_meadow": ("meadow", "overcast", "rain", "solo_back", "umbrella", "mid"),
    "rain_together": ("street", "dusk", "rain", "duo_back", "umbrella", "mid"),
    "umbrella_wait": ("busstop", "overcast", "rain", "solo_front", "umbrella", "mid"),
    "window_rain": ("room", "overcast", "rain", "solo_sit", "none", "window"),
    "window_quiet": ("room", "dusk", "clear", "solo_sit", "stars", "window"),
    "shooting_star": ("hill", "night", "clear", "duo_stars", "shooting", "wide"),
    "city_night": ("rooftop", "night", "clear", "solo_back", "stars", "wide"),
    "rooftops_sunset": ("rooftop", "sunset", "clear", "duo_sit", "birds", "wide"),
    "bench_sunset": ("park", "sunset", "clear", "duo_sit", "leaves", "mid"),
    "blossom_meet": ("park", "dawn", "clear", "duo_face", "petals", "mid"),
    "bike_road": ("road", "golden", "clear", "solo_walk", "bike", "wide"),
    "farewell_train": ("station", "sunset", "clear", "duo_apart", "none", "mid"),
    "classroom_heart": ("classroom", "golden", "clear", "duo_sit", "hearts", "mid"),
    "school_bell": ("school", "day", "clear", "solo_walk", "birds", "wide"),
    "corridor_pass": ("school", "golden", "clear", "duo_apart", "none", "mid"),
    "path_leaves": ("forest", "golden", "clear", "solo_walk", "leaves", "mid"),
    "horizon_birds": ("pier", "dawn", "clear", "solo_back", "birds", "wide"),
    "balloons": ("park", "day", "clear", "duo_front", "balloons", "wide"),
    "clover": ("meadow", "day", "clear", "solo_crouch", "clover", "mid"),
    "letter": ("room", "golden", "clear", "solo_sit", "letter", "still"),
    "photos": ("room", "sunset", "clear", "none", "frames", "photo"),
    "red_thread": ("bridge", "dusk", "clear", "duo_apart", "thread", "mid"),
    "wings": ("rooftop", "dawn", "clear", "solo_open", "wings", "sil"),
    "arms_open": ("hill", "golden", "clear", "solo_open", "birds", "sil"),
    "calling": ("street", "night", "clear", "solo_front", "phone", "mid"),
    "watching": ("pier", "night", "clear", "solo_back", "bigmoon", "moon"),
    "shield": ("hill", "dusk", "rain", "duo_hug", "none", "sil"),
    "smile_tear": ("lake", "sunset", "clear", "solo_front", "petals", "close"),
    "tear_dusk": ("sea", "dusk", "rain", "solo_back", "tears", "mid"),
}

_LANDMARK_SHAPES: Optional[Dict[str, Tuple[bool, List[Tuple[Any, ...]]]]] = None


# ---------------------------------------------------------------------------
# Shared colour, spec, and semantic data utilities
# ---------------------------------------------------------------------------
def shift_rgb(col: Tuple[int, int, int], hue_deg: float, sat_mul: float = 1.0, lum_add: float = 0.0) -> Tuple[int, int, int]:
    h, l, s = colorsys.rgb_to_hls(col[0] / 255.0, col[1] / 255.0, col[2] / 255.0)
    h = (h + hue_deg / 360.0) % 1.0
    s = max(0.0, min(1.0, s * sat_mul))
    l = max(0.0, min(1.0, l + lum_add))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def lerp_rgb(a: Tuple[int, int, int], b: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
    )


def rgba(col: Tuple[int, int, int], alpha: int = 255) -> Tuple[int, int, int, int]:
    return (col[0], col[1], col[2], max(0, min(255, int(alpha))))


def parse_spec(spec: str) -> Dict[str, Any]:
    """Parse cardworld spec string into a clean dictionary."""
    parts = str(spec).split("|")
    if len(parts) >= 9 and parts[0].startswith("w"):
        try:
            n_val = int(parts[8])
        except ValueError:
            n_val = 0
        face, count, who = "", 1, "m"
        if len(parts) >= 10:
            m = _EXTRA_RE.match(parts[9])
            if m:
                face = "" if m.group(1) == "-" else m.group(1)
                count = int(m.group(2))
                who = m.group(3)
        place, light, weather, subject, prop, frame, pos = parts[1:8]
    elif spec in _LEGACY_MAP:
        place, light, weather, subject, prop, frame = _LEGACY_MAP[spec]
        pos, n_val, face, count, who = "c", 0, "", 1, "m"
    else:
        place, light, weather, subject, prop, frame = "hill", "golden", "clear", "solo_front", "none", "mid"
        pos, n_val, face, count, who = "c", 0, "", 1, "m"

    bits = str(place).split(".")
    if len(bits) >= 3:
        base, terrain, landmark, front = bits[0], bits[0], bits[1], bits[2]
        view = bits[3] if len(bits) >= 4 else ""
    else:
        base, terrain, landmark, front, view = place, place, "", "none", ""

    # Default face when none specified: gentle smile (or sad for lonely/sad subjects)
    if not face:
        if any(k in subject for k in ("crouch", "cover", "apart", "away", "ground")):
            face = "sad"
        elif prop in ("tears", "broken", "raincloud"):
            face = "tear"
        elif prop in ("hearts", "ring"):
            face = "love"
        else:
            face = "smile"

    return {
        "spec": spec,
        "place": place, "base": base, "terrain": terrain, "landmark": landmark, "front": front, "view": view,
        "light": light, "weather": weather, "subject": subject, "prop": prop, "frame": frame, "pos": pos,
        "n": n_val, "face": face, "count": count, "who": who,
    }


def make_seed(tag: str, spec: str, seed: int, n_var: int) -> int:
    return (zlib.crc32(f"gemini3:{tag}:{spec}".encode("utf-8")) + int(seed or 0) * 37 + n_var * 97) & 0xFFFFFFFF


def cycle_variant(tag: str, spec: str, seed: int, n_var: int, look: int = 0, choices: int = 3) -> int:
    """Deterministic base variant per card that rotates through all choices cleanly on re-roll (`look`)."""
    n_c = max(1, int(choices))
    base = random.Random(make_seed(tag, spec, seed, n_var)).randrange(n_c)
    return (base + int(look or 0)) % n_c


def song_cast_seed(world: Optional[Dict[str, Any]], seed: int) -> int:
    """Stable song-level seed for character identity (gender, hair, outfit) so the same protagonist stays
    visually consistent across all lines and emotions within one song."""
    base = int(seed or 0)
    if isinstance(world, dict):
        hue = int(world.get("hue", 0) or 0)
        pal = world.get("palette")
        p0 = int(round(float(pal[0]))) if isinstance(pal, (list, tuple)) and pal else 0
        base = (base * 131 + hue * 17 + p0 * 31) & 0x7FFFFFFF
    return (zlib.crc32(f"cast:{base}".encode("utf-8")) & 0x7FFFFFFF) or 1


def world_hue(world: Optional[Dict[str, Any]], seed: int) -> Tuple[float, float]:
    if isinstance(world, dict):
        pal = world.get("palette")
        if isinstance(pal, (list, tuple)) and len(pal) == 2:
            return float(pal[0]) * 0.5, 0.92 + (float(pal[1]) - 1.0) * 0.35
    return (((seed % 25) - 12) * 0.5 if seed else 0.0), 1.0


def resolve_cast_roles(subject: str, frame: str, who: str, seed: int) -> List[str]:
    """Return 1 or 2 role strings from {'girl', 'boy', 'mother', 'father', 'grandma', 'grandpa', 'child'}."""
    if not subject or subject == "none" or frame in ("still", "hands"):
        return []
    is_duo = subject.startswith("duo") or frame == "give" or who == "p"
    who_role = {"a": "mother", "f": "father", "e": "grandma", "g": "grandpa", "c": "child"}.get(who, "")
    if is_duo:
        if who == "p":
            return ["father", "mother"]
        if who_role:
            return ["girl" if seed % 2 == 0 else "boy", who_role]
        return ["boy", "girl"]
    if who_role:
        return [who_role]
    if who == "o":
        return ["boy" if seed % 2 == 0 else "girl"]
    return ["girl" if seed % 2 == 0 else "boy"]


_LANDMARK_WORLD: Dict[str, Tuple[str, str]] = {
    "ferris": ("world", "amusement"), "carousel": ("world", "amusement"), "rollercoaster": ("world", "amusement"),
    "observatory": ("world", "observatory"), "telescope": ("world", "observatory"),
    "lighthouse": ("world", "lighthouse_cliff"),
    "torii": ("world", "shrine_torii"), "temple": ("world", "shrine_torii"), "pagoda": ("world", "shrine_torii"), "greatwall": ("world", "shrine_torii"),
    "gazebo": ("world", "conservatory"), "cherry": ("world", "conservatory"), "wishtree": ("world", "conservatory"), "moongate": ("world", "conservatory"), "weddingarch": ("world", "conservatory"),
    "trainpass": ("world", "sakura_crossing"),
    "piano": ("world", "concert_stage"), "fountain": ("world", "concert_stage"), "statue": ("world", "concert_stage"), "heartsign": ("world", "concert_stage"),
    "bigship": ("world", "aquarium"), "fishingboat": ("world", "aquarium"), "rowboat": ("world", "aquarium"),
    "hotair": ("world", "hotair_sky"), "skylanterns": ("world", "hotair_sky"), "cablecar": ("world", "hotair_sky"),
    "bookshop": ("world", "alley_shops"), "teahouse": ("world", "alley_shops"), "bakery": ("world", "alley_shops"),
    "windmill": ("world", "windmill_valley"), "windturbine": ("world", "windmill_valley"), "waterwheel": ("world", "windmill_valley"),
    "chapel": ("world", "cathedral_hall"), "castle": ("world", "cathedral_hall"), "palace": ("world", "cathedral_hall"), "museum": ("world", "cathedral_hall"), "clocktower": ("world", "cathedral_hall"),
    "treehouse": ("world", "camp_bonfire"), "hotspring": ("world", "camp_bonfire"), "porchswing": ("world", "camp_bonfire"), "watchtower": ("world", "camp_bonfire"),
    "maple": ("world", "autumn_gorge"), "archbridge": ("world", "autumn_gorge"), "farbridge": ("world", "autumn_gorge"),
    "eiffel": ("world", "rooftop_skyline"),
}

_SCENE_POOLS: Dict[str, Tuple[Tuple[str, str], ...]] = {
    "indoor": (
        ("indoor", "room"), ("world", "conservatory"), ("world", "cathedral_hall"),
        ("world", "aquarium"), ("world", "concert_stage"), ("indoor", "library"),
        ("indoor", "cafe"), ("indoor", "train"), ("indoor", "classroom"),
    ),
    "water": (
        ("world", "lighthouse_cliff"), ("world", "aquarium"), ("world", "autumn_gorge"),
        ("world", "rooftop_skyline"), ("water", "boardwalk"), ("water", "bridge"),
        ("water", "waterfall"), ("water", "river"), ("water", "coast"),
    ),
    "urban": (
        ("world", "alley_shops"), ("world", "metro_platform"), ("world", "concert_stage"),
        ("world", "amusement"), ("world", "rooftop_skyline"), ("world", "sakura_crossing"),
        ("world", "cathedral_hall"), ("urban", "lantern_street"), ("urban", "plaza"),
        ("urban", "highway"), ("urban", "station"), ("urban", "rooftop"),
    ),
    "mountain": (
        ("world", "observatory"), ("world", "hotair_sky"), ("world", "shrine_torii"),
        ("world", "camp_bonfire"), ("world", "windmill_valley"), ("world", "autumn_gorge"),
        ("mountain", "aurora"), ("mountain", "desert"), ("mountain", "canyon"),
        ("mountain", "terraces"), ("mountain", "cloudsea"),
    ),
    "garden": (
        ("world", "windmill_valley"), ("world", "conservatory"), ("world", "camp_bonfire"),
        ("world", "sakura_crossing"), ("world", "hotair_sky"), ("world", "observatory"),
        ("world", "autumn_gorge"), ("world", "shrine_torii"), ("garden", "blossom"),
        ("garden", "lavender"), ("garden", "bamboo"), ("garden", "autumn"), ("garden", "meadow"),
    ),
    "snow": (
        ("snow", "town"), ("snow", "wild"), ("world", "observatory"),
        ("world", "shrine_torii"), ("world", "cathedral_hall"), ("world", "camp_bonfire"),
        ("world", "lighthouse_cliff"),
    ),
}


def classify_scene(info: Dict[str, Any], seed: int, look: int = 0) -> Tuple[str, str]:
    """Classify any cardworld place/terrain/weather into 36+ distinct worlds while distributing repeated
    slots and broad terrains across all classic & new full-canvas scenes within every MV."""
    base = str(info.get("base") or "").lower()
    terrain = str(info.get("terrain") or "").lower()
    landmark = str(info.get("landmark") or "").lower()
    view = str(info.get("view") or "").lower()
    weather = str(info.get("weather") or "").lower()
    frame = str(info.get("frame") or "").lower()
    n_val = int(info.get("n") or 0)
    look_i = int(look or 0)
    keys = {base, terrain}

    # Scene-only hash (excludes face/who/count so facial-emotion variations preserve the same background)
    sc_key = f"{info.get('place','')}|{info.get('light','')}|{weather}|{frame}|{info.get('pos','')}|{n_val}|{int(seed)}"
    sc_hash = zlib.crc32(sc_key.encode("utf-8"))

    # Priority 1: signature landmark maps cleanly to its full architectural world on first pass
    if landmark in _LANDMARK_WORLD and look_i == 0 and n_val == 0 and not view:
        return _LANDMARK_WORLD[landmark]

    # Priority 2: explicit specific places/terrains preserve their iconic scene on look == 0 & n == 0
    if look_i == 0 and n_val == 0 and not view:
        if base in ("cafe", "library", "classroom", "train"):
            return "indoor", base
        if base == "busstop":
            return "world", "metro_platform"
        if base in ("fair",):
            return "world", "amusement"
        if base in ("alley", "oldtown"):
            return "world", "alley_shops"
        if keys & {"rooftop", "rooftops"}:
            return "world", "rooftop_skyline"
        if keys & {"snowtown"}:
            return "snow", "town"
        if keys & {"waterfall"}:
            return "water", "waterfall"
        if keys & {"bridge", "canal"}:
            return "water", "bridge"
        if keys & {"boardwalk"}:
            return "water", "boardwalk"
        if keys & {"station"}:
            return "urban", "station"
        if keys & {"highway"}:
            return "urban", "highway"
        if keys & {"plaza"}:
            return "urban", "plaza"
        if keys & {"market"}:
            return "urban", "lantern_street"
        if keys & {"aurora"}:
            return "mountain", "aurora"
        if keys & {"dunes", "desert"}:
            return "mountain", "desert"
        if keys & {"canyon"}:
            return "mountain", "canyon"
        if keys & {"terraces"}:
            return "mountain", "terraces"
        if keys & {"lavender"}:
            return "garden", "lavender"
        if keys & {"bamboo"}:
            return "garden", "bamboo"

    # Priority 3: domain-aware expansion across classic + 16 new full-screen worlds
    if base in INDOOR_PLACES:
        pool = _SCENE_POOLS["indoor"]
    elif weather == "snow" or (keys & {"snow", "snowtown", "glacier", "ice", "winter"}):
        pool = _SCENE_POOLS["snow"]
    elif frame == "mirror" or (keys & WATER_PLACES):
        pool = _SCENE_POOLS["water"]
    elif keys & {"rooftop", "rooftops", "street", "alley", "station", "busstop", "school", "market",
                 "fair", "stairs", "skyline", "town", "oldtown", "plaza", "tracks", "highway", "road", "city", "downtown"}:
        pool = _SCENE_POOLS["urban"]
    elif keys & {"cloudsea", "mountain", "mountains", "peaks", "cliff", "canyon", "valley", "ridge", "volcano",
                 "aurora", "terraces", "desert", "dune", "dunes", "hill", "hills"}:
        pool = _SCENE_POOLS["mountain"]
    elif keys & {"bamboo", "forest", "woods", "orchard", "flowers", "flowerfield", "park", "garden",
                 "lavender", "meadow", "grass", "field", "savanna", "sakura", "cherry", "maple", "autumn", "wheat"}:
        pool = _SCENE_POOLS["garden"]
    else:
        pool = (
            _SCENE_POOLS["mountain"][:4]
            + _SCENE_POOLS["garden"][:4]
            + _SCENE_POOLS["water"][:4]
            + _SCENE_POOLS["urban"][:4]
        )
    return pool[(sc_hash + look_i * 5) % len(pool)]


def resolve_pose(subject: str, frame: str, weather: str) -> str:
    """Map cardworld's 40+ subject poses into expressive actions honoured by all 4 Gemini engines."""
    s = str(subject or "").lower()
    if frame == "give":
        return "give"
    if "hug" in s or "embrace" in s:
        return "hug"
    if "hands" in s:
        return "hands"
    if "lean" in s or "comfort" in s:
        return "lean"
    if "pray" in s or "heart" in s:
        return "pray"
    if "apart" in s:
        return "apart"
    if "sit" in s or "bench" in s or "ground" in s:
        return "sit"
    if "jump" in s or "cheer" in s:
        return "jump"
    if "dance" in s or "open" in s:
        return "dance"
    if "think" in s or "chin" in s or "cover" in s or "crouch" in s:
        return "think"
    if weather == "rain":
        return "umbrella"
    if "walk" in s or "run" in s or "chase" in s or frame == "toward":
        return "walk"
    if "wave" in s or "reach" in s or "point" in s:
        return "wave"
    return "stand"


def is_back_view(subject: str, frame: str) -> bool:
    """Whether the figure(s) face away from the camera (no front face visible)."""
    if frame in ("moon", "far", "sil"):
        return True
    return any(k in subject for k in ("_back", "_backs", "_away", "_stars"))


def load_landmark_shapes() -> Dict[str, Tuple[bool, List[Tuple[Any, ...]]]]:
    global _LANDMARK_SHAPES
    if _LANDMARK_SHAPES is not None:
        return _LANDMARK_SHAPES
    out: Dict[str, Tuple[bool, List[Tuple[Any, ...]]]] = {}
    try:
        from . import card_parts
        for raw_line in card_parts.LANDMARKS.strip().splitlines():
            bits = raw_line.strip().split("|")
            if len(bits) < 5:
                continue
            name, flags, shapes_str = bits[0].strip(), bits[1].strip(), bits[4].strip()
            wide = "w" in flags
            ops: List[Tuple[Any, ...]] = []
            for tok in shapes_str.split(";"):
                tok = tok.strip()
                if not tok:
                    continue
                fs = tok.split()
                kind = fs[0]
                try:
                    if kind == "r" and len(fs) >= 4:
                        x0, y0 = map(float, fs[1].split(","))
                        x1, y1 = map(float, fs[2].split(","))
                        rad = float(fs[4]) if len(fs) >= 5 else 0.0
                        ops.append(("r", x0, y0, x1, y1, fs[3], rad))
                    elif kind == "w" and len(fs) >= 3:
                        x0, y0 = map(float, fs[1].split(","))
                        x1, y1 = map(float, fs[2].split(","))
                        ops.append(("w", x0, y0, x1, y1))
                    elif kind == "g" and len(fs) >= 3:
                        gx, gy = map(float, fs[1].split(","))
                        ops.append(("g", gx, gy, float(fs[2])))
                    elif kind == "e" and len(fs) >= 5:
                        cx, cy = map(float, fs[1].split(","))
                        ops.append(("e", cx, cy, float(fs[2]), float(fs[3]), fs[4]))
                    elif kind in ("p", "l") and len(fs) >= 4:
                        w_val = 2.0
                        end_i = len(fs) - 1
                        if kind == "l":
                            try:
                                w_val = float(fs[-1])
                                end_i = len(fs) - 2
                            except ValueError:
                                end_i = len(fs) - 1
                        col_code = fs[end_i]
                        pts = [tuple(map(float, pt.split(","))) for pt in fs[1:end_i]]
                        if pts:
                            ops.append((kind, pts, col_code, w_val))
                except (ValueError, IndexError):
                    continue
            if ops:
                out[name] = (wide, ops)
    except Exception:
        pass
    _LANDMARK_SHAPES = out
    return out


# ---------------------------------------------------------------------------
# Supersampled drawing canvas
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, seed: int):
        self.r = random.Random(seed)
        self.im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    @staticmethod
    def p(v: float) -> int:
        return int(round(v * SC))

    def poly(self, pts: Sequence[Tuple[float, float]], fill: Optional[Tuple[int, ...]] = None,
             outline: Optional[Tuple[int, ...]] = None, w: float = 2.5) -> None:
        if len(pts) < 3:
            return
        q = [(self.p(x), self.p(y)) for x, y in pts]
        if fill is not None:
            self.d.polygon(q, fill=fill)
        if outline is not None:
            self.d.line(q + [q[0]], fill=outline, width=max(1, self.p(w)), joint="curve")

    def ell(self, cx: float, cy: float, rx: float, ry: float, fill: Optional[Tuple[int, ...]] = None,
            outline: Optional[Tuple[int, ...]] = None, w: float = 2.5) -> None:
        box = [self.p(cx - rx), self.p(cy - ry), self.p(cx + rx), self.p(cy + ry)]
        self.d.ellipse(box, fill=fill, outline=outline, width=max(1, self.p(w)) if outline else 0)

    def rect(self, x0: float, y0: float, x1: float, y1: float, fill: Optional[Tuple[int, ...]] = None,
             outline: Optional[Tuple[int, ...]] = None, w: float = 2.5, r: float = 0.0) -> None:
        box = [self.p(x0), self.p(y0), self.p(x1), self.p(y1)]
        if r > 0:
            self.d.rounded_rectangle(box, radius=self.p(r), fill=fill, outline=outline, width=max(1, self.p(w)) if outline else 0)
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=max(1, self.p(w)) if outline else 0)

    def line(self, pts: Sequence[Tuple[float, float]], col: Tuple[int, ...], w: float = 3.0) -> None:
        if len(pts) < 2:
            return
        self.d.line([(self.p(x), self.p(y)) for x, y in pts], fill=col, width=max(1, self.p(w)), joint="curve")

    def arc(self, cx: float, cy: float, rx: float, ry: float, a0: float, a1: float,
            col: Tuple[int, ...], w: float = 3.0) -> None:
        box = [self.p(cx - rx), self.p(cy - ry), self.p(cx + rx), self.p(cy + ry)]
        self.d.arc(box, a0, a1, fill=col, width=max(1, self.p(w)))

    def pieslice(self, cx: float, cy: float, rx: float, ry: float, a0: float, a1: float,
                 fill: Tuple[int, ...], outline: Optional[Tuple[int, ...]] = None, w: float = 2.0) -> None:
        box = [self.p(cx - rx), self.p(cy - ry), self.p(cx + rx), self.p(cy + ry)]
        self.d.pieslice(box, a0, a1, fill=fill, outline=outline, width=max(1, self.p(w)) if outline else 0)

    def glow_dot(self, cx: float, cy: float, radius: float, col: Tuple[int, int, int], alpha: int = 210) -> None:
        if radius <= 26.0:
            for mult, af in ((3.0, 0.10), (1.9, 0.25), (1.0, 1.0)):
                self.ell(cx, cy, radius * mult, radius * mult, fill=rgba(col, int(alpha * af)))
            return
        # Smooth multi-step Gaussian-like falloff so large halos never show hard concentric rings
        steps = 8
        for k in range(steps, 0, -1):
            t = k / steps
            mult = 1.0 + t * 1.4
            af = ((1.0 - t * 0.88) ** 2.2) * 0.42
            self.ell(cx, cy, radius * mult, radius * mult, fill=rgba(col, max(2, int(alpha * af))))

    def composite_onto(self, base_rgb: Image.Image, blur_px: float = 0.0, bloom: float = 0.0) -> Image.Image:
        layer = self.im.resize((W, H), Image.LANCZOS)
        if blur_px > 0:
            layer = layer.filter(ImageFilter.GaussianBlur(blur_px))
        out = base_rgb.convert("RGBA")
        if bloom > 0:
            b = layer.filter(ImageFilter.GaussianBlur(4.5))
            ba = b.split()[3].point(lambda v: int(v * bloom))
            b.putalpha(ba)
            out.alpha_composite(b)
        out.alpha_composite(layer)
        return out.convert("RGB")


# ---------------------------------------------------------------------------
# Shared sky gradient, water reflection, semantic icon & landmark re-renderers
# ---------------------------------------------------------------------------
def gradient_sky(c0: Tuple[int, int, int], c1: Tuple[int, int, int], c2: Tuple[int, int, int],
                 orb_xy: Optional[Tuple[float, float]] = None, orb_r: float = 75.0,
                 glow_col: Tuple[int, int, int] = (255, 245, 225), glow_strength: float = 0.36,
                 mid_stop: float = 0.52) -> Image.Image:
    gw, gh = 960, 540
    y = np.linspace(0.0, 1.0, gh, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, gw, dtype=np.float32)[None, :]
    a0, a1, a2 = np.array(c0, np.float32), np.array(c1, np.float32), np.array(c2, np.float32)
    t1 = np.clip(y / mid_stop, 0.0, 1.0)
    t2 = np.clip((y - mid_stop) / (1.0 - mid_stop), 0.0, 1.0)
    t1s = t1 * t1 * (3.0 - 2.0 * t1)
    t2s = t2 * t2 * (3.0 - 2.0 * t2)
    sky = np.where(
        y[:, :, None] < mid_stop,
        a0[None, None, :] * (1.0 - t1s[:, :, None]) + a1[None, None, :] * t1s[:, :, None],
        a1[None, None, :] * (1.0 - t2s[:, :, None]) + a2[None, None, :] * t2s[:, :, None],
    )
    if orb_xy is not None and glow_strength > 0:
        ox, oy = orb_xy[0] / W, orb_xy[1] / H
        dx = (x - ox) * (W / H)
        dy = y - oy
        d2 = dx * dx + dy * dy
        gl = np.array(glow_col, np.float32)[None, None, :]
        halo = np.exp(-d2 / 0.24) * glow_strength + np.exp(-d2 / max(0.005, (orb_r / H) ** 2 * 2.6)) * (glow_strength * 0.9)
        sky = sky + (gl - sky) * np.clip(halo[:, :, None], 0.0, 0.90)
    return Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8), "RGB").resize((W, H), Image.BICUBIC)


def water_reflect(img: Image.Image, horizon_y: int, water_rgb: Tuple[int, int, int],
                  rim_rgb: Tuple[int, int, int], orb_xy: Optional[Tuple[float, float]],
                  seed: int, clarity: float = 0.55) -> Image.Image:
    hy = max(120, min(H - 80, int(horizon_y)))
    arr = np.asarray(img, dtype=np.float32).copy()
    wh = H - hy
    if wh <= 10:
        return img
    src_h = min(hy, int(wh * 1.05))
    src = arr[hy - src_h : hy, :, :][::-1]
    idx_y = np.linspace(0, src.shape[0] - 1, wh).astype(np.int32)
    refl = src[idx_y]
    yy = np.linspace(0.0, 1.0, wh, dtype=np.float32)
    phase = (seed % 100) * 0.31
    amp = 1.5 + 9.0 * (yy ** 1.3)
    shifts = (np.sin(yy * (18.0 + 32.0 * yy) * math.pi + phase) * amp).astype(np.int32)
    cols = np.arange(W, dtype=np.int32)[None, :]
    rip_x = np.clip(cols + shifts[:, None], 0, W - 1)
    rippled = refl[np.arange(wh, dtype=np.int32)[:, None], rip_x]
    wt = np.array(water_rgb, np.float32)[None, None, :]
    mix_k = (clarity * (1.0 - 0.30 * yy))[:, None, None]
    water = rippled * mix_k + wt * ((1.0 - 0.32 * yy)[:, None, None]) * (1.0 - mix_k)
    rim = np.array(rim_rgb, np.float32)[None, None, :]
    if orb_xy is not None:
        xx = np.arange(W, dtype=np.float32)[None, :]
        spread = (26.0 + 170.0 * (yy ** 1.15))[:, None]
        glint = np.exp(-((xx - orb_xy[0]) ** 2) / (2.0 * spread * spread)) * ((0.55 + 0.45 * np.sin(yy[:, None] * 170.0 + phase)) ** 2) * 0.42
        water = water + (rim - water) * np.clip(glint[:, :, None], 0.0, 0.65)
    arr[hy:, :, :] = np.clip(water, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def _draw_core_prop(c: Canvas, prop: str, cx: float, cy: float, size_px: float,
                    tint_fn, alpha: int, outline_col: Optional[Tuple[int, ...]],
                    glow_col: Optional[Tuple[int, int, int]]) -> bool:
    """Clean original vector drawings for cardworld's 27 core props (lantern, umbrella, letter, hearts, etc.)."""
    s = size_px * 0.5
    acc = rgba(tint_fn((238, 122, 118)), alpha)
    warm = rgba(tint_fn((252, 214, 126)), alpha)
    cool = rgba(tint_fn((138, 198, 246)), alpha)
    leaf = rgba(tint_fn((126, 196, 134)), alpha)
    paper = rgba(tint_fn((250, 244, 232)), alpha)
    ink = outline_col or rgba(tint_fn((56, 60, 82)), min(255, alpha))
    lw = max(2.0, s * 0.065)

    if prop == "lantern":
        if glow_col:
            c.glow_dot(cx, cy, s * 0.95, glow_col, int(alpha * 0.45))
        c.line([(cx, cy - s * 1.0), (cx, cy - s * 0.62)], ink, lw)
        c.rect(cx - s * 0.28, cy - s * 0.66, cx + s * 0.28, cy - s * 0.52, fill=ink, r=s * 0.06)
        c.ell(cx, cy, s * 0.52, s * 0.58, fill=acc, outline=ink, w=lw * 0.8)
        c.ell(cx, cy, s * 0.24, s * 0.42, fill=warm)
        c.rect(cx - s * 0.26, cy + s * 0.52, cx + s * 0.26, cy + s * 0.66, fill=ink, r=s * 0.06)
        c.line([(cx, cy + s * 0.66), (cx, cy + s * 1.02)], warm, lw * 1.1)
        return True
    if prop == "umbrella":
        c.pieslice(cx, cy + s * 0.08, s * 0.88, s * 0.68, 180, 360, fill=acc, outline=ink, w=lw * 0.8)
        c.line([(cx, cy - s * 0.68), (cx, cy + s * 0.72)], ink, lw)
        c.arc(cx + s * 0.14, cy + s * 0.70, s * 0.14, s * 0.14, 0, 180, ink, lw)
        return True
    if prop == "letter":
        c.rect(cx - s * 0.74, cy - s * 0.48, cx + s * 0.74, cy + s * 0.48, fill=paper, outline=ink, w=lw, r=s * 0.08)
        c.line([(cx - s * 0.72, cy - s * 0.44), (cx, cy + s * 0.10), (cx + s * 0.72, cy - s * 0.44)], ink, lw)
        c.ell(cx, cy + s * 0.08, s * 0.15, s * 0.15, fill=acc)
        return True
    if prop == "hearts":
        for dx, dy, k in ((-0.26, -0.05, 0.55), (0.30, -0.22, 0.36), (0.14, 0.28, 0.28)):
            hx, hy, hs = cx + dx * s, cy + dy * s, s * k
            c.ell(hx - hs * 0.32, hy - hs * 0.16, hs * 0.38, hs * 0.38, fill=acc)
            c.ell(hx + hs * 0.32, hy - hs * 0.16, hs * 0.38, hs * 0.38, fill=acc)
            c.poly([(hx - hs * 0.68, hy - hs * 0.02), (hx + hs * 0.68, hy - hs * 0.02), (hx, hy + hs * 0.72)], fill=acc)
        return True
    if prop in ("stars", "shooting", "fireflies", "dots"):
        if prop == "shooting":
            c.line([(cx - s * 0.85, cy + s * 0.42), (cx + s * 0.42, cy - s * 0.32)], warm, lw * 1.4)
        for dx, dy, k in ((0.0, 0.0, 0.56), (-0.48, -0.34, 0.26), (0.50, 0.32, 0.24)):
            sx, sy, sr = cx + dx * s, cy + dy * s, s * k
            if glow_col:
                c.glow_dot(sx, sy, sr * 0.75, glow_col, int(alpha * 0.55))
            pts = [(sx + math.cos(k2 * math.pi / 4) * (sr if k2 % 2 == 0 else sr * 0.32),
                    sy + math.sin(k2 * math.pi / 4) * (sr if k2 % 2 == 0 else sr * 0.32)) for k2 in range(8)]
            c.poly(pts, fill=warm)
        return True
    if prop == "birds":
        for dx, dy, k in ((-0.36, -0.18, 0.42), (0.28, 0.14, 0.34), (0.44, -0.32, 0.24)):
            bx, by, bs = cx + dx * s, cy + dy * s, s * k
            c.arc(bx - bs * 0.5, by, bs * 0.55, bs * 0.36, 200, 355, ink, lw * 1.1)
            c.arc(bx + bs * 0.5, by, bs * 0.55, bs * 0.36, 185, 340, ink, lw * 1.1)
        return True
    if prop in ("petals", "leaves", "clover"):
        col = leaf if prop in ("leaves", "clover") else acc
        for dx, dy in ((-0.32, -0.22), (0.24, 0.08), (-0.12, 0.34)):
            c.ell(cx + dx * s, cy + dy * s, s * 0.26, s * 0.15, fill=col, outline=ink, w=lw * 0.5)
        return True
    if prop == "notes":
        for dx, dy in ((-0.26, 0.10), (0.26, -0.12)):
            nx, ny = cx + dx * s, cy + dy * s
            c.ell(nx, ny, s * 0.20, s * 0.14, fill=acc, outline=ink, w=lw * 0.6)
            c.line([(nx + s * 0.16, ny), (nx + s * 0.16, ny - s * 0.62), (nx + s * 0.42, ny - s * 0.48)], ink, lw * 1.1)
        return True
    if prop == "plane":
        c.poly([(cx - s * 0.78, cy + s * 0.12), (cx + s * 0.80, cy - s * 0.42), (cx + s * 0.18, cy + s * 0.56)], fill=paper, outline=ink, w=lw)
        c.line([(cx - s * 0.20, cy + s * 0.24), (cx + s * 0.80, cy - s * 0.42)], ink, lw * 0.8)
        return True
    if prop == "balloons":
        for dx, dy, col in ((-0.26, -0.18, acc), (0.24, -0.02, warm), (0.02, -0.34, cool)):
            bx, by = cx + dx * s, cy + dy * s
            c.line([(bx, by + s * 0.38), (cx, cy + s * 0.88)], ink, lw * 0.7)
            c.ell(bx, by, s * 0.28, s * 0.34, fill=col, outline=ink, w=lw * 0.7)
        return True
    if prop == "clock":
        c.ell(cx, cy, s * 0.68, s * 0.68, fill=paper, outline=ink, w=lw * 1.1)
        c.line([(cx, cy), (cx, cy - s * 0.42)], ink, lw * 1.1)
        c.line([(cx, cy), (cx + s * 0.32, cy + s * 0.14)], acc, lw)
        return True
    if prop == "rainbow":
        for k, col in enumerate((acc, warm, leaf, cool)):
            rr = s * (0.92 - k * 0.14)
            c.arc(cx, cy + s * 0.32, rr, rr * 0.82, 185, 355, col, lw * 2.0)
        return True
    if prop == "wings":
        for side in (-1, 1):
            c.poly([(cx + side * s * 0.08, cy + s * 0.16), (cx + side * s * 0.86, cy - s * 0.44),
                    (cx + side * s * 0.72, cy + s * 0.26), (cx + side * s * 0.22, cy + s * 0.42)], fill=paper, outline=ink, w=lw * 0.8)
        return True
    if prop in ("tears", "bubbles"):
        for dx, dy, k in ((-0.24, -0.12, 0.36), (0.26, 0.16, 0.28), (0.04, -0.36, 0.20)):
            c.ell(cx + dx * s, cy + dy * s, s * k, s * k * (1.25 if prop == "tears" else 1.0), fill=cool, outline=paper, w=lw * 0.6)
        return True
    if prop == "kite":
        c.poly([(cx, cy - s * 0.68), (cx + s * 0.52, cy - s * 0.08), (cx, cy + s * 0.42), (cx - s * 0.52, cy - s * 0.08)], fill=acc, outline=ink, w=lw)
        c.line([(cx, cy + s * 0.42), (cx - s * 0.18, cy + s * 0.74), (cx + s * 0.12, cy + s * 0.96)], warm, lw)
        return True
    if prop == "bike":
        c.ell(cx - s * 0.46, cy + s * 0.24, s * 0.28, s * 0.28, fill=None, outline=ink, w=lw)
        c.ell(cx + s * 0.46, cy + s * 0.24, s * 0.28, s * 0.28, fill=None, outline=ink, w=lw)
        c.line([(cx - s * 0.46, cy + s * 0.24), (cx - s * 0.06, cy - s * 0.22), (cx + s * 0.46, cy + s * 0.24),
                (cx - s * 0.06, cy + s * 0.24), (cx - s * 0.46, cy + s * 0.24)], acc, lw)
        return True
    if prop == "bigmoon":
        c.ell(cx, cy, s * 0.72, s * 0.72, fill=warm)
        return True
    return False


def draw_icon_harmonised(c: Canvas, prop: str, cx: float, cy: float, size_px: float,
                         tint_fn, alpha: int = 232, outline_col: Optional[Tuple[int, ...]] = None,
                         glow_col: Optional[Tuple[int, int, int]] = None, wireframe: bool = False) -> bool:
    """Re-render any of the 1,477 card_icons, 500 card_emoji, OR cardworld's 27 core props."""
    if not prop or prop == "none":
        return False
    entry = None
    try:
        from . import card_icons
        entry = card_icons.TABLE.get(prop) or card_icons.TABLE.get(f"e_{prop}")
    except Exception:
        entry = None
    if not entry:
        return _draw_core_prop(c, prop, cx, cy, size_px, tint_fn, alpha, outline_col, glow_col)
    ops = entry[2]
    u = size_px / 100.0
    ox, oy = cx - size_px * 0.5, cy - size_px * 0.5
    if glow_col is not None:
        c.glow_dot(cx, cy, size_px * 0.42, glow_col, int(alpha * 0.32))

    for op in ops:
        kind = op[0]
        if kind == "emoji":
            try:
                from . import card_emoji
                px = max(16, int(round(size_px * SC)))
                layers = card_emoji._layers(op[1], px)
                rgb = np.zeros((px, px, 3), np.uint8)
                cover = np.zeros((px, px), bool)
                for raw_col, mask in layers:
                    rgb[mask] = tint_fn(raw_col)
                    cover |= mask
                al_arr = cover.astype(np.uint8) * alpha
                stamp = Image.fromarray(np.dstack([rgb, al_arr]), "RGBA")
                if wireframe and outline_col is not None:
                    a_im = stamp.split()[3]
                    edge = ImageChops.subtract(a_im.filter(ImageFilter.MaxFilter(5)), a_im)
                    out_s = Image.new("RGBA", (px, px), outline_col)
                    out_s.putalpha(edge)
                    stamp = out_s
                c.im.alpha_composite(stamp, (int(round(ox * SC)), int(round(oy * SC))))
            except Exception:
                if glow_col:
                    c.glow_dot(cx, cy, size_px * 0.25, glow_col, alpha)
        elif kind == "p":
            col = rgba(tint_fn(op[2]), alpha)
            c.poly([(ox + px * u, oy + py * u) for px, py in op[1]],
                   fill=None if wireframe else col, outline=outline_col if (wireframe or outline_col) else None, w=2.2)
        elif kind == "e":
            col = rgba(tint_fn(op[5]), alpha)
            c.ell(ox + op[1] * u, oy + op[2] * u, op[3] * u, op[4] * u,
                  fill=None if wireframe else col, outline=outline_col, w=2.2)
        elif kind == "r":
            rad = float(op[6]) if len(op) > 6 else 0.0
            col = rgba(tint_fn(op[5]), alpha)
            c.rect(ox + op[1] * u, oy + op[2] * u, ox + op[3] * u, oy + op[4] * u,
                   fill=None if wireframe else col, outline=outline_col, w=2.2, r=rad * u)
        elif kind == "l":
            lw = float(op[3]) if len(op) > 3 else 4.0
            col = outline_col if (wireframe and outline_col) else rgba(tint_fn(op[2]), alpha)
            c.line([(ox + px * u, oy + py * u) for px, py in op[1]], col, max(2.0, lw * u * 0.72))
    return True


def _draw_core_landmark(c: Canvas, landmark: str, cx: float, base_y: float, scale: float,
                        col_map: Dict[str, Tuple[int, int, int]], win_col: Tuple[int, int, int],
                        outline_col: Optional[Tuple[int, ...]], wireframe: bool) -> bool:
    """Clean original vector silhouettes for cardworld's built-in landmarks (ferris, lighthouse, windmill, etc.)."""
    s = scale
    main = None if wireframe else rgba(col_map.get("M", (78, 86, 114)), 235)
    acc = None if wireframe else rgba(col_map.get("R", (224, 116, 112)), 235)
    wall = None if wireframe else rgba(col_map.get("W", (236, 232, 224)), 235)
    ol = outline_col or rgba(col_map.get("M", (78, 86, 114)), 235)
    win = rgba(win_col, 230)

    if landmark == "ferris":
        wy = base_y - 190 * s
        rr = 148 * s
        c.line([(cx - 88 * s, base_y), (cx, wy), (cx + 88 * s, base_y)], ol, 6 * s)
        c.ell(cx, wy, rr, rr, fill=None, outline=ol, w=5 * s)
        c.ell(cx, wy, rr * 0.72, rr * 0.72, fill=None, outline=ol, w=2.2 * s)
        for k in range(12):
            ang = k * math.pi / 6.0
            px, py = cx + math.cos(ang) * rr, wy + math.sin(ang) * rr
            c.line([(cx, wy), (px, py)], ol, 2.0 * s)
            c.rect(px - 11 * s, py - 9 * s, px + 11 * s, py + 11 * s, fill=acc or win, outline=ol, w=1.6 * s, r=4 * s)
            c.glow_dot(px, py, 5 * s, win_col, 150)
        return True
    if landmark == "lighthouse":
        c.poly([(cx - 42 * s, base_y), (cx - 26 * s, base_y - 255 * s), (cx + 26 * s, base_y - 255 * s), (cx + 42 * s, base_y)],
               fill=wall, outline=ol, w=2.5 * s)
        for dy in (60, 140, 210):
            w0 = (42 - dy * 0.06) * s
            c.rect(cx - w0, base_y - dy * s - 22 * s, cx + w0, base_y - dy * s, fill=acc, outline=ol if wireframe else None)
        c.rect(cx - 28 * s, base_y - 285 * s, cx + 28 * s, base_y - 255 * s, fill=win, outline=ol, w=2 * s)
        c.poly([(cx - 34 * s, base_y - 285 * s), (cx, base_y - 322 * s), (cx + 34 * s, base_y - 285 * s)], fill=acc, outline=ol, w=2 * s)
        # Sweeping beacon beam
        c.poly([(cx, base_y - 270 * s), (cx - 290 * s, base_y - 340 * s), (cx - 270 * s, base_y - 225 * s)], fill=rgba(win_col, 55))
        c.poly([(cx, base_y - 270 * s), (cx + 290 * s, base_y - 340 * s), (cx + 270 * s, base_y - 225 * s)], fill=rgba(win_col, 55))
        c.glow_dot(cx, base_y - 270 * s, 20 * s, win_col, 225)
        return True
    if landmark == "windmill":
        c.poly([(cx - 48 * s, base_y), (cx - 28 * s, base_y - 210 * s), (cx + 28 * s, base_y - 210 * s), (cx + 48 * s, base_y)],
               fill=wall, outline=ol, w=2.4 * s)
        c.pieslice(cx, base_y - 208 * s, 32 * s, 28 * s, 180, 360, fill=acc or main or ol)
        hy = base_y - 196 * s
        for k in range(4):
            ang = math.pi / 4 + k * math.pi / 2
            ex, ey = cx + math.cos(ang) * 125 * s, hy + math.sin(ang) * 125 * s
            c.line([(cx, hy), (ex, ey)], ol, 5 * s)
            px, py = -math.sin(ang) * 18 * s, math.cos(ang) * 18 * s
            c.poly([(cx + math.cos(ang) * 28 * s, hy + math.sin(ang) * 28 * s), (ex, ey),
                    (ex + px, ey + py), (cx + math.cos(ang) * 28 * s + px, hy + math.sin(ang) * 28 * s + py)],
                   fill=acc, outline=ol, w=1.8 * s)
        return True
    if landmark in ("castle", "chapel", "clocktower"):
        c.rect(cx - 70 * s, base_y - 165 * s, cx + 70 * s, base_y, fill=main, outline=ol, w=2.2 * s)
        for dx, th in ((-58, 225), (0, 275), (58, 225)) if landmark == "castle" else ((0, 270),):
            c.rect(cx + (dx - 24) * s, base_y - th * s, cx + (dx + 24) * s, base_y, fill=main, outline=ol, w=2.2 * s)
            c.poly([(cx + (dx - 30) * s, base_y - th * s), (cx + dx * s, base_y - (th + 58) * s), (cx + (dx + 30) * s, base_y - th * s)],
                   fill=acc, outline=ol, w=2.0 * s)
        c.ell(cx, base_y - 200 * s, 18 * s, 18 * s, fill=win, outline=ol, w=1.8 * s)
        return True
    if landmark in ("bigtree", "cherry", "maple"):
        c.rect(cx - 18 * s, base_y - 155 * s, cx + 18 * s, base_y, fill=main, outline=ol, w=2.2 * s)
        canopy = acc if landmark in ("cherry", "maple") else main
        for dx, dy, rx, ry in ((0, -210, 115, 78), (-72, -172, 74, 58), (74, -170, 76, 56)):
            c.ell(cx + dx * s, base_y + dy * s, rx * s, ry * s, fill=canopy, outline=ol, w=2.0 * s)
        return True
    if landmark == "hotair":
        by = base_y - 265 * s
        c.ell(cx, by, 76 * s, 88 * s, fill=acc, outline=ol, w=2.4 * s)
        c.ell(cx, by, 32 * s, 86 * s, fill=wall, outline=ol, w=1.8 * s)
        c.line([(cx - 24 * s, by + 82 * s), (cx - 14 * s, by + 118 * s)], ol, 2 * s)
        c.line([(cx + 24 * s, by + 82 * s), (cx + 14 * s, by + 118 * s)], ol, 2 * s)
        c.rect(cx - 18 * s, by + 118 * s, cx + 18 * s, by + 142 * s, fill=main, outline=ol, w=2 * s, r=3 * s)
        return True
    if landmark in ("cabin", "barn", "gazebo", "greenhouse", "observatory"):
        c.rect(cx - 72 * s, base_y - 105 * s, cx + 72 * s, base_y, fill=wall, outline=ol, w=2.2 * s)
        if landmark == "observatory":
            c.pieslice(cx, base_y - 102 * s, 74 * s, 72 * s, 180, 360, fill=main, outline=ol, w=2.2 * s)
        else:
            c.poly([(cx - 90 * s, base_y - 100 * s), (cx, base_y - 178 * s), (cx + 90 * s, base_y - 100 * s)], fill=acc, outline=ol, w=2.2 * s)
        c.rect(cx - 18 * s, base_y - 68 * s, cx + 18 * s, base_y - 34 * s, fill=win, outline=ol, w=1.6 * s)
        return True
    if landmark == "sailboats":
        for dx, sc_b in ((-70, 0.9), (60, 0.72)):
            bx = cx + dx * s
            c.poly([(bx - 48 * s * sc_b, base_y - 8 * s), (bx + 48 * s * sc_b, base_y - 8 * s),
                    (bx + 32 * s * sc_b, base_y + 10 * s), (bx - 32 * s * sc_b, base_y + 10 * s)], fill=main, outline=ol, w=1.8 * s)
            c.poly([(bx, base_y - 12 * s), (bx, base_y - 120 * s * sc_b), (bx + 44 * s * sc_b, base_y - 20 * s)], fill=wall, outline=ol, w=1.8 * s)
        return True
    if landmark == "farbridge":
        c.line([(cx - 320 * s, base_y - 36 * s), (cx + 320 * s, base_y - 36 * s)], ol, 6 * s)
        for px in (-220, 0, 220):
            c.line([(cx + px * s, base_y), (cx + px * s, base_y - 135 * s)], ol, 8 * s)
        c.arc(cx - 110 * s, base_y - 135 * s, 110 * s, 75 * s, 0, 180, ol, 3.5 * s)
        c.arc(cx + 110 * s, base_y - 135 * s, 110 * s, 75 * s, 0, 180, ol, 3.5 * s)
        return True
    return False


def draw_parts_landmark(c: Canvas, landmark: str, cx: float, base_y: float, scale: float,
                        col_map: Dict[str, Tuple[int, int, int]], win_col: Tuple[int, int, int],
                        outline_col: Optional[Tuple[int, ...]] = None, wireframe: bool = False) -> bool:
    """Re-render any of card_parts' 105 landmarks or cardworld's built-in landmarks in a style's own grammar."""
    if not landmark or landmark == "none":
        return False
    entry = load_landmark_shapes().get(landmark)
    if not entry:
        return _draw_core_landmark(c, landmark, cx, base_y, scale, col_map, win_col, outline_col, wireframe)
    wide, ops = entry
    u = 3.5 * scale
    ox = (W * 0.5 - 50.0 * u) if wide else (cx - 50.0 * u)
    oy = base_y - 100.0 * u
    default_c = col_map.get("M", (90, 96, 118))
    ext_map = dict(col_map)
    ext_map.setdefault("H", col_map.get("M", default_c))
    ext_map.setdefault("E", col_map.get("R", default_c))
    ext_map.setdefault("A", col_map.get("R", default_c))
    ext_map.setdefault("L", col_map.get("W", default_c))
    ext_map.setdefault("G", col_map.get("M", default_c))
    for op in ops:
        k = op[0]
        if k == "w":
            c.rect(ox + op[1] * u, oy + op[2] * u, ox + op[3] * u, oy + op[4] * u, fill=rgba(win_col, 225))
        elif k == "g":
            c.glow_dot(ox + op[1] * u, oy + op[2] * u, max(6.0, op[3] * u * 0.42), win_col, 155)
        elif k == "r":
            col = rgba(ext_map.get(op[5], default_c), 238)
            c.rect(ox + op[1] * u, oy + op[2] * u, ox + op[3] * u, oy + op[4] * u,
                   fill=None if wireframe else col, outline=outline_col, w=2.0, r=op[6] * u)
        elif k == "e":
            col = rgba(ext_map.get(op[5], default_c), 238)
            c.ell(ox + op[1] * u, oy + op[2] * u, op[3] * u, op[4] * u,
                  fill=None if wireframe else col, outline=outline_col, w=2.0)
        elif k == "p":
            col = rgba(ext_map.get(op[2], default_c), 240)
            c.poly([(ox + px * u, oy + py * u) for px, py in op[1]],
                   fill=None if wireframe else col, outline=outline_col, w=2.0)
        elif k == "l":
            col = outline_col if (wireframe and outline_col) else rgba(ext_map.get(op[2], default_c), 235)
            c.line([(ox + px * u, oy + py * u) for px, py in op[1]], col, max(2.0, op[3] * u * 0.45))
    return True


def stage_prop_positions(frame: str, anchors: List[Dict[str, Any]], ground: float,
                         count: int, n_var: int, r: random.Random,
                         orb_xy: Optional[Tuple[float, float]] = None, orb_r: float = 0.0) -> List[Tuple[float, float, float]]:
    """Return list of (cx, cy, size_px) for staging prop(s) with verb frames, count (1..5), and 4-way diversity,
    automatically avoiding overlap with the sun/moon orb."""
    ref_x = anchors[0]["head"][0] if anchors else 960.0
    n_items = max(1, min(5, count))
    if frame == "give" and len(anchors) >= 2:
        gx = (anchors[0]["hand_r"][0] + anchors[1]["hand_l"][0]) * 0.5
        gy = (anchors[0]["hand_r"][1] + anchors[1]["hand_l"][1]) * 0.5 - 18
        return [(gx, gy, 136.0)]
    if frame == "under":
        ux = 960.0 if not anchors else sum(a["head"][0] for a in anchors) / len(anchors)
        return [(ux, 240.0, 245.0)]
    if frame == "toward":
        tx = 1400.0 if ref_x < 960 else 520.0
        return [(tx, ground - 220.0, 190.0)]

    def _clear_orb(px: float, py: float) -> Tuple[float, float]:
        if orb_xy is not None and math.hypot(px - orb_xy[0], py - orb_xy[1]) < orb_r + 140.0:
            px = (W - px) if abs(W - px - orb_xy[0]) > abs(px - orb_xy[0]) else max(220.0, min(W - 220.0, px - 280.0))
        return px, py

    mode = n_var % 4
    if mode == 0:
        bx = 600.0 if (orb_xy and orb_xy[0] > 960) else (1320.0 if ref_x < 960 else 600.0)
        by = 300.0
        out = []
        for k in range(n_items):
            px, py = _clear_orb(bx + (k - (n_items - 1) / 2.0) * 145.0, by + abs(k - (n_items - 1) / 2.0) * 26.0)
            out.append((px, py, 160.0 if n_items == 1 else 120.0))
        return out
    if mode == 1:
        m = max(n_items, 3)
        out = []
        for k in range(m):
            px, py = _clear_orb(360.0 + k * ((W - 720.0) / max(1, m - 1)) + r.uniform(-35, 35),
                                195.0 + (k % 2) * 110.0 + r.uniform(-20, 20))
            out.append((px, py, r.uniform(104.0, 144.0)))
        return out
    if mode == 2:
        spots = [(*_clear_orb(320.0, 290.0), 185.0), (*_clear_orb(1600.0, 300.0), 185.0)]
        return spots[: max(1, min(2, n_items))]
    # mode == 3: upper focal emblem
    mx = 580.0 if (orb_xy and orb_xy[0] > 960) else 1340.0
    out = []
    for k in range(n_items):
        px, py = _clear_orb(mx + (k - (n_items - 1) / 2.0) * 98.0, 285.0)
        out.append((px, py, 145.0 if n_items == 1 else 104.0))
    return out


def draw_foreground(c: Canvas, front: str, ground: float, fg_col: Tuple[int, int, int],
                    acc_col: Tuple[int, int, int], glow_col: Tuple[int, int, int],
                    style: str, r: random.Random) -> None:
    """Render card_parts foreground elements (lanternline, railing, flowers, reeds, stones, lamps, candles, etc.)
    in each style's own artistic grammar to create real depth (far -> mid -> near)."""
    fr = str(front or "none").lower()
    if not fr or fr == "none":
        return
    fg_a = rgba(fg_col, 232)
    acc_a = rgba(acc_col, 230)
    gl_a = rgba(glow_col, 220)

    if fr in ("lanternline", "stringlights", "bunting"):
        pts = [(float(x), 70.0 + math.sin(math.pi * x / W) * 95.0) for x in range(0, W + 1, 96)]
        c.line(pts, rgba(fg_col, 195), 3.0)
        for px, py in pts[1:-1]:
            if fr == "bunting" or style == "cute":
                c.poly([(px - 22, py), (px + 22, py), (px, py + 38)],
                       fill=acc_a if int(px) % 192 == 0 else gl_a, outline=rgba(fg_col, 130), w=1.5)
            elif style == "ancient" or fr == "lanternline":
                c.line([(px, py), (px, py + 24)], fg_a, 2.0)
                c.glow_dot(px, py + 44, 24, glow_col, 135)
                c.ell(px, py + 44, 18, 22, fill=acc_a, outline=fg_a, w=1.6)
                c.ell(px, py + 44, 8, 15, fill=gl_a)
                c.line([(px, py + 66), (px, py + 86)], gl_a, 2.2)
            else:
                c.glow_dot(px, py + 14, 14, glow_col, 200)
                c.ell(px, py + 14, 6.5, 6.5, fill=(255, 252, 240, 245))
        return

    if fr in ("railing", "fence", "balustrade"):
        ry = ground - 92.0
        if style == "ancient":
            c.rect(0, ry, W, ry + 12, fill=acc_a, outline=fg_a, w=1.6)
            c.rect(0, ry + 72, W, ry + 84, fill=acc_a)
            for px in range(80, W, 160):
                c.rect(px - 8, ry - 18, px + 8, ground + 10, fill=acc_a, outline=fg_a, w=1.4)
                c.ell(px, ry - 22, 11, 11, fill=gl_a)
                c.line([(px + 8, ry + 36), (px + 152, ry + 36)], acc_a, 3.0)
        elif style == "scifi":
            c.line([(0, ry), (W, ry)], rgba(glow_col, 220), 3.6)
            c.line([(0, ry + 42), (W, ry + 42)], rgba(acc_col, 150), 2.0)
            for px in range(120, W, 240):
                c.line([(px, ry), (px, ground + 18)], rgba(glow_col, 170), 4.0)
        elif style == "cute":
            c.rect(0, ry + 18, W, ry + 28, fill=(255, 250, 242, 235), outline=rgba(fg_col, 140), w=1.8)
            for px in range(60, W, 90):
                c.rect(px - 10, ry - 8, px + 10, ground + 10, fill=(255, 250, 242, 240), outline=rgba(fg_col, 140), w=1.8, r=6)
        else:
            c.line([(0, ry), (W, ry)], rgba(glow_col, 175), 4.0)
            c.line([(0, ry + 40), (W, ry + 40)], rgba(fg_col, 180), 2.5)
            for px in range(110, W, 220):
                c.line([(px, ry), (px, ground + 15)], fg_a, 6.0)
        return

    if fr in ("flowers", "sunflowers", "lavender", "tulips", "wildflowers", "petals"):
        for side_x0, side_x1 in ((20, 560), (1360, W - 20)):
            for _ in range(16):
                fx = r.uniform(side_x0, side_x1)
                fy = r.uniform(ground - 45, H - 35)
                fh = r.uniform(45, 110)
                c.line([(fx, fy + fh * 0.6), (fx + r.uniform(-12, 12), fy)], rgba(fg_col, 190), 3.2)
                fcol = acc_a if r.random() < 0.6 else gl_a
                frad = r.uniform(11, 20)
                c.ell(fx, fy, frad, frad * 0.85, fill=fcol)
                c.ell(fx, fy, frad * 0.35, frad * 0.35, fill=(255, 250, 225, 240))
        return

    if fr in ("reeds", "grass", "wheat", "ferns", "bushes"):
        for side_x0, side_x1 in ((0, 520), (1400, W)):
            for _ in range(24):
                gx = r.uniform(side_x0, side_x1)
                gh = r.uniform(90, 210)
                lean = r.uniform(-42, 42)
                c.line([(gx, H + 10), (gx + lean * 0.5, H - gh * 0.55), (gx + lean, H - gh)],
                       rgba(fg_col, r.randint(155, 225)), r.uniform(2.8, 5.2))
                if fr in ("reeds", "wheat"):
                    c.ell(gx + lean, H - gh, 7, 16, fill=rgba(acc_col if fr == "wheat" else fg_col, 215))
        return

    if fr in ("stones", "rocks", "steps"):
        for k in range(5):
            t = k / 4.0
            sy = ground + 12 + t * 135.0
            sw = 95.0 + t * 115.0
            sh = 16.0 + t * 14.0
            sx = W * 0.5 + math.sin(k * 1.1) * (40.0 * (1.0 - t * 0.5))
            c.ell(sx, sy, sw, sh, fill=rgba(lerp_rgb(fg_col, glow_col, 0.22), 185), outline=rgba(fg_col, 180), w=2.0)
        return

    if fr in ("lamps", "candles", "lanterns"):
        if fr == "candles":
            for cx in (220, 310, 410, 1510, 1610, 1700):
                ch = r.uniform(44, 88)
                cy = ground + r.uniform(10, 55)
                c.rect(cx - 12, cy - ch, cx + 12, cy, fill=(252, 246, 232, 235), outline=fg_a, w=1.5, r=3)
                c.glow_dot(cx, cy - ch - 14, 24, glow_col, 170)
                c.ell(cx, cy - ch - 14, 6, 12, fill=(255, 236, 150, 245))
        else:
            for lx in (210, 1710):
                if style == "ancient":
                    c.rect(lx - 26, ground - 16, lx + 26, ground + 12, fill=fg_a, r=3)
                    c.rect(lx - 11, ground - 108, lx + 11, ground - 16, fill=fg_a)
                    c.rect(lx - 24, ground - 152, lx + 24, ground - 108, fill=fg_a)
                    c.glow_dot(lx, ground - 130, 36, glow_col, 185)
                    c.rect(lx - 13, ground - 144, lx + 13, ground - 116, fill=gl_a, r=2)
                    c.poly([(lx - 42, ground - 150), (lx, ground - 182), (lx + 42, ground - 150)], fill=fg_a)
                else:
                    c.line([(lx, ground + 10), (lx, ground - 260)], fg_a, 8.0)
                    arm = lx + (54 if lx < 960 else -54)
                    c.line([(lx, ground - 255), (arm, ground - 255)], fg_a, 5.0)
                    c.glow_dot(arm, ground - 240, 28, glow_col, 200)


def draw_hands_closeup(c: G.Canvas, style: str, sleeve_l: Tuple[int, int, int],
                       sleeve_r: Tuple[int, int, int], acc_col: Tuple[int, int, int],
                       glow_col: Tuple[int, int, int], skin_col: Tuple[int, int, int]) -> None:
    """Emotional close-up of two hands reaching/holding across the center (honours frame='hands')."""
    cy = H * 0.56
    c.glow_dot(W * 0.5, cy, 240, glow_col, 130)
    if style == "scifi":
        c.ell(960, cy, 118, 118, fill=None, outline=rgba(glow_col, 155), w=2.5)
        c.glow_dot(960, cy, 52, glow_col, 125)
    if style == "ancient":
        c.poly([(-20, cy - 110), (740, cy - 58), (720, cy + 165), (-20, cy + 260)], fill=rgba(sleeve_l, 245))
        c.line([(720, cy - 58), (705, cy + 165)], rgba(acc_col, 220), 10.0)
        c.poly([(W + 20, cy - 110), (1180, cy - 58), (1200, cy + 165), (W + 20, cy + 260)], fill=rgba(sleeve_r, 245))
        c.line([(1195, cy - 58), (1210, cy + 165)], rgba(acc_col, 220), 10.0)
    elif style == "scifi":
        c.poly([(-20, cy - 82), (760, cy - 48), (760, cy + 62), (-20, cy + 105)],
               fill=rgba(sleeve_l, 245), outline=rgba(glow_col, 220), w=4.0)
        c.poly([(W + 20, cy - 82), (1160, cy - 48), (1160, cy + 62), (W + 20, cy + 105)],
               fill=rgba(sleeve_r, 245), outline=rgba(acc_col, 220), w=4.0)
    else:
        c.poly([(-20, cy - 90), (760, cy - 48), (760, cy + 66), (-20, cy + 115)], fill=rgba(sleeve_l, 245))
        c.poly([(W + 20, cy - 90), (1160, cy - 48), (1160, cy + 66), (W + 20, cy + 115)], fill=rgba(sleeve_r, 245))
    edge = rgba(lerp_rgb(skin_col, (70, 50, 50), 0.45), 185)
    c.ell(845, cy + 6, 118, 56, fill=rgba(skin_col, 250), outline=edge, w=2.5)
    c.ell(1075, cy + 6, 118, 56, fill=rgba(skin_col, 250), outline=edge, w=2.5)
    for dy in (-22, -6, 10, 26):
        c.rect(885, cy + dy - 10, 1035, cy + dy + 10, fill=rgba(skin_col, 252), outline=edge, w=2.0, r=9)
    if style == "ancient":
        c.line([(745, cy + 45), (860, cy + 92), (960, cy + 68), (1060, cy + 92), (1175, cy + 45)], rgba(acc_col, 230), 5.0)
    elif style == "cute":
        hx, hy = 960.0, cy - 115.0
        c.ell(hx - 24, hy - 10, 28, 28, fill=rgba(acc_col, 235))
        c.ell(hx + 24, hy - 10, 28, 28, fill=rgba(acc_col, 235))
        c.poly([(hx - 50, hy), (hx + 50, hy), (hx, hy + 52)], fill=rgba(acc_col, 235))


def apply_special_framing(img: Image.Image, frame: str, border_col: Tuple[int, int, int],
                          wall_col: Tuple[int, int, int], glow_col: Tuple[int, int, int],
                          weather: str, seed: int, style: str = "modern") -> Image.Image:
    r = random.Random(seed ^ 0xF123)
    if frame == "window":
        c = Canvas(seed ^ 0x22)
        wc = rgba(wall_col, 246)
        bc = rgba(border_col, 232)
        if style == "ancient":
            mask = Image.new("L", (W, H), 0)
            rad, cx, cy = 415, W // 2, H // 2 - 20
            ImageDraw.Draw(mask).ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=255)
            wall_bg = Image.new("RGB", (W, H), wall_col)
            out = Image.composite(img, wall_bg, mask)
            # Elegant silk side drapes & moon-window lattice rim
            drape = rgba(lerp_rgb(wall_col, border_col, 0.25), 215)
            c.poly([(0, 0), (390, 0), (260, 480), (330, H), (0, H)], fill=drape)
            c.poly([(W, 0), (W - 390, 0), (W - 260, 480), (W - 330, H), (W, H)], fill=drape)
            c.ell(cx, cy, rad + 18, rad + 18, fill=None, outline=bc, w=18.0)
            c.ell(cx, cy, rad + 2, rad + 2, fill=None, outline=rgba(glow_col, 185), w=4.0)
            c.line([(cx - rad, cy), (cx - rad + 92, cy)], bc, 6.0)
            c.line([(cx + rad - 92, cy), (cx + rad, cy)], bc, 6.0)
            c.line([(cx, cy - rad), (cx, cy - rad + 82)], bc, 6.0)
            c.line([(cx, cy + rad - 82), (cx, cy + rad)], bc, 6.0)
            c.glow_dot(210, 760, 120, glow_col, 85)
            return c.composite_onto(out)
        if style == "scifi":
            wx0, wy0, wx1, wy1 = 210, 88, 1710, 840
            c.rect(0, 0, wx0, H, fill=wc); c.rect(wx1, 0, W, H, fill=wc)
            c.rect(wx0, 0, wx1, wy0, fill=wc); c.rect(wx0, wy1, wx1, H, fill=wc)
            c.rect(wx0, wy0, wx1, wy1, fill=None, outline=rgba(glow_col, 225), w=5.0, r=28.0)
            c.rect(wx0 - 16, wy1 + 6, wx1 + 16, wy1 + 28, fill=rgba(lerp_rgb(wall_col, glow_col, 0.24), 235), r=6.0)
            for tx in (wx0 + 60, wx1 - 160):
                c.line([(tx, wy0 + 24), (tx + 96, wy0 + 24)], rgba(glow_col, 210), 3.2)
            # Corner HUD brackets
            for cx0, cy0, sx, sy in ((wx0 + 20, wy0 + 20, 1, 1), (wx1 - 20, wy0 + 20, -1, 1),
                                      (wx0 + 20, wy1 - 20, 1, -1), (wx1 - 20, wy1 - 20, -1, -1)):
                c.line([(cx0, cy0 + sy * 36), (cx0, cy0), (cx0 + sx * 36, cy0)], rgba(border_col, 220), 3.5)
            return c.composite_onto(img, bloom=0.28)
        if style == "cute":
            wx0, wy0, wx1, wy1 = 290, 95, 1630, 835
            c.rect(0, 0, wx0, H, fill=wc); c.rect(wx1, 0, W, H, fill=wc)
            c.rect(wx0, 0, wx1, wy0, fill=wc); c.rect(wx0, wy1, wx1, H, fill=wc)
            c.rect(0, 0, W, H, fill=None)
            c.rect(wx0, wy0, wx1, wy1, fill=None, outline=(255, 250, 242, 248), w=14.0, r=28.0)
            c.line([(960, wy0), (960, wy1)], (255, 250, 242, 240), 10.0)
            c.line([(wx0, wy0 + 240), (wx1, wy0 + 240)], (255, 250, 242, 235), 8.0)
            c.poly([(wx0, wy0), (wx0 + 195, wy0), (wx0 + 100, wy0 + 360), (wx0, wy1)], fill=rgba(border_col, 195))
            c.poly([(wx1, wy0), (wx1 - 195, wy0), (wx1 - 100, wy0 + 360), (wx1, wy1)], fill=rgba(border_col, 195))
            # Warm sill & potted daisy plant
            c.rect(wx0 - 60, wy1 + 4, wx1 + 60, wy1 + 38, fill=(255, 248, 238, 248), r=8.0)
            px_p = wx0 + 165 if seed % 2 == 0 else wx1 - 165
            c.poly([(px_p - 38, wy1 + 4), (px_p + 38, wy1 + 4), (px_p + 28, wy1 - 54), (px_p - 28, wy1 - 54)], fill=(224, 134, 112, 245))
            for ang in (-0.8, -0.35, 0.0, 0.35, 0.8):
                c.ell(px_p + math.sin(ang) * 46, wy1 - 76 - math.cos(ang) * 30, 18, 26, fill=(116, 182, 132, 242))
            c.ell(px_p, wy1 - 118, 12, 12, fill=(255, 236, 152, 245))
            return c.composite_onto(img)
        # Modern window: curtains, warm wooden sill, potted plant, indoor lamp glow & rain droplets
        wx0, wy0, wx1, wy1 = 290, 95, 1630, 825
        c.rect(0, 0, wx0, H, fill=wc)
        c.rect(wx1, 0, W, H, fill=wc)
        c.rect(0, 0, W, wy0, fill=wc)
        c.rect(0, wy1, W, H, fill=wc)
        c.rect(wx0 - 12, wy0 - 12, wx1 + 12, wy1 + 12, fill=None, outline=bc, w=16.0)
        c.line([(960, wy0), (960, wy1)], bc, 11.0)
        c.line([(wx0, wy0 + 235), (wx1, wy0 + 235)], bc, 8.0)
        # Curtain rail & softly gathered side drapes
        drape_c = lerp_rgb(wall_col, border_col, 0.28)
        c.rect(wx0 - 75, wy0 - 44, wx1 + 75, wy0 - 22, fill=rgba(lerp_rgb(border_col, (40, 36, 48), 0.35), 235), r=6.0)
        for sx in (0, 1):
            xa = wx0 - 52 if sx == 0 else wx1 + 52
            xb = wx0 + 185 if sx == 0 else wx1 - 185
            dir_s = 1 if sx == 0 else -1
            c.poly([(xa, wy0 - 24), (xb, wy0 - 24), (xa + dir_s * 68, wy0 + 360), (xa + dir_s * 124, wy1 + 8), (xa, wy1 + 8)],
                   fill=rgba(drape_c, 215))
            for fold in range(3):
                fx = xa + dir_s * (22 + fold * 32)
                c.line([(fx, wy0 - 18), (xa + dir_s * (38 + fold * 16), wy0 + 340)], rgba(lerp_rgb(drape_c, (20, 20, 30), 0.25), 140), 3.0)
        # Sill + shadow lip
        sill_c = lerp_rgb(border_col, (236, 224, 210), 0.45)
        c.rect(wx0 - 65, wy1 + 4, wx1 + 65, wy1 + 36, fill=rgba(sill_c, 245), r=4.0)
        c.rect(wx0 - 65, wy1 + 36, wx1 + 65, wy1 + 48, fill=rgba(lerp_rgb(sill_c, (20, 18, 26), 0.35), 235))
        # Potted plant on sill + cozy indoor wall sconce (opaque draw, no low-alpha Canvas overwrite)
        px_p = wx0 + 165 if seed % 2 == 0 else wx1 - 165
        c.poly([(px_p - 38, wy1 + 4), (px_p + 38, wy1 + 4), (px_p + 28, wy1 - 54), (px_p - 28, wy1 - 54)], fill=(208, 128, 102, 245))
        for ang in (-0.85, -0.4, 0.0, 0.4, 0.85):
            c.ell(px_p + math.sin(ang) * 48, wy1 - 80 - math.cos(ang) * 34, 18, 28, fill=(92, 158, 114, 240))
        lx_s = 145 if seed % 2 else W - 145
        c.rect(lx_s - 6, 480, lx_s + 6, 560, fill=rgba(border_col, 235), r=3.0)
        c.poly([(lx_s - 34, 482), (lx_s + 34, 482), (lx_s + 22, 430), (lx_s - 22, 430)], fill=rgba(glow_col, 245))
        if weather == "rain":
            for _ in range(32):
                c.glow_dot(r.uniform(wx0 + 40, wx1 - 40), r.uniform(wy0 + 40, wy1 - 40), r.uniform(4, 10), glow_col, 125)
        return c.composite_onto(img)
    if frame == "photo":
        bg = ImageEnhance.Brightness(img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).enhance(0.56)
        if style == "ancient":
            pw, ph = 1100, 636
            brocade = Image.new("RGBA", (pw + 120, ph + 140), (224, 208, 180, 255))
            bd = ImageDraw.Draw(brocade, "RGBA")
            bd.rectangle([16, 16, pw + 104, ph + 124], outline=rgba(border_col, 185), width=4)
            bd.rectangle([42, 42, pw + 78, ph + 98], outline=rgba(glow_col, 215), width=3)
            brocade.paste(img.resize((pw, ph), Image.LANCZOS).convert("RGBA"), (60, 70))
            # Corner silk mounts & wooden scroll rollers
            for cx_m, cy_m in ((44, 54), (pw + 76, 54), (44, ph + 86), (pw + 76, ph + 86)):
                bd.rectangle([cx_m - 12, cy_m - 12, cx_m + 12, cy_m + 12], fill=(176, 56, 48, 225))
            bd.rectangle([0, 0, pw + 120, 24], fill=rgba(wall_col, 252))
            bd.rectangle([0, ph + 116, pw + 120, ph + 140], fill=rgba(wall_col, 252))
            out = bg.convert("RGBA")
            out.alpha_composite(brocade, ((W - brocade.width) // 2, (H - brocade.height) // 2 - 15))
            return out.convert("RGB")
        if style == "scifi":
            out = bg.convert("RGBA")
            # Secondary rear holographic frame + primary crisp HUD frame
            for pw, ph, ox, oy, ang, al in ((720, 412, 1340, 320, 6.0, 175), (1120, 634, 890, 525, -2.2, 235)):
                panel = Image.new("RGBA", (pw + 44, ph + 44), (10, 18, 36, al))
                panel.paste(img.resize((pw, ph), Image.LANCZOS).convert("RGBA"), (22, 22))
                pd = ImageDraw.Draw(panel, "RGBA")
                pd.rectangle([10, 10, pw + 34, ph + 34], outline=rgba(glow_col, 225), width=3)
                pd.rectangle([18, 18, 64, 24], fill=rgba(border_col, 220))
                panel = panel.rotate(ang, resample=Image.BICUBIC, expand=True)
                out.alpha_composite(panel, (max(0, ox - panel.width // 2), max(0, oy - panel.height // 2)))
            return out.convert("RGB")
        # Two angled Polaroids with soft drop shadows & subtle tape strips
        out = bg.convert("RGBA")
        ang1 = -4.2 if seed % 2 == 0 else 4.2
        ang2 = 8.5 if seed % 2 == 0 else -8.5
        specs_p = [
            (660, 376, 1380 if seed % 2 == 0 else 540, 310, ang2, 0.88),
            (1040, 592, 860 if seed % 2 == 0 else 1060, 530, ang1, 1.0),
        ]
        for pw, ph, cx_p, cy_p, ang, bright in specs_p:
            card = Image.new("RGBA", (pw + 68, ph + 138), (250, 247, 240, 255))
            pic_p = ImageEnhance.Brightness(img.resize((pw, ph), Image.LANCZOS)).enhance(bright).convert("RGBA")
            card.paste(pic_p, (34, 34))
            cd = ImageDraw.Draw(card, "RGBA")
            cd.rectangle([34, 34, 34 + pw, 34 + ph], outline=(212, 206, 198, 220), width=2)
            # Subtle translucent masking-tape strip at top center
            cd.rectangle([pw // 2 - 48, 6, pw // 2 + 88, 30], fill=rgba(lerp_rgb(glow_col, (255, 248, 232), 0.55), 185))
            card = card.rotate(ang, resample=Image.BICUBIC, expand=True)
            sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
            sh.paste((14, 14, 24, 115), (0, 0), card.split()[3])
            sh = sh.filter(ImageFilter.GaussianBlur(12))
            px_i, py_i = cx_p - card.width // 2, cy_p - card.height // 2
            sh_x, sh_y = px_i + 14, py_i + 18
            if 0 <= sh_x < W and 0 <= sh_y < H:
                out.alpha_composite(sh.crop((0, 0, min(sh.width, W - sh_x), min(sh.height, H - sh_y))), (sh_x, sh_y))
            crop_x0 = max(0, -px_i)
            crop_y0 = max(0, -py_i)
            crop_x1 = min(card.width, W - px_i)
            crop_y1 = min(card.height, H - py_i)
            if crop_x1 > crop_x0 and crop_y1 > crop_y0:
                out.alpha_composite(card.crop((crop_x0, crop_y0, crop_x1, crop_y1)), (max(0, px_i), max(0, py_i)))
        return out.convert("RGB")
    if frame == "split":
        left_im = img.crop((420, 0, 1500, H))
        right_im = ImageEnhance.Color(img.crop((240, 90, 1320, H - 60)).resize((1080, H), Image.LANCZOS)).enhance(1.12)
        out = Image.new("RGB", (W, H))
        out.paste(right_im, (840, 0))
        mask = Image.new("L", (W, H), 0)
        x_top, x_bot = (1040, 860) if seed % 2 == 0 else (860, 1040)
        ImageDraw.Draw(mask).polygon([(0, 0), (x_top, 0), (x_bot, H), (0, H)], fill=255)
        shifted = Image.new("RGB", (W, H))
        shifted.paste(left_im, (0, 0))
        out.paste(shifted, (0, 0), mask)
        d_sp = ImageDraw.Draw(out, "RGBA")
        d_sp.line([(x_top, -10), (x_bot, H + 10)], fill=rgba(glow_col, 140), width=22)
        d_sp.line([(x_top, -10), (x_bot, H + 10)], fill=(255, 255, 255, 240), width=10)
        return out
    if frame == "globe":
        bg = ImageEnhance.Brightness(img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4.5)).resize((W, H), Image.BICUBIC)).enhance(0.50)
        rad, cx, cy = 350, W // 2, H // 2 - 60
        out = bg.convert("RGBA")
        d = ImageDraw.Draw(out, "RGBA")
        if style == "ancient":
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=255)
            sphere = Image.new("RGB", (W, H), wall_col)
            sphere.paste(img.crop((340, 0, 1580, H)).resize((rad * 2, rad * 2), Image.LANCZOS), (cx - rad, cy - rad))
            out = Image.composite(sphere, bg, mask).convert("RGBA")
            d = ImageDraw.Draw(out, "RGBA")
            d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=rgba(border_col, 230), width=12)
            d.ellipse([cx - rad + 12, cy - rad + 12, cx + rad - 12, cy + rad - 12], outline=rgba(glow_col, 180), width=3)
            d.rectangle([cx - 14, cy + rad - 4, cx + 14, cy + rad + 165], fill=rgba(wall_col, 248))
            d.ellipse([cx - 22, cy + rad + 148, cx + 22, cy + rad + 178], fill=rgba(border_col, 240))
            for dx_t in (-8, 0, 8):
                d.line([(cx + dx_t, cy + rad + 170), (cx + dx_t * 1.8, cy + rad + 235)], fill=rgba(border_col, 230), width=4)
            return out.convert("RGB")
        # Wooden tabletop + shadow + snow globe dome + sculpted base + brass plaque
        wood = (138, 102, 82) if style != "scifi" else (24, 34, 62)
        d.rectangle([0, 845, W, H], fill=wood + (245,))
        for gy in (885, 945, 1015):
            d.line([(0, gy), (W, gy)], fill=rgba(lerp_rgb(wood, (20, 16, 28), 0.35), 180), width=3)
        d.ellipse([cx - 340, 880, cx + 340, 980], fill=(16, 14, 24, 95))
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=255)
        sphere = Image.new("RGB", (W, H), wall_col)
        sphere.paste(img.crop((340, 0, 1580, H)).resize((rad * 2, rad * 2), Image.LANCZOS), (cx - rad, cy - rad))
        out = Image.composite(sphere, out.convert("RGB"), mask).convert("RGBA")
        d = ImageDraw.Draw(out, "RGBA")
        for _ in range(72):
            ang_s, dist_s = r.uniform(0, 6.283), rad * math.sqrt(r.random()) * 0.94
            sx, sy, sr = cx + math.cos(ang_s) * dist_s, cy + math.sin(ang_s) * dist_s, r.uniform(2.5, 6.5)
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, r.randint(150, 245)))
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(255, 255, 255, 230), width=8)
        d.arc([cx - rad + 28, cy - rad + 28, cx + rad - 28, cy + rad - 28], 202, 254, fill=(255, 255, 255, 185), width=12)
        d.arc([cx - rad + 52, cy - rad + 52, cx + rad - 52, cy + rad - 52], 22, 54, fill=(255, 255, 255, 115), width=7)
        base_c = lerp_rgb(border_col, (60, 44, 52), 0.35) if style != "scifi" else (36, 52, 92)
        d.polygon([(cx - 230, cy + rad - 28), (cx + 230, cy + rad - 28), (cx + 280, 920), (cx - 280, 920)], fill=rgba(base_c, 250))
        d.rectangle([cx - 290, 910, cx + 290, 938], fill=rgba(lerp_rgb(base_c, (20, 18, 28), 0.35), 252))
        d.rounded_rectangle([cx - 120, 822, cx + 120, 872], radius=8, fill=rgba(glow_col, 235), outline=rgba(border_col, 220), width=3)
        return out.convert("RGB")
    if frame == "memory":
        out = Image.blend(img, img.filter(ImageFilter.GaussianBlur(2.0)), 0.36)
        arr = np.asarray(out, dtype=np.float32)
        x = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
        y = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        leak = np.exp(-((x - (0.08 if seed % 2 == 0 else 0.92)) ** 2) / 0.045) * 0.24
        warm = np.array(glow_col, np.float32)[None, None, :]
        arr = arr + (warm - arr) * leak[:, :, None]
        # Subtle radial nostalgic fade at edges
        rad_m = np.clip(((x - 0.5) ** 2 * 1.4 + (y - 0.5) ** 2 * 1.4 - 0.18) * 0.42, 0.0, 0.36)
        paper = np.array((250, 242, 228), np.float32)[None, None, :]
        arr = arr * (1.0 - rad_m[:, :, None]) + paper * rad_m[:, :, None]
        out_im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        d_mem = ImageDraw.Draw(out_im, "RGBA")
        for _ in range(8):
            sx = r.uniform(110, W - 110)
            d_mem.line([(sx, r.uniform(0, 280)), (sx + r.uniform(-5, 5), r.uniform(620, H))], fill=(255, 252, 240, 56), width=2)
        return out_im
    if frame == "tilt":
        rot = img.rotate(4.5 if (seed % 2 == 0) else -4.5, resample=Image.BICUBIC, expand=False)
        mx, my = int(W * 0.07), int(H * 0.07)
        return rot.crop((mx, my, W - mx, H - my)).resize((W, H), Image.LANCZOS)
    return img


def finish_card(img: Image.Image, ground_col: Tuple[int, int, int], seed: int,
                grain_sigma: float = 2.6, bottom_veil: float = 0.26,
                border_col: Optional[Tuple[int, int, int]] = None) -> Image.Image:
    arr = np.asarray(img, dtype=np.float32)
    y = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    if bottom_veil > 0:
        bm = np.clip((y - 0.76) / 0.24, 0.0, 1.0) ** 1.6 * bottom_veil
        gc = np.array(ground_col, np.float32)[None, None, :]
        arr = arr * (1.0 - bm[:, :, None]) + gc * bm[:, :, None]
    if grain_sigma > 0:
        rng = np.random.default_rng(seed & 0xFFFFFFFF)
        gs = rng.normal(0.0, grain_sigma, (H // 2, W // 2, 1)).astype(np.float32)
        arr = np.clip(arr + np.repeat(np.repeat(gs, 2, axis=0), 2, axis=1), 0.0, 255.0)
    out = Image.fromarray(arr.astype(np.uint8), "RGB")
    if border_col is not None:
        ImageDraw.Draw(out, "RGBA").rectangle([26, 26, W - 26, H - 26], outline=rgba(border_col, 95), width=2)
    return out


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, variant: str = "modern",
         look: int = 0) -> Image.Image:
    v = VARIANT_ALIASES.get(variant, variant)
    if v in ("svg_modern", "svg_ancient", "svg_cute", "svg_scifi"):
        from . import card_gemini_svg
        return card_gemini_svg.draw(spec, world, seed, variant=v, look=look)
    if v not in VARIANTS:
        raise KeyError(variant)
    if v == "modern":
        from . import card_gemini_modern
        return card_gemini_modern.draw(spec, world, seed, look=look)
    if v == "ancient":
        from . import card_gemini_ancient
        return card_gemini_ancient.draw(spec, world, seed, look=look)
    if v == "cute":
        from . import card_gemini_cute
        return card_gemini_cute.draw(spec, world, seed, look=look)
    from . import card_gemini_scifi
    return card_gemini_scifi.draw(spec, world, seed, look=look)
