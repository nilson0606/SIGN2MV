"""Gemini Style 4: Sci-Fi / Cosmic Cyber Minimalist (極簡_gemini・科幻).

Original art direction:
- Deep cosmic nebula skies, giant ringed gas planet & orbital moons, glowing
  neon perspective horizon grid, sleek futuristic holographic spire skyline,
  orbital sky-ring & streaking hyperloop light trails.
- Futuristic techwear characters (glowing-collar cyber jackets, luminous trim,
  glowing ear-comms / holographic visor accents) with crisp neon-lit 16-emotion
  facial features and luminous irises.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

from . import card_gemini as G
from . import card_gemini_worlds as PW

W, H = G.W, G.H

SCIFI_PAL: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "dawn": {
        "sky0": (14, 16, 46), "sky1": (48, 34, 94), "sky2": (122, 68, 128),
        "neon1": (96, 236, 255), "neon2": (255, 118, 186), "far": (42, 40, 84),
        "mid": (24, 28, 62), "near": (12, 16, 34), "planet": (242, 146, 178),
    },
    "day": {
        "sky0": (10, 32, 68), "sky1": (24, 78, 128), "sky2": (78, 162, 206),
        "neon1": (120, 248, 255), "neon2": (255, 198, 96), "far": (34, 78, 118),
        "mid": (20, 48, 82), "near": (10, 24, 44), "planet": (132, 212, 248),
    },
    "golden": {
        "sky0": (22, 18, 48), "sky1": (88, 44, 74), "sky2": (196, 112, 78),
        "neon1": (255, 204, 102), "neon2": (92, 232, 246), "far": (68, 42, 68),
        "mid": (38, 24, 46), "near": (18, 14, 28), "planet": (248, 168, 106),
    },
    "sunset": {
        "sky0": (18, 12, 44), "sky1": (96, 28, 86), "sky2": (218, 84, 114),
        "neon1": (255, 112, 172), "neon2": (86, 238, 255), "far": (64, 26, 68),
        "mid": (36, 18, 46), "near": (16, 10, 26), "planet": (252, 128, 146),
    },
    "dusk": {
        "sky0": (12, 12, 38), "sky1": (44, 26, 86), "sky2": (108, 52, 134),
        "neon1": (186, 128, 255), "neon2": (84, 242, 246), "far": (42, 30, 78),
        "mid": (24, 20, 54), "near": (12, 10, 30), "planet": (176, 134, 248),
    },
    "night": {
        "sky0": (6, 10, 26), "sky1": (12, 24, 58), "sky2": (28, 56, 102),
        "neon1": (72, 242, 255), "neon2": (246, 104, 212), "far": (22, 40, 76),
        "mid": (14, 24, 50), "near": (8, 14, 30), "planet": (104, 186, 246),
    },
    "overcast": {
        "sky0": (18, 28, 42), "sky1": (38, 56, 74), "sky2": (78, 104, 122),
        "neon1": (126, 236, 224), "neon2": (242, 148, 132), "far": (36, 52, 68),
        "mid": (22, 34, 48), "near": (12, 18, 28), "planet": (142, 186, 202),
    },
}

HAIR_SCIFI = [(28, 36, 58), (220, 234, 248), (64, 52, 98), (36, 58, 76), (186, 152, 232)]


def _draw_scifi_face(c: G.Canvas, cx: float, cy: float, r: float, face: str, pal: Dict[str, Tuple[int, int, int]]) -> None:
    """Crisp futuristic 16-emotion face with luminous cyber irises & subtle neon glints."""
    ink = (26, 32, 54, 245)
    iris = G.rgba(pal["neon1"], 240)
    lip = (224, 114, 156, 235)
    tear_c = G.rgba(pal["neon1"], 240)
    eye_y = cy + r * 0.04
    ex = r * 0.34
    ew = max(1.8, r * 0.062)

    if face in ("shy", "love", "laugh"):
        c.ell(cx - r * 0.44, cy + r * 0.24, r * 0.18, r * 0.10, fill=G.rgba(pal["neon2"], 105))
        c.ell(cx + r * 0.44, cy + r * 0.24, r * 0.18, r * 0.10, fill=G.rgba(pal["neon2"], 105))

    # Crisp futuristic brows
    by = eye_y - r * 0.26
    if face in ("angry", "firm"):
        sl = r * 0.12 if face == "angry" else r * 0.07
        c.line([(cx - ex - r * 0.16, by - sl), (cx - ex + r * 0.14, by + sl)], ink, ew * 1.15)
        c.line([(cx + ex - r * 0.14, by + sl), (cx + ex + r * 0.16, by - sl)], ink, ew * 1.15)
    elif face in ("sad", "tear", "cry", "worry", "lonely", "miss"):
        c.line([(cx - ex - r * 0.15, by + r * 0.09), (cx - ex + r * 0.13, by - r * 0.07)], ink, ew)
        c.line([(cx + ex - r * 0.13, by - r * 0.07), (cx + ex + r * 0.15, by + r * 0.09)], ink, ew)
    else:
        c.line([(cx - ex - r * 0.15, by), (cx - ex + r * 0.14, by - r * 0.02)], ink, ew * 0.9)
        c.line([(cx + ex - r * 0.14, by - r * 0.02), (cx + ex + r * 0.15, by)], ink, ew * 0.9)

    # Luminous futuristic eyes
    if face in ("laugh", "shy"):
        c.arc(cx - ex, eye_y + r * 0.04, r * 0.15, r * 0.12, 195, 345, ink, ew * 1.15)
        c.arc(cx + ex, eye_y + r * 0.04, r * 0.15, r * 0.12, 195, 345, ink, ew * 1.15)
    elif face in ("closed", "sleepy", "cry"):
        c.arc(cx - ex, eye_y - r * 0.02, r * 0.15, r * 0.10, 20, 160, ink, ew * 1.1)
        c.arc(cx + ex, eye_y - r * 0.02, r * 0.15, r * 0.10, 20, 160, ink, ew * 1.1)
    elif face == "love":
        for sx in (-ex, ex):
            c.ell(cx + sx, eye_y, r * 0.12, r * 0.12, fill=G.rgba(pal["neon2"], 240))
            c.ell(cx + sx - r * 0.04, eye_y - r * 0.04, r * 0.04, r * 0.04, fill=(255, 255, 255, 245))
    else:
        erx = r * (0.125 if face == "wow" else 0.11)
        ery = r * (0.145 if face == "wow" else 0.125)
        for sx in (-ex, ex):
            c.ell(cx + sx, eye_y, erx, ery, fill=ink)
            # Glowing neon iris ring inside pupil
            c.ell(cx + sx, eye_y + ery * 0.14, erx * 0.65, ery * 0.58, fill=iris)
            c.ell(cx + sx, eye_y, erx * 0.32, ery * 0.34, fill=ink)
            c.ell(cx + sx - erx * 0.30, eye_y - ery * 0.32, erx * 0.32, ery * 0.28, fill=(255, 255, 255, 245))

    if face in ("tear", "cry"):
        for sx in (-ex, ex):
            ty = eye_y + r * 0.14
            if face == "cry":
                c.line([(cx + sx, ty), (cx + sx, ty + r * 0.36)], tear_c, ew * 1.2)
            c.ell(cx + sx, ty + r * (0.36 if face == "cry" else 0.15), r * 0.07, r * 0.10, fill=tear_c)

    my = cy + r * 0.44
    if face == "laugh":
        c.pieslice(cx, my - r * 0.04, r * 0.21, r * 0.18, 0, 180, fill=lip, outline=ink, w=ew * 0.65)
    elif face in ("smile", "love", "shy"):
        c.arc(cx, my - r * 0.08, r * 0.18, r * 0.13, 15, 165, ink, ew)
    elif face == "wow":
        c.ell(cx, my + r * 0.03, r * 0.10, r * 0.12, fill=lip, outline=ink, w=ew * 0.7)
    elif face in ("sad", "tear", "cry", "worry", "lonely", "angry"):
        c.arc(cx, my + r * 0.12, r * 0.16, r * 0.11, 200, 340, ink, ew)
    elif face == "wry":
        c.line([(cx - r * 0.14, my + r * 0.03), (cx + r * 0.16, my - r * 0.05)], ink, ew)
    else:
        c.line([(cx - r * 0.12, my + r * 0.02), (cx + r * 0.12, my + r * 0.02)], ink, ew)


def _draw_scifi_figure(c: G.Canvas, x: float, foot_y: float, h: float, role: str,
                       pose: str, face: str, back: bool, pal: Dict[str, Tuple[int, int, int]],
                       seed: int, lean_dir: int = 0) -> Dict[str, Any]:
    scale_role = {"child": 0.65, "father": 1.06, "mother": 0.96, "grandma": 0.89, "grandpa": 0.92}.get(role, 1.0)
    h *= scale_role
    s = h / 320.0
    female = role in ("girl", "mother", "grandma")
    elder = role in ("grandma", "grandpa")
    head_r = (35.0 if role == "child" else 31.0) * s
    sit = pose == "sit"
    jump_dy = 26 * s if pose == "jump" else 0.0
    foot_y -= jump_dy
    hip_y = foot_y - (66 if sit else 132) * s
    sh_y = hip_y - 96 * s
    lean_x = lean_dir * (10.0 * s if pose == "hug" else 0.0)
    head_x = x + lean_x
    head_y = sh_y - head_r * 1.28

    hair_c = (218, 226, 240) if elder else HAIR_SCIFI[seed % len(HAIR_SCIFI)]
    suit_c = G.lerp_rgb(pal["near"], (226, 236, 248), 0.85 if (seed % 2 == 0 and female) else 0.16)
    trim_c = pal["neon1"] if (seed % 2 == 0) else pal["neon2"]
    skin_c = (242, 226, 224)

    if female and not elder:
        c.poly([
            (head_x - head_r * 1.10, head_y), (head_x + head_r * 1.10, head_y),
            (x + head_r * 1.24, sh_y + 74 * s), (x - head_r * 1.24, sh_y + 74 * s),
        ], fill=G.rgba(hair_c))

    step = 24 * s if pose in ("walk", "jump") else 14 * s
    leg_c = G.lerp_rgb(pal["near"], (38, 48, 72), 0.5)
    c.line([(x - 13 * s, hip_y), (x - step, foot_y - 8 * s)], G.rgba(leg_c), 15 * s)
    c.line([(x + 13 * s, hip_y), (x + step, foot_y - 8 * s)], G.rgba(leg_c), 15 * s)
    c.line([(x - step - 12 * s, foot_y - 2 * s), (x - step + 12 * s, foot_y - 2 * s)], G.rgba(trim_c, 235), 4.5 * s)
    c.line([(x + step - 12 * s, foot_y - 2 * s), (x + step + 12 * s, foot_y - 2 * s)], G.rgba(trim_c, 235), 4.5 * s)

    c.poly([
        (head_x - 36 * s, sh_y - 6 * s), (head_x + 36 * s, sh_y - 6 * s),
        (x + (44 if female else 36) * s, hip_y + (48 if female else 26) * s),
        (x - (44 if female else 36) * s, hip_y + (48 if female else 26) * s),
    ], fill=G.rgba(suit_c), outline=G.rgba(trim_c, 185), w=2.4 * s)
    c.poly([(head_x - 24 * s, sh_y - 14 * s), (head_x + 24 * s, sh_y - 14 * s), (head_x + 18 * s, sh_y + 12 * s), (head_x - 18 * s, sh_y + 12 * s)],
           fill=G.rgba(pal["near"]), outline=G.rgba(trim_c, 225), w=2.2 * s)
    c.line([(head_x, sh_y + 14 * s), (x, hip_y + 16 * s)], G.rgba(trim_c, 210), 3.0 * s)

    hand_l = (x - 44 * s, hip_y + 4 * s)
    hand_r = (x + 44 * s, hip_y + 4 * s)
    if pose in ("dance", "jump"):
        hand_l, hand_r = (x - 74 * s, sh_y - 26 * s), (x + 74 * s, sh_y - 26 * s)
    elif pose == "hug":
        d_s = 1 if lean_dir >= 0 else -1
        hand_l, hand_r = (x + 26 * s * d_s, sh_y + 32 * s), (x + 48 * s * d_s, sh_y + 22 * s)
    elif pose == "think":
        hand_r = (head_x + 18 * s, head_y + head_r * 0.65)
    elif pose == "give":
        hand_r = (x + 62 * s, sh_y + 24 * s)
    elif pose == "wave":
        hand_r = (x + 70 * s, sh_y - 34 * s)
    elif pose == "umbrella":
        hand_r = (x + 22 * s, sh_y + 18 * s)
        ux, uy = head_x + 8 * s, head_y - head_r * 2.15
        c.line([(hand_r[0], hand_r[1] + 6 * s), (ux, uy - 18 * s)], G.rgba(trim_c, 235), 3.6 * s)
        c.pieslice(ux, uy + 22 * s, 114 * s, 54 * s, 180, 360, fill=G.rgba(pal["neon1"], 120), outline=G.rgba(trim_c, 240), w=2.6 * s)

    c.line([(head_x - 30 * s, sh_y + 10 * s), hand_l], G.rgba(suit_c), 14 * s)
    c.line([(head_x + 30 * s, sh_y + 10 * s), hand_r], G.rgba(suit_c), 14 * s)
    c.ell(hand_l[0], hand_l[1], 7 * s, 7 * s, fill=G.rgba(skin_c))
    c.ell(hand_r[0], hand_r[1], 7 * s, 7 * s, fill=G.rgba(skin_c))

    c.rect(head_x - 8 * s, head_y + head_r * 0.72, head_x + 8 * s, sh_y + 6 * s, fill=G.rgba((216, 194, 198)), r=3 * s)
    if back:
        c.ell(head_x, head_y, head_r, head_r * 1.04, fill=G.rgba(hair_c), outline=G.rgba(trim_c, 175), w=2.2 * s)
    else:
        c.ell(head_x, head_y, head_r, head_r * 1.06, fill=G.rgba(skin_c))
        c.pieslice(head_x, head_y - head_r * 0.04, head_r * 1.06, head_r * 1.08, 192, 348, fill=G.rgba(hair_c))
        c.poly([
            (head_x - head_r * 0.96, head_y - head_r * 0.16), (head_x - head_r * 0.08, head_y - head_r * 0.58),
            (head_x + head_r * 0.96, head_y - head_r * 0.22), (head_x + head_r * 0.24, head_y - head_r * 0.24),
        ], fill=G.rgba(hair_c))
        c.ell(head_x - head_r * 1.04, head_y + head_r * 0.06, 6 * s, 11 * s, fill=G.rgba(trim_c, 235))
        c.ell(head_x + head_r * 1.04, head_y + head_r * 0.06, 6 * s, 11 * s, fill=G.rgba(trim_c, 235))
        _draw_scifi_face(c, head_x, head_y, head_r, face, pal)

    return {"head": (head_x, head_y), "hand_l": hand_l, "hand_r": hand_r, "foot": (x, foot_y + jump_dy)}


def _draw_neon_grid(c: G.Canvas, horizon_y: float, pal: Dict[str, Tuple[int, int, int]]) -> None:
    c.rect(0, horizon_y, W, H, fill=G.rgba(pal["near"], 250))
    grid_c = G.rgba(pal["neon1"], 125)
    grid_hi = G.rgba(pal["neon2"], 165)
    vp_x, vp_y = W * 0.5, horizon_y
    for k in range(-9, 10):
        c.line([(vp_x + k * 28.0, vp_y), (vp_x + k * 235.0, H + 10)], grid_c, 1.8)
    for k in range(1, 11):
        t = (k / 10.0) ** 1.85
        ly = horizon_y + (H - horizon_y) * t
        c.line([(0, ly), (W, ly)], grid_c, 1.5 + t * 1.4)
    c.line([(0, horizon_y), (W, horizon_y)], grid_hi, 3.6)


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("scifi", spec, seed, info["n"] + int(look or 0) * 13)
    r = random.Random(h_seed)
    hue_deg, sat_mul = G.world_hue(world, h_seed)
    base_pal = SCIFI_PAL.get(info["light"], SCIFI_PAL["night"])
    pal = {k: G.shift_rgb(v, hue_deg * 0.5, sat_mul) for k, v in base_pal.items()}

    pl_x = 960.0 if info["frame"] == "moon" else (1420.0 if info["pos"] != "r" else 500.0)
    pl_y, pl_r = 330.0, (178.0 if info["frame"] == "moon" else 138.0)
    base = G.gradient_sky(pal["sky0"], pal["sky1"], pal["sky2"], orb_xy=(pl_x, pl_y), orb_r=pl_r,
                          glow_col=pal["neon1"], glow_strength=0.32)

    family, sub = G.classify_scene(info, h_seed, look=look)
    v = G.cycle_variant("scifi", spec, seed, info["n"], look, 3)
    sc = G.Canvas(h_seed ^ 0x11)
    horizon_y = 700.0
    lm_x = 440.0 if pl_x > 960 else 1480.0

    if family != "world":
        # Deep starfield & ringed planet
        for _ in range(135):
            sx, sy, sr = r.uniform(20, W - 20), r.uniform(20, 620), r.choice((1.2, 1.8, 2.5, 3.4))
            sc.ell(sx, sy, sr, sr, fill=G.rgba(pal["neon1"] if r.random() < 0.35 else (240, 246, 255), r.randint(110, 240)))
        sc.ell(pl_x, pl_y, pl_r, pl_r, fill=G.rgba(pal["planet"], 220))
        sc.ell(pl_x + pl_r * 0.35, pl_y - pl_r * 0.14, pl_r * 0.92, pl_r * 0.92, fill=G.rgba(pal["sky0"], 155))
        sc.arc(pl_x, pl_y + 12, pl_r * 1.95, pl_r * 0.36, -18, 198, G.rgba(pal["neon1"], 210), 4.5)
        sc.arc(pl_x, pl_y + 12, pl_r * 1.72, pl_r * 0.28, -12, 192, G.rgba(pal["neon2"], 150), 2.5)
        sc.arc(W * 0.5, 860, 1080, 640, 200, 340, G.rgba(pal["neon1"], 85), 2.5)

    water_y: Optional[int] = None
    if family == "world":
        _, water_y = PW.draw_world_pillow(sc, "scifi", sub, info, pal, (pl_x, pl_y), pl_r, v)
    elif family == "indoor":
        # Starship deck / hyper-train / archive monoliths
        wall = G.rgba(pal["near"], 248)
        if sub == "train" and info["frame"] != "window":
            sc.rect(0, 0, W, 145, fill=wall); sc.rect(0, 560, W, H, fill=wall)
            for mx in (0, 620, 1240, 1860):
                sc.rect(mx, 145, mx + 60, 560, fill=wall)
            sc.line([(120, 260), (1800, 235)], G.rgba(pal["neon1"], 165), 3.0)
        elif info["frame"] != "window":
            sc.rect(0, 0, 220, H, fill=wall); sc.rect(1700, 0, W, H, fill=wall)
            sc.rect(220, 0, 1700, 95, fill=wall); sc.rect(220, 725, 1700, H, fill=wall)
            sc.rect(220, 95, 1700, 725, fill=None, outline=G.rgba(pal["neon1"], 210), w=5.0, r=26.0)
        else:
            sc.rect(0, 785, W, H, fill=wall)
        sc.rect(245, 748, 520, 815, fill=G.rgba(pal["mid"], 235), outline=G.rgba(pal["neon2"], 200), w=2.5, r=8)
        sc.glow_dot(380, 720, 36, pal["neon1"], 170)
    elif family == "snow":
        # Frozen cryo-crystal lunar outpost
        sc.poly([(-40, horizon_y), (460, horizon_y - 125), (960, horizon_y - 45), (1480, horizon_y - 140), (W + 40, horizon_y)], fill=G.rgba(pal["far"], 225))
        for cx, ch in ((220, 260), (360, 190), (1560, 220), (1700, 285)):
            sc.poly([(cx - 42, horizon_y), (cx, horizon_y - ch), (cx + 42, horizon_y)], fill=G.rgba(pal["neon1"], 85), outline=G.rgba(pal["neon1"], 220), w=2.5)
        sc.pieslice(lm_x, horizon_y + 10, 145, 115, 180, 360, fill=G.rgba(pal["neon1"], 45), outline=G.rgba(pal["neon1"], 210), w=3.0)
    elif family == "mountain":
        # Alien crystal canyon & sweeping neon aurora ribbons
        for ky, col in ((220, pal["neon1"]), (290, pal["neon2"])):
            pts = [(float(x), ky + math.sin(x / 240.0) * 58.0) for x in range(0, W + 1, 120)]
            sc.line(pts, G.rgba(col, 130), 26.0)
        sc.poly([(-40, horizon_y), (340, horizon_y - 245), (760, horizon_y - 110), (1280, horizon_y - 265), (W + 40, horizon_y - 95), (W + 40, horizon_y)],
                fill=G.rgba(pal["mid"], 235), outline=G.rgba(pal["neon2"], 135), w=2.4)
    elif family == "garden":
        # Bioluminescent exoplanet botanical dome & glowing luminous spores
        for rx in (420, 740, 1180, 1500):
            sc.arc(960, horizon_y + 60, rx, 560, 185, 355, G.rgba(pal["neon1"], 95), 2.5)
        for tx, th in ((210, 290), (380, 210), (1540, 220), (1710, 295)):
            sc.line([(tx, horizon_y), (tx, horizon_y - th * 0.6)], G.rgba(pal["neon1"], 180), 6.0)
            sc.glow_dot(tx, horizon_y - th * 0.72, th * 0.24, pal["neon2"], 135)
            sc.ell(tx, horizon_y - th * 0.72, th * 0.28, th * 0.16, fill=G.rgba(pal["neon1"], 115), outline=G.rgba(pal["neon1"], 220), w=2.0)
    elif family == "water":
        water_y = int(horizon_y)
        x = -10.0
        for _ in range(18):
            bw, bh = r.uniform(44, 96), r.uniform(80, 250)
            sc.poly([(x, horizon_y), (x + bw * 0.15, horizon_y - bh), (x + bw * 0.85, horizon_y - bh), (x + bw, horizon_y)],
                    fill=G.rgba(pal["mid"], 235), outline=G.rgba(pal["neon1"], 95), w=1.6)
            x += bw + r.uniform(8, 28)
    else:
        # Cyberpunk megacity spires + sky-bridge + billboards
        x = -10.0
        for _ in range(22):
            bw, bh = r.uniform(44, 102), r.uniform(95, 330)
            sc.poly([(x, horizon_y), (x + bw * 0.12, horizon_y - bh), (x + bw * 0.88, horizon_y - bh), (x + bw, horizon_y)],
                    fill=G.rgba(pal["mid"], 240), outline=G.rgba(pal["neon1"], 95), w=1.6)
            if r.random() < 0.45:
                sc.line([(x + bw * 0.5, horizon_y - bh), (x + bw * 0.5, horizon_y - bh - 68)], G.rgba(pal["neon1"], 180), 2.2)
                sc.glow_dot(x + bw * 0.5, horizon_y - bh - 68, 4.5, pal["neon2"], 220)
            sc.line([(x + bw * 0.5, horizon_y - bh + 22), (x + bw * 0.5, horizon_y - 16)], G.rgba(pal["neon1"] if r.random() < 0.6 else pal["neon2"], 135), 2.5)
            x += bw + r.uniform(4, 24)
            if x > W + 20:
                break
        # Holographic sky billboards flanking city
        sc.rect(240, 440, 385, 515, fill=G.rgba(pal["neon2"], 45), outline=G.rgba(pal["neon2"], 215), w=2.5, r=6)
        sc.rect(1535, 455, 1680, 530, fill=G.rgba(pal["neon1"], 45), outline=G.rgba(pal["neon1"], 215), w=2.5, r=6)

    if info["landmark"] and info["landmark"] != "none" and family not in ("indoor", "world"):
        G.draw_parts_landmark(sc, info["landmark"], lm_x, horizon_y, 1.0,
                              {"M": pal["mid"], "W": pal["neon1"], "R": pal["neon2"]},
                              pal["neon1"], outline_col=G.rgba(pal["neon1"], 200), wireframe=True)
    base = sc.composite_onto(base, bloom=0.34)

    if water_y is not None:
        base = G.water_reflect(base, water_y, pal["near"], pal["neon1"], (pl_x, pl_y), h_seed, clarity=0.68)
        fg_p = G.Canvas(h_seed ^ 0x22)
        fg_p.rect(0, 865, W, H, fill=G.rgba(pal["near"], 252))
        fg_p.line([(0, 865), (W, 865)], G.rgba(pal["neon1"], 215), 3.5)
        base = fg_p.composite_onto(base, bloom=0.30)
    elif family not in ("indoor", "world"):
        gr = G.Canvas(h_seed ^ 0x22)
        _draw_neon_grid(gr, horizon_y, pal)
        gr.line([(0, horizon_y - 22), (480, horizon_y - 22)], G.rgba(pal["neon2"], 135), 2.8)
        gr.line([(1440, horizon_y - 22), (W, horizon_y - 22)], G.rgba(pal["neon2"], 135), 2.8)
        base = gr.composite_onto(base, bloom=0.30)

    # Foreground layer
    ground = 835.0 if (family == "indoor" and info["frame"] == "window") else 905.0
    fg_c = G.Canvas(h_seed ^ 0x2F)
    G.draw_foreground(fg_c, info["front"], ground, pal["near"], pal["neon2"], pal["neon1"], "scifi", r)
    base = fg_c.composite_onto(base, bloom=0.22)

    cast_seed = G.song_cast_seed(world, seed)
    roles = G.resolve_cast_roles(info["subject"], info["frame"], info["who"], cast_seed)
    anchors: List[Dict[str, Any]] = []
    if info["frame"] == "hands":
        fc = G.Canvas(h_seed ^ 0x33)
        s0 = G.lerp_rgb(pal["near"], (226, 236, 248), 0.18)
        s1 = G.lerp_rgb(pal["near"], (226, 236, 248), 0.78)
        G.draw_hands_closeup(fc, "scifi", s0, s1, pal["neon2"], pal["neon1"], (242, 226, 224))
        base = fc.composite_onto(base, bloom=0.25)
    elif roles:
        fc = G.Canvas(h_seed ^ 0x33)
        back = G.is_back_view(info["subject"], info["frame"])
        cx = {"l": 620.0, "c": 960.0, "r": 1300.0}.get(info["pos"], 960.0)
        fig_h = 840.0 if info["frame"] == "close" else (245.0 if info["frame"] in ("wide", "far", "moon") else 375.0)
        fy = (H + 305.0) if info["frame"] == "close" else ground
        pose = G.resolve_pose(info["subject"], info["frame"], info["weather"])
        if len(roles) == 2:
            gap_mul = {"hug": 0.21, "apart": 0.90, "give": 0.45}.get(pose, 0.35)
            gap = fig_h * gap_mul
            anchors.append(_draw_scifi_figure(fc, cx - gap * 0.5, fy, fig_h, roles[0], pose, info["face"], back, pal, cast_seed + 1, lean_dir=1))
            anchors.append(_draw_scifi_figure(fc, cx + gap * 0.5, fy, fig_h * 0.94, roles[1], pose, info["face"], back, pal, cast_seed + 5, lean_dir=-1))
        else:
            anchors.append(_draw_scifi_figure(fc, cx, fy, fig_h, roles[0], pose, info["face"], back, pal, cast_seed + 3))
        base = fc.composite_onto(base, bloom=0.22)

    pc = G.Canvas(h_seed ^ 0x44)
    if info["prop"] and info["prop"] != "none" and not (info["prop"] == "umbrella" and info["weather"] == "rain" and roles):
        spots = G.stage_prop_positions(info["frame"], anchors, ground, info["count"], info["n"], r, orb_xy=(pl_x, pl_y), orb_r=pl_r)
        tint = lambda col: G.lerp_rgb((int(col[0]), int(col[1]), int(col[2])), pal["neon1"], 0.45)
        for px, py, psz in spots:
            pc.ell(px, py, psz * 0.62, psz * 0.62, fill=G.rgba(pal["neon1"], 24), outline=G.rgba(pal["neon1"], 155), w=2.0)
            if not G.draw_icon_harmonised(pc, info["prop"], px, py, psz * 0.85, tint, alpha=235,
                                          outline_col=G.rgba(pal["neon1"], 215), glow_col=pal["neon1"]):
                pc.glow_dot(px, py, psz * 0.22, pal["neon2"], 220)
    if info["weather"] == "rain":
        for _ in range(170):
            rx, ry, L = r.uniform(-60, W + 60), r.uniform(-40, H), r.uniform(45, 95)
            pc.line([(rx, ry), (rx - L * 0.20, ry + L)], G.rgba(pal["neon1"], r.randint(60, 155)), 2.0)
    elif info["weather"] == "snow":
        for _ in range(110):
            pc.glow_dot(r.uniform(0, W), r.uniform(0, H), r.uniform(2, 4.5), pal["neon1"], 175)
    base = pc.composite_onto(base, bloom=0.35)

    if info["frame"] in ("window", "photo", "split", "globe", "memory", "tilt"):
        base = G.apply_special_framing(base, info["frame"], pal["neon1"], pal["near"], pal["neon2"], info["weather"], h_seed, style="scifi")
    return G.finish_card(base, pal["near"], h_seed, grain_sigma=1.8, bottom_veil=0.22, border_col=pal["neon1"])
