"""Gemini Style 3: Soft Kawaii Picture-Book Minimalist (極簡_gemini・可愛).

Original art direction (deliberately distinct from Claude's black-ink comic):
- Warm cocoa-brown soft edges (zero harsh black lines), creamy macaron pastel
  palettes, puffy marshmallow clouds, soft rolling hills, tiny pastel daisies,
  and cozy round storybook cottages.
- Squishy, huggable 1:2.4 picture-book character proportions with fluffy bangs,
  cute hairpins/beanies, cozy pastel sweaters, and oversized expressive heads.
- Super-readable 16-emotion kawaii facial renderer: big glossy cocoa eyes with
  double specular sparkles, squishy rosy cheeks, giant glassy tears, heart eyes,
  puffed angry cheeks, star-struck wow eyes, sleepy bubble, and cat-smile (:3).
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from . import card_gemini as G
from . import card_gemini_worlds as PW

W, H = G.W, G.H

CUTE_PAL: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "dawn": {
        "sky0": (252, 206, 212), "sky1": (255, 228, 216), "sky2": (255, 246, 232),
        "hill0": (198, 224, 198), "hill1": (162, 204, 172), "hill2": (128, 178, 148),
        "cocoa": (118, 86, 78), "accent": (248, 142, 158), "glow": (255, 244, 196),
    },
    "day": {
        "sky0": (144, 214, 248), "sky1": (196, 234, 252), "sky2": (242, 250, 255),
        "hill0": (182, 228, 176), "hill1": (146, 210, 152), "hill2": (114, 184, 128),
        "cocoa": (114, 84, 74), "accent": (252, 156, 136), "glow": (255, 244, 174),
    },
    "golden": {
        "sky0": (248, 188, 148), "sky1": (255, 218, 174), "sky2": (255, 242, 212),
        "hill0": (214, 206, 152), "hill1": (186, 182, 128), "hill2": (148, 146, 102),
        "cocoa": (118, 82, 70), "accent": (244, 134, 112), "glow": (255, 242, 178),
    },
    "sunset": {
        "sky0": (228, 146, 168), "sky1": (252, 186, 168), "sky2": (255, 226, 194),
        "hill0": (194, 154, 166), "hill1": (158, 122, 144), "hill2": (116, 88, 114),
        "cocoa": (108, 74, 82), "accent": (255, 166, 142), "glow": (255, 232, 180),
    },
    "dusk": {
        "sky0": (132, 126, 196), "sky1": (196, 164, 214), "sky2": (246, 206, 214),
        "hill0": (148, 144, 186), "hill1": (116, 112, 162), "hill2": (86, 82, 132),
        "cocoa": (92, 72, 102), "accent": (246, 166, 192), "glow": (255, 236, 198),
    },
    "night": {
        "sky0": (44, 54, 104), "sky1": (74, 86, 142), "sky2": (122, 130, 184),
        "hill0": (74, 86, 132), "hill1": (54, 66, 110), "hill2": (38, 48, 86),
        "cocoa": (68, 58, 88), "accent": (250, 198, 146), "glow": (255, 244, 196),
    },
    "overcast": {
        "sky0": (182, 196, 212), "sky1": (212, 222, 232), "sky2": (238, 242, 246),
        "hill0": (172, 194, 186), "hill1": (142, 170, 162), "hill2": (112, 142, 136),
        "cocoa": (106, 88, 84), "accent": (236, 152, 158), "glow": (248, 244, 232),
    },
}

SWEATER_BANK = [(252, 176, 186), (156, 212, 224), (252, 218, 148), (196, 178, 234), (168, 218, 178), (248, 190, 152)]
HAIR_CUTE = [(118, 84, 72), (84, 66, 76), (156, 112, 82), (102, 76, 86), (138, 92, 78)]


def _draw_cute_face(c: G.Canvas, cx: float, cy: float, r: float, face: str, cocoa: Tuple[int, int, int]) -> None:
    """Super-expressive big-eyed 16-emotion kawaii picture-book face."""
    ink = G.rgba(cocoa, 245)
    cheek = (255, 156, 166, 165 if face in ("shy", "love", "laugh", "angry") else 120)
    tear_c = (132, 208, 255, 238)
    lip = (242, 128, 138, 240)
    eye_y = cy + r * 0.06
    ex = r * 0.36
    ew = max(2.2, r * 0.072)

    # Big squishy rosy cheeks (signature kawaii charm)
    c.ell(cx - r * 0.52, cy + r * 0.25, r * 0.22, r * 0.13, fill=cheek)
    c.ell(cx + r * 0.52, cy + r * 0.25, r * 0.22, r * 0.13, fill=cheek)

    # Eyebrows
    by = eye_y - r * 0.31
    if face == "angry":
        c.line([(cx - ex - r * 0.16, by - r * 0.10), (cx - ex + r * 0.14, by + r * 0.10)], ink, ew * 1.15)
        c.line([(cx + ex - r * 0.14, by + r * 0.10), (cx + ex + r * 0.16, by - r * 0.10)], ink, ew * 1.15)
        # Cute little manga-free coral pop-mark on upper temple
        ax, ay = cx + r * 0.62, cy - r * 0.45
        c.line([(ax - 8, ay), (ax + 8, ay)], (246, 116, 122, 225), ew)
        c.line([(ax, ay - 8), (ax, ay + 8)], (246, 116, 122, 225), ew)
    elif face in ("sad", "tear", "cry", "worry", "lonely", "miss"):
        c.line([(cx - ex - r * 0.14, by + r * 0.10), (cx - ex + r * 0.12, by - r * 0.06)], ink, ew * 0.9)
        c.line([(cx + ex - r * 0.12, by - r * 0.06), (cx + ex + r * 0.14, by + r * 0.10)], ink, ew * 0.9)
    elif face == "firm":
        c.line([(cx - ex - r * 0.15, by - r * 0.05), (cx - ex + r * 0.13, by + r * 0.05)], ink, ew)
        c.line([(cx + ex - r * 0.13, by + r * 0.05), (cx + ex + r * 0.15, by - r * 0.05)], ink, ew)
    else:
        c.arc(cx - ex, by + r * 0.04, r * 0.14, r * 0.08, 200, 340, ink, ew * 0.85)
        c.arc(cx + ex, by + r * 0.04, r * 0.14, r * 0.08, 200, 340, ink, ew * 0.85)

    # Huge glossy kawaii eyes
    if face in ("laugh", "shy"):
        c.arc(cx - ex, eye_y + r * 0.05, r * 0.18, r * 0.16, 195, 345, ink, ew * 1.25)
        c.arc(cx + ex, eye_y + r * 0.05, r * 0.18, r * 0.16, 195, 345, ink, ew * 1.25)
    elif face in ("closed", "sleepy"):
        c.arc(cx - ex, eye_y, r * 0.17, r * 0.11, 15, 165, ink, ew * 1.1)
        c.arc(cx + ex, eye_y, r * 0.17, r * 0.11, 15, 165, ink, ew * 1.1)
        if face == "sleepy":
            # Translucent pastel sleep bubble!
            c.ell(cx + r * 0.42, cy + r * 0.36, r * 0.22, r * 0.22, fill=(214, 238, 255, 145), outline=(255, 255, 255, 220), w=ew * 0.6)
            c.ell(cx + r * 0.36, cy + r * 0.29, r * 0.06, r * 0.05, fill=(255, 255, 255, 235))
    elif face == "love":
        for sx in (-ex, ex):
            c.ell(cx + sx - r * 0.08, eye_y - r * 0.04, r * 0.11, r * 0.11, fill=(246, 102, 134, 245))
            c.ell(cx + sx + r * 0.08, eye_y - r * 0.04, r * 0.11, r * 0.11, fill=(246, 102, 134, 245))
            c.poly([(cx + sx - r * 0.19, eye_y), (cx + sx + r * 0.19, eye_y), (cx + sx, eye_y + r * 0.22)], fill=(246, 102, 134, 245))
            c.ell(cx + sx - r * 0.05, eye_y - r * 0.06, r * 0.04, r * 0.04, fill=(255, 255, 255, 240))
    else:
        er = r * (0.18 if face in ("wow", "cry", "tear") else 0.155)
        for sx in (-ex, ex):
            c.ell(cx + sx, eye_y, er, er * 1.10, fill=ink)
            # Double sparkling highlights (signature storybook kawaii eyes)
            c.ell(cx + sx - er * 0.30, eye_y - er * 0.32, er * 0.38, er * 0.38, fill=(255, 255, 255, 248))
            c.ell(cx + sx + er * 0.28, eye_y + er * 0.26, er * 0.18, er * 0.18, fill=(255, 255, 255, 225))
            if face == "wow":
                c.ell(cx + sx, eye_y, er * 0.22, er * 0.22, fill=(255, 244, 178, 220))

    # Big glassy teardrops for tear / cry
    if face in ("tear", "cry"):
        for sx in (-ex, ex):
            ty = eye_y + r * 0.18
            if face == "cry":
                c.rect(cx + sx - r * 0.08, ty, cx + sx + r * 0.08, ty + r * 0.44, fill=(146, 214, 255, 185), r=r * 0.06)
            c.ell(cx + sx, ty + r * (0.42 if face == "cry" else 0.14), r * 0.10, r * 0.13, fill=tear_c)
            c.ell(cx + sx - r * 0.03, ty + r * (0.38 if face == "cry" else 0.11), r * 0.035, r * 0.04, fill=(255, 255, 255, 245))

    # Adorable mouths
    my = cy + r * 0.38
    if face == "laugh":
        c.pieslice(cx, my - r * 0.06, r * 0.24, r * 0.22, 0, 180, fill=lip, outline=ink, w=ew * 0.75)
    elif face in ("smile", "love", "shy"):
        # Cute soft cat-smile 'w'
        c.arc(cx - r * 0.09, my - r * 0.05, r * 0.10, r * 0.10, 10, 170, ink, ew)
        c.arc(cx + r * 0.09, my - r * 0.05, r * 0.10, r * 0.10, 10, 170, ink, ew)
    elif face == "wow":
        c.ell(cx, my + r * 0.04, r * 0.12, r * 0.14, fill=lip, outline=ink, w=ew * 0.7)
    elif face == "cry":
        c.pieslice(cx, my + r * 0.16, r * 0.20, r * 0.16, 180, 360, fill=lip, outline=ink, w=ew * 0.7)
    elif face in ("sad", "tear", "worry", "lonely", "angry"):
        c.arc(cx, my + r * 0.14, r * 0.16, r * 0.13, 200, 340, ink, ew)
    elif face == "wry":
        c.line([(cx - r * 0.14, my + r * 0.04), (cx + r * 0.02, my + r * 0.05), (cx + r * 0.16, my - r * 0.06)], ink, ew)
    else:
        c.ell(cx, my + r * 0.03, r * 0.06, r * 0.06, fill=lip)


def _draw_cute_figure(c: G.Canvas, x: float, foot_y: float, h: float, role: str,
                      pose: str, face: str, back: bool, pal: Dict[str, Tuple[int, int, int]],
                      seed: int, lean_dir: int = 0) -> Dict[str, Any]:
    scale_role = {"child": 0.70, "father": 1.06, "mother": 0.98, "grandma": 0.92, "grandpa": 0.94}.get(role, 1.0)
    h *= scale_role
    s = h / 280.0
    female = role in ("girl", "mother", "grandma")
    elder = role in ("grandma", "grandpa")
    cocoa = pal["cocoa"]
    edge = G.rgba(cocoa, 190)

    head_r = 58.0 * s
    body_h = 112.0 * s
    sit = pose == "sit"
    jump_dy = 22 * s if pose == "jump" else 0.0
    foot_y -= jump_dy
    leg_h = (22.0 if sit else 52.0) * s
    hip_y = foot_y - leg_h
    sh_y = hip_y - body_h
    lean_x = lean_dir * (10.0 * s if pose == "hug" else 0.0)
    head_x = x + lean_x
    head_y = sh_y - head_r * 0.88

    hair_c = (212, 206, 214) if elder else HAIR_CUTE[seed % len(HAIR_CUTE)]
    sweater_c = SWEATER_BANK[(seed // 2 + (1 if female else 0)) % len(SWEATER_BANK)]
    pants_c = G.lerp_rgb(sweater_c, cocoa, 0.45)
    skin_c = (255, 236, 220)

    if female:
        c.ell(head_x, head_y + head_r * 0.35, head_r * 1.18, head_r * 0.92, fill=G.rgba(hair_c), outline=edge, w=2.4 * s)
        c.ell(head_x - head_r * 0.82, head_y - head_r * 0.72, head_r * 0.34, head_r * 0.34, fill=G.rgba(hair_c), outline=edge, w=2.2 * s)
        c.ell(head_x + head_r * 0.82, head_y - head_r * 0.72, head_r * 0.34, head_r * 0.34, fill=G.rgba(hair_c), outline=edge, w=2.2 * s)

    if not sit:
        step = 20 * s if pose in ("walk", "jump") else 14 * s
        c.rect(x - step - 10 * s, hip_y - 6 * s, x - step + 10 * s, foot_y - 10 * s, fill=G.rgba(pants_c), outline=edge, w=2.2 * s, r=8 * s)
        c.rect(x + step - 10 * s, hip_y - 6 * s, x + step + 10 * s, foot_y - 10 * s, fill=G.rgba(pants_c), outline=edge, w=2.2 * s, r=8 * s)
        c.ell(x - step, foot_y - 8 * s, 14 * s, 9 * s, fill=G.rgba(cocoa))
        c.ell(x + step, foot_y - 8 * s, 14 * s, 9 * s, fill=G.rgba(cocoa))
    else:
        c.ell(x - 24 * s, foot_y - 14 * s, 18 * s, 12 * s, fill=G.rgba(cocoa))
        c.ell(x + 24 * s, foot_y - 14 * s, 18 * s, 12 * s, fill=G.rgba(cocoa))

    c.poly([
        (head_x - 36 * s, sh_y + 10 * s), (head_x + 36 * s, sh_y + 10 * s),
        (x + (54 if female else 44) * s, hip_y + 6 * s), (x - (54 if female else 44) * s, hip_y + 6 * s),
    ], fill=G.rgba(sweater_c), outline=edge, w=2.6 * s)
    if not back:
        c.ell(head_x - 14 * s, sh_y + 14 * s, 16 * s, 9 * s, fill=(255, 252, 246, 250), outline=edge, w=1.8 * s)
        c.ell(head_x + 14 * s, sh_y + 14 * s, 16 * s, 9 * s, fill=(255, 252, 246, 250), outline=edge, w=1.8 * s)

    hand_l = (x - 54 * s, sh_y + 56 * s)
    hand_r = (x + 54 * s, sh_y + 56 * s)
    if pose in ("dance", "jump"):
        hand_l, hand_r = (x - 68 * s, sh_y - 14 * s), (x + 68 * s, sh_y - 14 * s)
    elif pose == "hug":
        d_s = 1 if lean_dir >= 0 else -1
        hand_l, hand_r = (x + 26 * s * d_s, sh_y + 42 * s), (x + 48 * s * d_s, sh_y + 34 * s)
    elif pose == "think":
        hand_r = (head_x + 24 * s, head_y + head_r * 0.56)
    elif pose == "give":
        hand_r = (x + 64 * s, sh_y + 34 * s)
    elif pose == "wave":
        hand_r = (x + 68 * s, sh_y - 18 * s)
    elif pose == "umbrella":
        hand_r = (x + 34 * s, sh_y + 24 * s)
        ux, uy = head_x + 8 * s, head_y - head_r * 1.48
        c.line([(hand_r[0], hand_r[1] + 6 * s), (ux, uy - 16 * s)], edge, 4.0 * s)
        c.pieslice(ux, uy + 24 * s, 108 * s, 54 * s, 180, 360, fill=G.rgba(pal["accent"], 235), outline=edge, w=2.4 * s)

    c.line([(head_x - 32 * s, sh_y + 24 * s), hand_l], G.rgba(sweater_c), 18 * s)
    c.line([(head_x + 32 * s, sh_y + 24 * s), hand_r], G.rgba(sweater_c), 18 * s)
    c.ell(hand_l[0], hand_l[1], 10 * s, 10 * s, fill=G.rgba(skin_c), outline=edge, w=2.0 * s)
    c.ell(hand_r[0], hand_r[1], 10 * s, 10 * s, fill=G.rgba(skin_c), outline=edge, w=2.0 * s)

    if back:
        c.ell(head_x, head_y, head_r * 1.04, head_r, fill=G.rgba(hair_c), outline=edge, w=2.6 * s)
    else:
        c.ell(head_x, head_y, head_r * 1.06, head_r, fill=G.rgba(skin_c), outline=edge, w=2.6 * s)
        c.pieslice(head_x, head_y - head_r * 0.04, head_r * 1.10, head_r * 1.06, 195, 345, fill=G.rgba(hair_c), outline=edge, w=2.4 * s)
        for bx in (-0.55, -0.18, 0.18, 0.55):
            c.ell(head_x + head_r * bx, head_y - head_r * 0.42, head_r * 0.28, head_r * 0.22, fill=G.rgba(hair_c))
        if female:
            c.ell(head_x + head_r * 0.54, head_y - head_r * 0.52, 9 * s, 9 * s, fill=G.rgba(pal["accent"]), outline=edge, w=1.6 * s)
        _draw_cute_face(c, head_x, head_y + head_r * 0.06, head_r, face, cocoa)

    return {"head": (head_x, head_y), "hand_l": hand_l, "hand_r": hand_r, "foot": (x, foot_y + jump_dy)}


def _draw_marshmallow_cloud(c: G.Canvas, cx: float, cy: float, s: float, col: Tuple[int, ...]) -> None:
    for dx, dy, rx, ry in ((-62, 10, 44, 34), (-16, -16, 56, 44), (36, -8, 48, 38), (74, 12, 36, 28), (10, 18, 66, 30)):
        c.ell(cx + dx * s, cy + dy * s, rx * s, ry * s, fill=col)


def _draw_storybook_cottage(c: G.Canvas, cx: float, base_y: float, s: float, pal: Dict[str, Tuple[int, int, int]]) -> None:
    edge = G.rgba(pal["cocoa"], 175)
    c.rect(cx - 72 * s, base_y - 98 * s, cx + 72 * s, base_y, fill=(255, 248, 236, 248), outline=edge, w=2.6 * s, r=14 * s)
    c.poly([(cx - 92 * s, base_y - 90 * s), (cx, base_y - 165 * s), (cx + 92 * s, base_y - 90 * s)], fill=G.rgba(pal["accent"], 242), outline=edge, w=2.6 * s)
    c.ell(cx, base_y - 54 * s, 20 * s, 20 * s, fill=G.rgba(pal["glow"], 245), outline=edge, w=2.0 * s)
    c.rect(cx - 18 * s, base_y - 36 * s, cx + 18 * s, base_y, fill=G.rgba(pal["cocoa"], 210), r=12 * s)


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("cute", spec, seed, info["n"] + int(look or 0) * 13)
    r = random.Random(h_seed)
    hue_deg, sat_mul = G.world_hue(world, h_seed)
    base_pal = CUTE_PAL.get(info["light"], CUTE_PAL["day"])
    pal = {k: G.shift_rgb(v, hue_deg * 0.5, sat_mul) for k, v in base_pal.items()}

    orb_xy = (960.0, 340.0) if info["frame"] == "moon" else (1460.0 if info["pos"] != "r" else 460.0, 260.0)
    orb_r = 148.0 if info["frame"] == "moon" else 84.0
    base = G.gradient_sky(pal["sky0"], pal["sky1"], pal["sky2"], orb_xy=orb_xy, orb_r=orb_r, glow_col=pal["glow"], glow_strength=0.30)

    family, sub = G.classify_scene(info, h_seed, look=look)
    v = G.cycle_variant("cute", spec, seed, info["n"], look, 3)
    sc = G.Canvas(h_seed ^ 0x11)
    edge = G.rgba(pal["cocoa"], 165)
    lm_x = 430.0 if orb_xy[0] > 960 else 1490.0
    show_ext_sky = (family != "indoor") and not (family == "world" and sub in PW.ENCLOSED_WORLDS)

    if info["light"] in ("night", "dusk") and show_ext_sky and family != "world":
        for _ in range(55):
            sc.glow_dot(r.uniform(40, W - 40), r.uniform(30, 480), r.uniform(2.5, 5.5), pal["glow"], 215)
    if info["weather"] != "rain" and show_ext_sky and family != "world":
        sc.ell(orb_xy[0], orb_xy[1], orb_r, orb_r, fill=G.rgba(pal["glow"], 242))
    ccol = (255, 252, 248, 220) if info["light"] != "night" else (164, 174, 214, 140)
    if show_ext_sky:
        for _ in range(5):
            _draw_marshmallow_cloud(sc, r.uniform(160, W - 160), r.uniform(110, 380), r.uniform(0.85, 1.45), ccol)

    ground = 910.0
    water_y: Optional[int] = None

    if family == "world":
        ground, water_y = PW.draw_world_pillow(sc, "cute", sub, info, pal, orb_xy, orb_r, v)
    elif family == "indoor":
        wall = G.lerp_rgb(pal["sky2"], (255, 244, 228), 0.55)
        if info["frame"] != "window":
            sc.rect(0, 0, 320, H, fill=G.rgba(wall, 248)); sc.rect(1600, 0, W, H, fill=G.rgba(wall, 248))
            sc.rect(320, 0, 1600, 125, fill=G.rgba(wall, 248)); sc.rect(320, 745, 1600, H, fill=G.rgba(pal["hill1"], 248))
            sc.rect(320, 125, 1600, 745, fill=None, outline=edge, w=8.0, r=24.0)
            sc.poly([(320, 125), (485, 125), (395, 520), (320, 745)], fill=G.rgba(pal["accent"], 190))
            sc.poly([(1600, 125), (1435, 125), (1525, 520), (1600, 745)], fill=G.rgba(pal["accent"], 190))
        else:
            sc.rect(0, 780, W, H, fill=G.rgba(pal["hill1"], 248))
            ground = 835.0
        sc.rect(1380, 695, 1520, 745, fill=(255, 248, 236, 245), outline=edge, w=2.2, r=10)
        sc.ell(1450, 665, 22, 26, fill=G.rgba(pal["accent"], 235), outline=edge, w=2.0)
    elif family == "snow":
        sc.ell(480, 920, 720, 310, fill=(238, 244, 254, 248)); sc.ell(1480, 940, 760, 340, fill=(238, 244, 254, 248))
        sc.ell(960, 1080, 1220, 340, fill=(248, 250, 255, 255))
        _draw_storybook_cottage(sc, lm_x, 795, 1.0, pal)
        # Cute scarfed snowman on opposite side
        sx = 1920.0 - lm_x
        sc.ell(sx, 775, 44, 38, fill=(255, 255, 255, 252), outline=edge, w=2.4)
        sc.ell(sx, 718, 30, 28, fill=(255, 255, 255, 252), outline=edge, w=2.4)
        sc.rect(sx - 24, 738, sx + 24, 750, fill=G.rgba(pal["accent"], 240), r=5)
        sc.ell(sx - 10, 714, 3.5, 3.5, fill=edge); sc.ell(sx + 10, 714, 3.5, 3.5, fill=edge)
    elif family == "water":
        water_y = 695
        sc.ell(480, 920, 720, 310, fill=G.rgba(pal["hill0"], 248)); sc.ell(1480, 940, 760, 340, fill=G.rgba(pal["hill0"], 248))
        G.draw_parts_landmark(sc, info["landmark"] or "lighthouse", lm_x, water_y + 10, 0.90,
                              {"M": pal["cocoa"], "W": (255, 248, 236), "R": pal["accent"], "G": pal["hill1"]},
                              pal["glow"], outline_col=G.rgba(pal["cocoa"], 150))
        G.draw_parts_landmark(sc, "sailboats", 1920.0 - lm_x, water_y - 2, 0.85,
                              {"M": pal["cocoa"], "W": (255, 248, 236), "R": pal["accent"]}, pal["glow"], outline_col=G.rgba(pal["cocoa"], 145))
    elif family == "urban":
        sc.ell(480, 920, 720, 310, fill=G.rgba(pal["hill0"], 248)); sc.ell(1480, 940, 760, 340, fill=G.rgba(pal["hill0"], 248))
        sc.ell(960, 1080, 1240, 340, fill=G.rgba(pal["hill1"], 255))
        # Colorful pastel European toy-town cottages
        for cx, cw, col in ((260, 1.0, pal["accent"]), (460, 0.85, (156, 212, 224)), (1440, 0.92, (252, 214, 146)), (1660, 1.05, (210, 186, 238))):
            c_pal = dict(pal, accent=col)
            _draw_storybook_cottage(sc, cx, 815, cw, c_pal)
        if info["landmark"] and info["landmark"] != "none":
            G.draw_parts_landmark(sc, info["landmark"], lm_x, 790, 0.90,
                                  {"M": pal["cocoa"], "W": (255, 248, 236), "R": pal["accent"]}, pal["glow"], outline_col=G.rgba(pal["cocoa"], 145))
    elif family == "mountain":
        if sub == "aurora":
            sc.line([(float(x), 240 + math.sin(x / 230.0) * 52.0) for x in range(0, W + 1, 120)], G.rgba(pal["glow"], 145), 24.0)
        elif sub == "desert":
            sc.ell(480, 920, 720, 310, fill=G.rgba(G.lerp_rgb(pal["glow"], pal["accent"], 0.25), 248))
            sc.ell(1480, 940, 760, 340, fill=G.rgba(pal["accent"], 220))
            sc.ell(960, 1100, 1260, 330, fill=G.rgba(pal["hill2"], 255))
        else:
            # Pastel rainbow over marshmallow cloudsea hills + hot-air balloon
            for k, col in enumerate(((252, 174, 184), (252, 218, 152), (176, 226, 184), (166, 214, 246))):
                sc.arc(960, 820, 760 - k * 24, 520 - k * 20, 195, 345, G.rgba(col, 145), 14.0)
            sc.ell(480, 920, 720, 310, fill=G.rgba(pal["hill0"], 248)); sc.ell(1480, 940, 760, 340, fill=G.rgba(pal["hill0"], 248))
            sc.ell(960, 1100, 1260, 330, fill=G.rgba(pal["hill2"], 255))
            G.draw_parts_landmark(sc, info["landmark"] or "hotair", lm_x, 770, 0.90,
                                  {"M": pal["cocoa"], "W": (255, 248, 236), "R": pal["accent"]}, pal["glow"], outline_col=G.rgba(pal["cocoa"], 150))
    else:
        # Blooming pastel meadow / lavender / bamboo / cottage + wildflowers
        sc.ell(480, 920, 720, 310, fill=G.rgba(pal["hill0"], 248)); sc.ell(1480, 940, 760, 340, fill=G.rgba(pal["hill0"], 248))
        sc.ell(960, 1020, 1120, 330, fill=G.rgba(pal["hill1"], 252))
        if sub == "lavender":
            for k in range(-4, 5):
                sc.line([(960 + k * 65, 765), (960 + k * 215, H)], (180, 142, 238, 175), 14.0)
        elif sub == "bamboo":
            for bx in (155, 235, 1685, 1765):
                sc.line([(bx, 860), (bx + r.uniform(-16, 16), 95)], G.rgba(pal["hill2"], 220), 14.0)
        if info["landmark"] and info["landmark"] != "none":
            G.draw_parts_landmark(sc, info["landmark"], lm_x, 770, 0.95,
                                  {"M": pal["cocoa"], "W": (255, 248, 236), "R": pal["accent"], "G": pal["hill1"]},
                                  pal["glow"], outline_col=G.rgba(pal["cocoa"], 140))
        else:
            _draw_storybook_cottage(sc, lm_x, 795, 1.05, pal)
        tree_col = (252, 188, 206) if sub == "blossom" else (pal["accent"] if sub == "autumn" else pal["hill2"])
        for tx, ty, ts in ((230, 825, 1.0), (1700, 835, 0.88)):
            sc.rect(tx - 12 * ts, ty - 95 * ts, tx + 12 * ts, ty + 20 * ts, fill=G.rgba(pal["cocoa"], 210), r=6 * ts)
            sc.ell(tx, ty - 135 * ts, 72 * ts, 64 * ts, fill=G.rgba(tree_col, 248), outline=edge, w=2.4 * ts)
        sc.ell(960, 1160, 1280, 325, fill=G.rgba(pal["hill2"], 255))
        for _ in range(28):
            fx, fy = r.uniform(60, W - 60), r.uniform(865, H - 40)
            fc = r.choice(((255, 250, 240), pal["accent"], pal["glow"], (210, 196, 252)))
            sc.ell(fx, fy, 8, 8, fill=G.rgba(fc, 230)); sc.ell(fx, fy, 3.2, 3.2, fill=G.rgba(pal["glow"], 245))

    base = sc.composite_onto(base)

    if water_y is not None:
        base = G.water_reflect(base, water_y, pal["sky0"], (255, 252, 248), orb_xy, h_seed, clarity=0.52)
        wfg = G.Canvas(h_seed ^ 0x22)
        wfg.ell(960, 1180, 1280, 330, fill=G.rgba(pal["hill2"], 255))
        base = wfg.composite_onto(base)

    # Foreground layer
    fg_c = G.Canvas(h_seed ^ 0x2F)
    G.draw_foreground(fg_c, info["front"], ground, pal["cocoa"], pal["accent"], pal["glow"], "cute", r)
    base = fg_c.composite_onto(base)

    cast_seed = G.song_cast_seed(world, seed)
    roles = G.resolve_cast_roles(info["subject"], info["frame"], info["who"], cast_seed)
    anchors: List[Dict[str, Any]] = []
    if info["frame"] == "hands":
        fc = G.Canvas(h_seed ^ 0x33)
        s0 = SWEATER_BANK[cast_seed % len(SWEATER_BANK)]
        s1 = SWEATER_BANK[(cast_seed + 1) % len(SWEATER_BANK)]
        G.draw_hands_closeup(fc, "cute", s0, s1, pal["accent"], pal["glow"], (255, 236, 220))
        base = fc.composite_onto(base)
    elif roles:
        fc = G.Canvas(h_seed ^ 0x33)
        back = G.is_back_view(info["subject"], info["frame"])
        cx = {"l": 620.0, "c": 960.0, "r": 1300.0}.get(info["pos"], 960.0)
        fig_h = 620.0 if info["frame"] == "close" else (245.0 if info["frame"] in ("wide", "far", "moon") else 355.0)
        fy = (H + 90.0) if info["frame"] == "close" else ground
        pose = G.resolve_pose(info["subject"], info["frame"], info["weather"])
        if len(roles) == 2:
            gap_mul = {"hug": 0.34, "apart": 0.95, "give": 0.58}.get(pose, 0.48)
            gap = fig_h * gap_mul
            anchors.append(_draw_cute_figure(fc, cx - gap * 0.5, fy, fig_h, roles[0], pose, info["face"], back, pal, cast_seed + 1, lean_dir=1))
            anchors.append(_draw_cute_figure(fc, cx + gap * 0.5, fy, fig_h * 0.96, roles[1], pose, info["face"], back, pal, cast_seed + 5, lean_dir=-1))
        else:
            anchors.append(_draw_cute_figure(fc, cx, fy, fig_h, roles[0], pose, info["face"], back, pal, cast_seed + 3))
        base = fc.composite_onto(base)

    pc = G.Canvas(h_seed ^ 0x44)
    if info["prop"] and info["prop"] != "none" and not (info["prop"] == "umbrella" and info["weather"] == "rain" and roles):
        spots = G.stage_prop_positions(info["frame"], anchors, ground, info["count"], info["n"], r, orb_xy=orb_xy, orb_r=orb_r)
        tint = lambda col: G.lerp_rgb((int(col[0]), int(col[1]), int(col[2])), (255, 248, 244), 0.22)
        for px, py, psz in spots:
            if not G.draw_icon_harmonised(pc, info["prop"], px, py, psz, tint, alpha=242,
                                          outline_col=G.rgba(pal["cocoa"], 155), glow_col=pal["glow"]):
                pc.glow_dot(px, py, psz * 0.24, pal["accent"], 215)
    if info["weather"] == "rain":
        for _ in range(125):
            rx, ry, L = r.uniform(-40, W + 40), r.uniform(-40, H), r.uniform(32, 68)
            pc.line([(rx, ry), (rx - L * 0.16, ry + L)], (188, 224, 255, 165), 3.0)
    elif info["weather"] == "snow":
        for _ in range(110):
            pc.ell(r.uniform(0, W), r.uniform(0, H), r.uniform(3, 8), r.uniform(3, 8), fill=(255, 255, 255, 215))
    base = pc.composite_onto(base)

    if info["frame"] in ("window", "photo", "split", "globe", "memory", "tilt"):
        base = G.apply_special_framing(base, info["frame"], pal["accent"], pal["cocoa"], pal["glow"], info["weather"], h_seed, style="cute")
    return G.finish_card(base, pal["cocoa"], h_seed, grain_sigma=2.4, bottom_veil=0.14, border_col=pal["cocoa"])
