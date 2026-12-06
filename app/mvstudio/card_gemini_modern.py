"""Gemini Style 1: Modern City-Pop / Editorial Illustration (極簡_gemini・現代).

Original art direction:
- Clean, vibrant City-Pop / editorial magazine illustration with sunlit highlights,
  crisp architectural geometry, and zero heavy black cartoon outlines.
- Stylish modern proportions (1:4.5 editorial portrait) with tailored contemporary
  wardrobe (trench coats, knit sweaters, pleated skirts, blazers, sneakers).
- Full 16-emotion modern facial-feature renderer (readable brows, eyes, blush,
  tears, and mouths) on front/mid/close shots, plus graceful back-views.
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

MODERN_PAL: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "dawn": {
        "sky0": (56, 86, 148), "sky1": (182, 148, 186), "sky2": (252, 214, 194),
        "glow": (255, 236, 210), "far": (140, 134, 174), "mid": (82, 92, 134),
        "near": (38, 46, 74), "accent": (244, 132, 118), "water": (84, 108, 152),
    },
    "day": {
        "sky0": (36, 138, 212), "sky1": (118, 198, 242), "sky2": (228, 246, 254),
        "glow": (255, 252, 236), "far": (126, 180, 214), "mid": (66, 122, 162),
        "near": (30, 58, 86), "accent": (246, 152, 86), "water": (52, 136, 194),
    },
    "golden": {
        "sky0": (58, 92, 154), "sky1": (232, 154, 110), "sky2": (255, 224, 158),
        "glow": (255, 244, 198), "far": (152, 114, 120), "mid": (88, 68, 84),
        "near": (40, 32, 48), "accent": (244, 118, 88), "water": (118, 92, 98),
    },
    "sunset": {
        "sky0": (48, 44, 108), "sky1": (218, 96, 116), "sky2": (255, 188, 130),
        "glow": (255, 224, 164), "far": (132, 72, 104), "mid": (74, 46, 78),
        "near": (32, 24, 48), "accent": (252, 132, 98), "water": (98, 56, 88),
    },
    "dusk": {
        "sky0": (28, 34, 88), "sky1": (112, 82, 156), "sky2": (238, 156, 168),
        "glow": (255, 198, 184), "far": (88, 72, 128), "mid": (50, 44, 88),
        "near": (24, 22, 50), "accent": (236, 122, 152), "water": (58, 52, 102),
    },
    "night": {
        "sky0": (12, 20, 52), "sky1": (28, 46, 98), "sky2": (68, 92, 148),
        "glow": (222, 238, 255), "far": (38, 58, 104), "mid": (22, 36, 70),
        "near": (12, 20, 42), "accent": (250, 204, 108), "water": (22, 38, 76),
    },
    "overcast": {
        "sky0": (94, 116, 138), "sky1": (152, 172, 190), "sky2": (212, 222, 230),
        "glow": (236, 242, 248), "far": (122, 142, 160), "mid": (74, 92, 112),
        "near": (38, 48, 64), "accent": (218, 128, 112), "water": (84, 106, 126),
    },
}

SKIN = (255, 226, 206)
SKIN_SHADE = (238, 194, 172)
HAIR_BANK = [(46, 42, 56), (78, 56, 52), (118, 82, 62), (34, 38, 54), (96, 62, 68)]
COAT_BANK = [(216, 178, 138), (62, 84, 124), (218, 106, 104), (92, 142, 134), (236, 232, 224), (126, 98, 146)]
TOP_BANK = [(250, 248, 244), (234, 242, 252), (252, 236, 232), (244, 238, 222)]


def _draw_modern_face(c: G.Canvas, cx: float, cy: float, r: float, face: str, light: str) -> None:
    """Crisp, expressive modern editorial 16-emotion facial features."""
    ink = (42, 38, 56, 245)
    soft_ink = (84, 72, 92, 215)
    blush = (246, 142, 146, 125)
    lip = (218, 112, 118, 235)
    tear_c = (138, 206, 252, 230)
    eye_y = cy + r * 0.04
    ex = r * 0.34
    ew = max(1.8, r * 0.065)

    # Subtle cheek blush for warm/emotional expressions
    if face in ("shy", "love", "laugh", "smile", "cry"):
        al = 155 if face in ("shy", "love") else 95
        c.ell(cx - r * 0.44, cy + r * 0.24, r * 0.19, r * 0.11, fill=(246, 138, 146, al))
        c.ell(cx + r * 0.44, cy + r * 0.24, r * 0.19, r * 0.11, fill=(246, 138, 146, al))

    # Eyebrows (angle conveys emotion immediately)
    by = eye_y - r * 0.27
    if face in ("angry", "firm"):
        slope = r * 0.12 if face == "angry" else r * 0.07
        c.line([(cx - ex - r * 0.16, by - slope), (cx - ex + r * 0.14, by + slope)], ink, ew * 1.15)
        c.line([(cx + ex - r * 0.14, by + slope), (cx + ex + r * 0.16, by - slope)], ink, ew * 1.15)
    elif face in ("sad", "tear", "cry", "worry", "lonely", "miss"):
        c.line([(cx - ex - r * 0.15, by + r * 0.09), (cx - ex + r * 0.13, by - r * 0.07)], soft_ink, ew)
        c.line([(cx + ex - r * 0.13, by - r * 0.07), (cx + ex + r * 0.15, by + r * 0.09)], soft_ink, ew)
    elif face == "wow":
        c.arc(cx - ex, by - r * 0.02, r * 0.15, r * 0.10, 200, 340, ink, ew)
        c.arc(cx + ex, by - r * 0.02, r * 0.15, r * 0.10, 200, 340, ink, ew)
    elif face == "wry":
        c.line([(cx - ex - r * 0.14, by + r * 0.05), (cx - ex + r * 0.14, by - r * 0.03)], soft_ink, ew)
        c.line([(cx + ex - r * 0.14, by - r * 0.06), (cx + ex + r * 0.14, by + r * 0.04)], soft_ink, ew)
    else:
        c.arc(cx - ex, by + r * 0.04, r * 0.15, r * 0.08, 205, 335, soft_ink, ew * 0.9)
        c.arc(cx + ex, by + r * 0.04, r * 0.15, r * 0.08, 205, 335, soft_ink, ew * 0.9)

    # Eyes
    if face in ("laugh", "shy"):
        c.arc(cx - ex, eye_y + r * 0.04, r * 0.15, r * 0.12, 195, 345, ink, ew * 1.15)
        c.arc(cx + ex, eye_y + r * 0.04, r * 0.15, r * 0.12, 195, 345, ink, ew * 1.15)
    elif face in ("closed", "sleepy", "cry"):
        c.arc(cx - ex, eye_y - r * 0.02, r * 0.15, r * 0.10, 20, 160, ink, ew * 1.1)
        c.arc(cx + ex, eye_y - r * 0.02, r * 0.15, r * 0.10, 20, 160, ink, ew * 1.1)
    elif face == "love":
        for sx in (-ex, ex):
            c.ell(cx + sx - r * 0.06, eye_y - r * 0.03, r * 0.08, r * 0.08, fill=(236, 92, 122, 240))
            c.ell(cx + sx + r * 0.06, eye_y - r * 0.03, r * 0.08, r * 0.08, fill=(236, 92, 122, 240))
            c.poly([(cx + sx - r * 0.14, eye_y), (cx + sx + r * 0.14, eye_y), (cx + sx, eye_y + r * 0.16)], fill=(236, 92, 122, 240))
    else:
        erx = r * (0.12 if face == "wow" else 0.105)
        ery = r * (0.145 if face == "wow" else (0.115 if face == "angry" else 0.125))
        for sx in (-ex, ex):
            c.ell(cx + sx, eye_y, erx, ery, fill=ink)
            # Crisp editorial specular glint in upper-left of pupil
            c.ell(cx + sx - erx * 0.30, eye_y - ery * 0.30, erx * 0.36, ery * 0.32, fill=(255, 255, 255, 240))

    # Tears for tear / cry
    if face in ("tear", "cry"):
        for sx in (-ex, ex):
            ty0 = eye_y + r * 0.12
            if face == "cry":
                c.line([(cx + sx, ty0), (cx + sx, ty0 + r * 0.36)], tear_c, ew * 1.25)
            c.ell(cx + sx, ty0 + r * (0.36 if face == "cry" else 0.16), r * 0.07, r * 0.10, fill=tear_c)
            c.ell(cx + sx - r * 0.02, ty0 + r * (0.33 if face == "cry" else 0.14), r * 0.025, r * 0.03, fill=(255, 255, 255, 230))

    # Minimalist nose highlight dot/tick
    c.line([(cx, cy + r * 0.16), (cx + r * 0.03, cy + r * 0.25)], (196, 152, 134, 165), max(1.4, ew * 0.65))

    # Mouth
    my = cy + r * 0.44
    if face == "laugh":
        c.pieslice(cx, my - r * 0.04, r * 0.22, r * 0.19, 0, 180, fill=lip, outline=ink, w=ew * 0.65)
    elif face in ("smile", "love", "shy"):
        c.arc(cx, my - r * 0.08, r * 0.19, r * 0.14, 15, 165, ink, ew * 1.05)
    elif face == "wow":
        c.ell(cx, my + r * 0.03, r * 0.11, r * 0.13, fill=lip, outline=ink, w=ew * 0.7)
    elif face == "wry":
        c.line([(cx - r * 0.15, my + r * 0.03), (cx + r * 0.02, my + r * 0.04), (cx + r * 0.17, my - r * 0.06)], ink, ew)
    elif face in ("sad", "tear", "cry", "worry", "lonely"):
        c.arc(cx, my + r * 0.13, r * 0.16, r * 0.12, 200, 340, ink, ew)
    elif face == "angry":
        c.arc(cx, my + r * 0.12, r * 0.18, r * 0.11, 205, 335, ink, ew * 1.1)
    elif face == "sleepy":
        c.ell(cx, my + r * 0.04, r * 0.075, r * 0.09, fill=lip)
    else:  # firm, miss, closed
        c.line([(cx - r * 0.13, my + r * 0.02), (cx + r * 0.13, my + r * 0.02)], ink, ew)


def _draw_modern_figure(c: G.Canvas, x: float, foot_y: float, h: float, role: str,
                        pose: str, face: str, back: bool, light: str, seed: int, lean_dir: int = 0) -> Dict[str, Any]:
    scale_role = {"child": 0.65, "father": 1.06, "mother": 0.96, "grandma": 0.89, "grandpa": 0.92}.get(role, 1.0)
    h *= scale_role
    s = h / 320.0
    female = role in ("girl", "mother", "grandma")
    elder = role in ("grandma", "grandpa")

    head_r = (36.0 if role == "child" else 31.0) * s
    sit = pose == "sit"
    jump_dy = 26 * s if pose == "jump" else 0.0
    foot_y -= jump_dy
    hip_y = foot_y - (68 if sit else 132) * s
    sh_y = hip_y - 96 * s
    lean_x = lean_dir * (10.0 * s if pose == "hug" else 0.0)
    head_x = x + lean_x
    head_y = sh_y - head_r * 1.28

    hair_c = (196, 198, 208) if elder else HAIR_BANK[seed % len(HAIR_BANK)]
    coat_c = COAT_BANK[(seed // 3 + (1 if female else 0)) % len(COAT_BANK)]
    top_c = TOP_BANK[(seed // 7) % len(TOP_BANK)]
    pants_c = G.lerp_rgb(coat_c, (34, 40, 56), 0.65)
    skin_c = G.lerp_rgb(SKIN, (140, 152, 184), 0.25 if light == "night" else 0.0)
    shade_c = G.lerp_rgb(SKIN_SHADE, (104, 114, 148), 0.28 if light == "night" else 0.0)

    if female and not elder:
        c.poly([
            (head_x - head_r * 1.12, head_y), (head_x + head_r * 1.12, head_y),
            (x + head_r * 1.25, sh_y + 72 * s), (x - head_r * 1.25, sh_y + 72 * s),
        ], fill=G.rgba(hair_c, 255))
    elif elder and female:
        c.ell(head_x, head_y - head_r * 0.92, head_r * 0.45, head_r * 0.38, fill=G.rgba(hair_c, 255))

    if sit:
        c.line([(x - 14 * s, hip_y), (x + 42 * s, hip_y + 12 * s), (x + 48 * s, foot_y - 8 * s)], G.rgba(pants_c), 16 * s)
        c.line([(x + 12 * s, hip_y + 4 * s), (x + 58 * s, hip_y + 18 * s), (x + 62 * s, foot_y - 8 * s)], G.rgba(pants_c), 16 * s)
    else:
        step = 26 * s if pose in ("walk", "jump") else 14 * s
        leg_col = skin_c if female else pants_c
        c.line([(x - 13 * s, hip_y), (x - step, foot_y - 10 * s)], G.rgba(leg_col), (13 if female else 17) * s)
        c.line([(x + 13 * s, hip_y), (x + step, foot_y - 10 * s)], G.rgba(leg_col), (13 if female else 17) * s)
        c.rect(x - step - 12 * s, foot_y - 16 * s, x - step + 14 * s, foot_y, fill=(244, 244, 242, 255), r=5 * s)
        c.rect(x + step - 12 * s, foot_y - 16 * s, x + step + 14 * s, foot_y, fill=(244, 244, 242, 255), r=5 * s)

    if female:
        c.poly([
            (x - 26 * s, hip_y - 16 * s), (x + 26 * s, hip_y - 16 * s),
            (x + 48 * s, foot_y - 46 * s), (x - 48 * s, foot_y - 46 * s),
        ], fill=G.rgba(coat_c))
        c.poly([(head_x - 28 * s, sh_y), (head_x + 28 * s, sh_y), (x + 24 * s, hip_y - 6 * s), (x - 24 * s, hip_y - 6 * s)], fill=G.rgba(top_c))
        c.poly([(head_x - 30 * s, sh_y), (head_x - 12 * s, sh_y), (x - 16 * s, hip_y + 12 * s), (x - 34 * s, hip_y + 12 * s)], fill=G.rgba(G.lerp_rgb(coat_c, (255, 255, 255), 0.14)))
        c.poly([(head_x + 12 * s, sh_y), (head_x + 30 * s, sh_y), (x + 34 * s, hip_y + 12 * s), (x + 16 * s, hip_y + 12 * s)], fill=G.rgba(G.lerp_rgb(coat_c, (255, 255, 255), 0.14)))
    else:
        c.poly([
            (head_x - 34 * s, sh_y), (head_x + 34 * s, sh_y),
            (x + 38 * s, hip_y + 32 * s), (x - 38 * s, hip_y + 32 * s),
        ], fill=G.rgba(coat_c))
        if not back:
            c.poly([(head_x - 14 * s, sh_y), (head_x + 14 * s, sh_y), (x + 11 * s, hip_y + 26 * s), (x - 11 * s, hip_y + 26 * s)], fill=G.rgba(top_c))

    hand_l = (x - 42 * s, hip_y + 4 * s)
    hand_r = (x + 42 * s, hip_y + 4 * s)
    if pose in ("dance", "jump"):
        hand_l, hand_r = (x - 74 * s, sh_y - 30 * s), (x + 74 * s, sh_y - 30 * s)
    elif pose == "hug":
        d_s = 1 if lean_dir >= 0 else -1
        hand_l, hand_r = (x + 24 * s * d_s, sh_y + 32 * s), (x + 48 * s * d_s, sh_y + 22 * s)
    elif pose == "think":
        hand_r = (head_x + 18 * s, head_y + head_r * 0.65)
    elif pose == "wave":
        hand_r = (x + 68 * s, sh_y - 38 * s)
    elif pose == "give":
        hand_r = (x + 62 * s, sh_y + 28 * s)
    elif pose == "sit":
        hand_l, hand_r = (x - 28 * s, hip_y + 14 * s), (x + 28 * s, hip_y + 14 * s)
    elif pose == "umbrella":
        hand_r = (x + 22 * s, sh_y + 18 * s)
        ux, uy = head_x + 8 * s, head_y - head_r * 2.15
        c.line([(hand_r[0], hand_r[1] + 6 * s), (ux, uy - 18 * s)], (44, 48, 66, 235), 4.0 * s)
        c.pieslice(ux, uy + 22 * s, 114 * s, 54 * s, 180, 360, fill=G.rgba(coat_c, 225), outline=(255, 250, 240, 200), w=2.2 * s)

    c.line([(head_x - 28 * s, sh_y + 10 * s), hand_l], G.rgba(coat_c), 14 * s)
    c.line([(head_x + 28 * s, sh_y + 10 * s), hand_r], G.rgba(coat_c), 14 * s)
    c.ell(hand_l[0], hand_l[1], 7 * s, 7 * s, fill=G.rgba(skin_c))
    c.ell(hand_r[0], hand_r[1], 7 * s, 7 * s, fill=G.rgba(skin_c))

    c.rect(head_x - 9 * s, head_y + head_r * 0.72, head_x + 9 * s, sh_y + 10 * s, fill=G.rgba(shade_c), r=4 * s)
    if back:
        c.ell(head_x, head_y, head_r, head_r * 1.04, fill=G.rgba(hair_c))
    else:
        c.ell(head_x - head_r * 0.96, head_y + head_r * 0.08, head_r * 0.18, head_r * 0.24, fill=G.rgba(shade_c))
        c.ell(head_x + head_r * 0.96, head_y + head_r * 0.08, head_r * 0.18, head_r * 0.24, fill=G.rgba(shade_c))
        c.ell(head_x, head_y, head_r, head_r * 1.06, fill=G.rgba(skin_c))
        c.pieslice(head_x, head_y - head_r * 0.04, head_r * 1.05, head_r * 1.08, 192, 348, fill=G.rgba(hair_c))
        c.poly([
            (head_x - head_r * 0.96, head_y - head_r * 0.15), (head_x - head_r * 0.12, head_y - head_r * 0.56),
            (head_x + head_r * 0.96, head_y - head_r * 0.22), (head_x + head_r * 0.28, head_y - head_r * 0.26),
        ], fill=G.rgba(hair_c))
        _draw_modern_face(c, head_x, head_y, head_r, face, light)

    return {"head": (head_x, head_y), "hand_l": hand_l, "hand_r": hand_r, "foot": (x, foot_y + jump_dy)}


def _draw_modern_scenery(c: G.Canvas, family: str, sub: str, info: Dict[str, Any],
                         pal: Dict[str, Tuple[int, int, int]],
                         orb_xy: Optional[Tuple[float, float]], orb_r: float, v: int = 0) -> Tuple[float, Optional[int]]:
    r = c.r
    landmark, light = info["landmark"], info["light"]
    far, mid, near, acc = G.rgba(pal["far"], 228), G.rgba(pal["mid"], 244), G.rgba(pal["near"], 255), G.rgba(pal["accent"], 235)
    win = G.rgba(pal["glow"], 225 if light in ("night", "dusk", "sunset") else 145)
    lm_x = 420.0 if (orb_xy and orb_xy[0] > 960) else 1500.0

    if light in ("night", "dusk") and family != "indoor":
        for _ in range(95 if light == "night" else 30):
            c.ell(r.uniform(20, W - 20), r.uniform(20, 520), r.uniform(1.3, 3.0), r.uniform(1.3, 3.0), fill=G.rgba(pal["glow"], r.randint(120, 235)))
    if orb_xy is not None and info["weather"] != "rain" and family != "indoor":
        c.ell(orb_xy[0], orb_xy[1], orb_r, orb_r, fill=G.rgba((255, 250, 238), 245))
    cloud_c = G.lerp_rgb(pal["sky2"], (255, 252, 248), 0.62 if light != "night" else 0.14)
    if family != "indoor":
        for _ in range(5 if info["weather"] == "cloudy" else 3):
            cx, cy = r.uniform(180, W - 180), r.uniform(110, 360)
            cw, ch = r.uniform(170, 340), r.uniform(24, 46)
            c.rect(cx - cw * 0.5, cy - ch * 0.3, cx + cw * 0.5, cy + ch * 0.35, fill=G.rgba(cloud_c, 165), r=ch * 0.32)
            c.rect(cx - cw * 0.25, cy - ch * 0.8, cx + cw * 0.28, cy + ch * 0.1, fill=G.rgba(cloud_c, 190), r=ch * 0.42)

    if family == "indoor":
        wall = G.lerp_rgb(pal["near"], pal["mid"], 0.42)
        floor = G.lerp_rgb(pal["near"], (24, 26, 36), 0.30)
        if sub == "train" and info["frame"] != "window":
            c.rect(0, 0, W, 145, fill=G.rgba(wall, 248)); c.rect(0, 560, W, H, fill=G.rgba(floor, 252))
            for mx in (0, 620, 1240, 1860):
                c.rect(mx, 145, mx + 60, 560, fill=G.rgba(wall, 248))
            c.line([(100, 95), (1820, 95)], near, 8.0)
            for sx in range(260, 1700, 240):
                c.line([(sx, 95), (sx, 165)], near, 3.0); c.ell(sx, 178, 14, 14, fill=None, outline=G.rgba(pal["glow"], 200), w=3.0)
            return 845.0, None
        if sub == "library" and info["frame"] != "window":
            c.rect(0, 0, 540, H, fill=G.rgba(wall, 248)); c.rect(1380, 0, W, H, fill=G.rgba(wall, 248))
            c.rect(540, 0, 1380, 110, fill=G.rgba(wall, 248)); c.rect(540, 725, 1380, H, fill=G.rgba(floor, 252))
            for bx0 in (70, 1430):
                for sy in range(210, 700, 115):
                    c.line([(bx0, sy), (bx0 + 420, sy)], near, 6.0)
                    for kx in range(bx0 + 18, bx0 + 390, 28):
                        c.rect(kx, sy - r.randint(48, 86), kx + 20, sy - 2, fill=acc if r.random() < 0.4 else mid, r=2)
        elif info["frame"] != "window":
            if v == 2:
                # Twin arched veranda windows + center pillar + warm floor rug
                c.rect(0, 0, 260, H, fill=G.rgba(wall, 248)); c.rect(1660, 0, W, H, fill=G.rgba(wall, 248))
                c.rect(840, 0, 1080, 725, fill=G.rgba(wall, 248))
                c.rect(260, 0, 1660, 125, fill=G.rgba(wall, 248)); c.rect(260, 725, 1660, H, fill=G.rgba(floor, 252))
                c.ell(960, 390, 68, 92, fill=acc, outline=near, w=4.0)
            else:
                c.rect(0, 0, 300 if v != 1 else 620, H, fill=G.rgba(wall, 248)); c.rect(1620, 0, W, H, fill=G.rgba(wall, 248))
                c.rect(300, 0, 1620, 110, fill=G.rgba(wall, 248)); c.rect(300, 725, 1620, H, fill=G.rgba(floor, 252))
                c.rect(300 if v != 1 else 620, 110, 1620, 124, fill=near); c.rect(300 if v != 1 else 620, 718, 1620, 732, fill=near)
                if v == 0:
                    for mx in (740, 1180):
                        c.rect(mx - 5, 110, mx + 5, 725, fill=near)
            c.rect(345, 740, 420, 825, fill=acc, r=8); c.ell(382, 690, 56, 48, fill=mid)
        else:
            c.rect(0, 795, W, H, fill=G.rgba(floor, 252))
        c.poly([(360, 725), (1560, 725), (1720, H), (200, H)], fill=G.rgba(pal["glow"], 38))
        for lx in (560, 960, 1360):
            c.line([(lx, 0), (lx, 185)], near, 3); c.ell(lx, 198, 28, 12, fill=acc); c.glow_dot(lx, 212, 18, pal["glow"], 165)
        c.rect(1440, 765, 1590, 785, fill=near, r=4); c.line([(1515, 785), (1515, 860)], near, 8)
        c.rect(1485, 738, 1515, 765, fill=(255, 248, 236, 235), r=4)
        return (840.0 if info["frame"] == "window" else 920.0), None

    if family == "snow":
        c.poly([(-40, H), (-40, 690), (480, 610), (1020, 670), (1540, 595), (W + 40, 670), (W + 40, H)], fill=far)
        # Warm glowing cabin/town cottages + frosted evergreens
        for tx in (190, 310, 1610, 1730):
            c.poly([(tx, 495), (tx - 68, 765), (tx + 68, 765)], fill=mid)
            c.poly([(tx, 495), (tx - 44, 625), (tx + 44, 625)], fill=(246, 250, 255, 225))
        if landmark:
            G.draw_parts_landmark(c, landmark, lm_x, 795, 0.95, {"M": pal["mid"], "W": pal["sky2"], "R": pal["accent"]}, pal["glow"])
        else:
            c.rect(lm_x - 105, 650, lm_x + 105, 800, fill=mid); c.poly([(lm_x - 125, 650), (lm_x, 565), (lm_x + 125, 650)], fill=(246, 250, 255, 235))
            c.rect(lm_x - 32, 695, lm_x + 32, 745, fill=win, r=4)
        c.rect(0, 835, W, H, fill=G.rgba(G.lerp_rgb(pal["sky2"], (236, 242, 250), 0.72), 245))
        return 905.0, None

    if family == "water":
        hy = 655
        c.poly([(-20, hy), (360, hy - 86), (740, hy - 34), (1180, hy - 72), (W + 20, hy)], fill=far)
        x = 60.0
        for _ in range(14):
            bw, bh = r.uniform(50, 95), r.uniform(45, 145)
            c.rect(x, hy - bh, x + bw, hy, fill=G.rgba(pal["far"], 215)); x += bw + r.uniform(6, 24)
        if landmark:
            G.draw_parts_landmark(c, landmark, lm_x, hy, 1.0, {"M": pal["mid"], "W": pal["sky2"], "R": pal["accent"]}, pal["glow"])
        elif sub == "bridge":
            G.draw_parts_landmark(c, "farbridge", 960, hy + 8, 1.0, {"M": pal["mid"], "W": pal["sky2"], "R": pal["accent"]}, pal["glow"])
        else:
            G.draw_parts_landmark(c, "lighthouse", lm_x, hy + 6, 0.92, {"M": pal["mid"], "W": (248, 246, 242), "R": pal["accent"]}, pal["glow"])
        return 915.0, hy

    if family == "urban":
        if sub == "rooftop":
            x = -10.0
            for _ in range(22):
                bw, bh = r.uniform(62, 124), r.uniform(140, 340)
                c.rect(x, 825 - bh, x + bw, 835, fill=far if r.random() < 0.5 else mid)
                for wy in range(int(825 - bh + 22), 795, 24):
                    for wx in range(int(x + 12), int(x + bw - 16), 20):
                        if r.random() < (0.58 if light in ("night", "dusk") else 0.25):
                            c.rect(wx, wy, wx + 10, wy + 7, fill=win)
                x += bw - r.uniform(2, 12)
            # Rooftop wire railing & rooftop water tank silhouette
            c.rect(lm_x - 52, 650, lm_x + 52, 745, fill=mid, r=8); c.line([(lm_x - 36, 745), (lm_x - 42, 835)], near, 7); c.line([(lm_x + 36, 745), (lm_x + 42, 835)], near, 7)
            c.line([(0, 770), (W, 770)], G.rgba(pal["glow"], 150), 3.0); c.line([(0, 800), (W, 800)], near, 3.0)
            for rx in range(80, W, 180):
                c.line([(rx, 765), (rx, 845)], near, 5.0)
            c.rect(0, 835, W, H, fill=near)
            return 905.0, None
        if sub == "station":
            # City-Pop train station canopy, overhead wires, glowing departure board
            c.poly([(-20, 790), (440, 645), (860, 745), (1440, 635), (W + 20, 760), (W + 20, 820), (-20, 820)], fill=far)
            c.line([(0, 290), (W, 255)], G.rgba(pal["near"], 175), 3.0); c.line([(0, 325), (W, 295)], G.rgba(pal["near"], 145), 2.0)
            c.poly([(140, 360), (760, 410), (760, 442), (140, 415)], fill=near)
            c.line([(340, 415), (340, 835)], near, 12.0); c.line([(620, 430), (620, 835)], near, 12.0)
            c.rect(1340, 560, 1580, 635, fill=near, outline=G.rgba(pal["glow"], 200), w=3.0, r=8)
            c.glow_dot(1460, 598, 26, pal["accent"], 170)
            c.rect(0, 825, W, H, fill=near); c.line([(0, 836), (W, 836)], G.rgba(pal["accent"], 210), 6.0)
            return 905.0, None
        # Street / neon editorial signs / crosswalk
        x = -10.0
        for _ in range(20):
            bw, bh = r.uniform(68, 132), r.uniform(110, 310)
            c.rect(x, 795 - bh, x + bw, 810, fill=far if r.random() < 0.45 else mid)
            for wy in range(int(795 - bh + 22), 770, 26):
                for wx in range(int(x + 14), int(x + bw - 18), 22):
                    if r.random() < (0.55 if light in ("night", "dusk") else 0.22):
                        c.rect(wx, wy, wx + 12, wy + 8, fill=win)
            x += bw - r.uniform(2, 14)
        # Vertical City-Pop glowing shop signboards on sides
        for sx, sy in ((220, 440), (1660, 470)):
            c.rect(sx - 24, sy, sx + 24, sy + 145, fill=acc, outline=G.rgba(pal["glow"], 210), w=2.5, r=6)
            c.glow_dot(sx, sy + 72, 34, pal["glow"], 120)
        if landmark:
            G.draw_parts_landmark(c, landmark, lm_x, 805, 1.0, {"M": pal["mid"], "W": pal["sky2"], "R": pal["accent"]}, pal["glow"])
        c.rect(0, 815, W, H, fill=near)
        c.poly([(720, 815), (1200, 815), (1560, H), (360, H)], fill=G.rgba(G.lerp_rgb(pal["near"], pal["mid"], 0.28), 220))
        return 900.0, None

    if family == "mountain":
        if sub == "aurora":
            for ky, col in ((210, pal["glow"]), (280, pal["accent"])):
                c.line([(float(x), ky + math.sin(x / 250.0) * 52.0) for x in range(0, W + 1, 120)], G.rgba(col, 130), 28.0)
        elif sub == "desert":
            c.poly([(-40, H), (-40, 715), (460, 540), (960, 650), (1480, 520), (W + 40, 680), (W + 40, H)], fill=far)
            c.poly([(-40, H), (-40, 790), (560, 680), (1180, 765), (1740, 675), (W + 40, 750), (W + 40, H)], fill=mid)
            c.rect(0, 845, W, H, fill=near)
            return 905.0, None
        # High cloudsea ridge & lookout pines
        c.poly([(-40, H), (-40, 620), (380, 455), (840, 610), (1380, 430), (W + 40, 600), (W + 40, H)], fill=far)
        for _ in range(4):
            cx, cy = r.uniform(260, W - 260), r.uniform(590, 680)
            c.rect(cx - 240, cy - 22, cx + 240, cy + 22, fill=G.rgba(pal["sky2"], 165), r=20)
        c.poly([(-40, H), (-40, 745), (520, 680), (1120, 755), (1680, 675), (W + 40, 745), (W + 40, H)], fill=mid)
        if landmark:
            G.draw_parts_landmark(c, landmark, lm_x, 760, 0.96, {"M": pal["mid"], "W": pal["sky2"], "R": pal["accent"]}, pal["glow"])
        c.rect(0, 845, W, H, fill=near)
        return 905.0, None

    # family == "garden": sakura / lavender / autumn / lush sunlit park
    c.poly([(-40, H), (-40, 690), (420, 600), (960, 665), (1480, 585), (W + 40, 670), (W + 40, H)], fill=far)
    c.poly([(-40, H), (-40, 770), (540, 715), (1120, 765), (1680, 705), (W + 40, 760), (W + 40, H)], fill=mid)
    if sub == "lavender":
        for k in range(-5, 6):
            c.line([(960 + k * 65, 760), (960 + k * 230, H)], (146, 102, 206, 175), 10.0)
    else:
        canopy_c = (246, 174, 194, 232) if sub == "blossom" else (G.rgba(pal["accent"], 225) if sub == "autumn" else mid)
        for tx, th in ((210, 310), (420, 230), (1520, 240), (1710, 290)):
            c.line([(tx, 875), (tx, 875 - th * 0.6)], near, 10)
            c.ell(tx, 875 - th * 0.72, th * 0.34, th * 0.26, fill=canopy_c)
        if sub in ("blossom", "autumn"):
            for _ in range(28):
                c.ell(r.uniform(80, W - 80), r.uniform(220, 830), 6, 4, fill=canopy_c)
    if landmark:
        G.draw_parts_landmark(c, landmark, lm_x, 765, 1.0, {"M": pal["mid"], "W": pal["sky2"], "R": pal["accent"]}, pal["glow"])
    c.rect(0, 855, W, H, fill=near)
    return 910.0, None


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("modern", spec, seed, info["n"] + int(look or 0) * 13)
    r = random.Random(h_seed)
    hue_deg, sat_mul = G.world_hue(world, h_seed)
    base_pal = MODERN_PAL.get(info["light"], MODERN_PAL["golden"])
    pal = {k: G.shift_rgb(v, hue_deg, sat_mul) for k, v in base_pal.items()}

    is_moon = info["frame"] == "moon" or info["prop"] == "bigmoon"
    orb_xy = (960.0, 390.0) if is_moon else (440.0 if info["pos"] == "r" else 1480.0, 360.0 if info["light"] in ("day", "night") else 500.0)
    orb_r = 168.0 if is_moon else 82.0

    base = G.gradient_sky(pal["sky0"], pal["sky1"], pal["sky2"], orb_xy=orb_xy, orb_r=orb_r, glow_col=pal["glow"], glow_strength=0.40)

    family, sub = G.classify_scene(info, h_seed, look=look)
    v = G.cycle_variant("modern", spec, seed, info["n"], look, 3)
    sc = G.Canvas(h_seed ^ 0x11)
    if family == "world":
        ground, water_y = PW.draw_world_pillow(sc, "modern", sub, info, pal, orb_xy, orb_r, v)
    else:
        ground, water_y = _draw_modern_scenery(sc, family, sub, info, pal, orb_xy, orb_r, v)
    base = sc.composite_onto(base)

    if info["frame"] == "mirror" and info["base"] not in G.INDOOR_PLACES:
        water_y = 665
    if water_y is not None:
        base = G.water_reflect(base, water_y, pal["water"], pal["glow"], orb_xy, h_seed, clarity=0.72 if info["frame"] == "mirror" else 0.54)
        wfg = G.Canvas(h_seed ^ 0x22)
        wfg.rect(0, 865, W, H, fill=G.rgba(pal["near"], 255))
        wfg.line([(0, 800), (W, 800)], G.rgba(pal["glow"], 140), 4)
        for px in range(120, W, 240):
            wfg.line([(px, 800), (px, 870)], G.rgba(pal["near"], 255), 6)
        base = wfg.composite_onto(base)

    # Foreground layer
    fg_c = G.Canvas(h_seed ^ 0x2F)
    G.draw_foreground(fg_c, info["front"], ground, pal["near"], pal["accent"], pal["glow"], "modern", r)
    base = fg_c.composite_onto(base)

    # Modern characters + poses + hands close-up
    cast_seed = G.song_cast_seed(world, seed)
    roles = G.resolve_cast_roles(info["subject"], info["frame"], info["who"], cast_seed)
    anchors: List[Dict[str, Any]] = []
    if info["frame"] == "hands":
        fc = G.Canvas(h_seed ^ 0x33)
        c0 = COAT_BANK[cast_seed % len(COAT_BANK)]
        c1 = COAT_BANK[(cast_seed + 1) % len(COAT_BANK)]
        G.draw_hands_closeup(fc, "modern", c0, c1, pal["accent"], pal["glow"], SKIN)
        base = fc.composite_onto(base)
    elif roles:
        fc = G.Canvas(h_seed ^ 0x33)
        back = G.is_back_view(info["subject"], info["frame"])
        cx = {"l": 620.0, "c": 960.0, "r": 1300.0}.get(info["pos"], 960.0)
        fig_h = 840.0 if info["frame"] == "close" else (240.0 if info["frame"] in ("wide", "far", "moon") else 375.0)
        fy = (H + 305.0) if info["frame"] == "close" else ground
        pose = G.resolve_pose(info["subject"], info["frame"], info["weather"])
        if len(roles) == 2:
            gap_mul = {"hug": 0.21, "apart": 0.90, "give": 0.45}.get(pose, 0.34)
            gap = fig_h * gap_mul
            anchors.append(_draw_modern_figure(fc, cx - gap * 0.5, fy, fig_h, roles[0], pose, info["face"], back, info["light"], cast_seed + 1, lean_dir=1))
            anchors.append(_draw_modern_figure(fc, cx + gap * 0.5, fy, fig_h * 0.94, roles[1], pose, info["face"], back, info["light"], cast_seed + 7, lean_dir=-1))
        else:
            anchors.append(_draw_modern_figure(fc, cx, fy, fig_h, roles[0], pose, info["face"], back, info["light"], cast_seed + 3))
        base = fc.composite_onto(base)

    pc = G.Canvas(h_seed ^ 0x44)
    if info["prop"] and info["prop"] != "none" and not (info["prop"] == "umbrella" and info["weather"] == "rain" and roles):
        spots = G.stage_prop_positions(info["frame"], anchors, ground, info["count"], info["n"], r, orb_xy=orb_xy, orb_r=orb_r)
        tint = lambda col: G.lerp_rgb((int(col[0]), int(col[1]), int(col[2])), pal["accent"], 0.20)
        for px, py, psz in spots:
            if not G.draw_icon_harmonised(pc, info["prop"], px, py, psz, tint, alpha=238, glow_col=pal["glow"]):
                pc.glow_dot(px, py, psz * 0.24, pal["glow"], 210)
    if info["weather"] == "rain":
        for _ in range(160):
            rx, ry, L = r.uniform(-60, W + 60), r.uniform(-40, H), r.uniform(45, 95)
            pc.line([(rx, ry), (rx - L * 0.22, ry + L)], G.rgba(pal["glow"], r.randint(60, 140)), 2.0)
    elif info["weather"] == "snow":
        for _ in range(120):
            pc.ell(r.uniform(0, W), r.uniform(0, H), r.uniform(2, 6), r.uniform(2, 6), fill=(255, 255, 255, 195))
    base = pc.composite_onto(base)

    if info["frame"] in ("window", "photo", "split", "globe", "memory", "tilt"):
        base = G.apply_special_framing(base, info["frame"], pal["accent"], pal["near"], pal["glow"], info["weather"], h_seed, style="modern")
    return G.finish_card(base, pal["near"], h_seed, grain_sigma=2.2, bottom_veil=0.22, border_col=pal["glow"])
