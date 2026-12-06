"""Gemini Style 2: Classical Chinese Ink-Wash & Mineral-Pigment (極簡_gemini・古風).

Original art direction:
- Warm Xuan rice-paper texture, Song-dynasty layered ink-wash & mineral teal-green
  (青綠山水) distant mountains, mist bands, upturned-eaves classical pavilion,
  arched stone bridge, ink bamboo, crimson plum branch, sampan boat, and a
  traditional cinnabar-red seal stamp (朱砂印).
- Graceful Hanfu characters (cross-collar wide-sleeve robes 交領廣袖, flowing
  silk ribbons 披帛, hairpins 髮簪 / haircrown 束冠).
- Classical 16-emotion facial renderer: delicate willow-leaf brows (柳葉眉),
  slender phoenix eyes (丹鳳眼), cinnabar lip dot (點絳唇), glistening tears.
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

ANCIENT_PAL: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "dawn": {
        "paper0": (232, 212, 198), "paper1": (246, 234, 218), "paper2": (248, 224, 200),
        "ink_far": (118, 146, 148), "ink_mid": (58, 96, 102), "ink_near": (28, 38, 48),
        "mineral": (68, 138, 128), "vermilion": (198, 58, 48), "gold": (226, 178, 98),
    },
    "day": {
        "paper0": (214, 228, 224), "paper1": (242, 238, 224), "paper2": (246, 240, 226),
        "ink_far": (106, 148, 144), "ink_mid": (46, 102, 98), "ink_near": (24, 42, 46),
        "mineral": (54, 136, 122), "vermilion": (202, 58, 48), "gold": (220, 174, 92),
    },
    "golden": {
        "paper0": (224, 192, 154), "paper1": (244, 218, 182), "paper2": (250, 232, 202),
        "ink_far": (136, 118, 102), "ink_mid": (74, 68, 58), "ink_near": (34, 30, 28),
        "mineral": (104, 134, 102), "vermilion": (204, 58, 44), "gold": (232, 170, 78),
    },
    "sunset": {
        "paper0": (198, 136, 124), "paper1": (234, 184, 158), "paper2": (248, 214, 184),
        "ink_far": (118, 86, 94), "ink_mid": (68, 48, 62), "ink_near": (32, 24, 36),
        "mineral": (118, 102, 104), "vermilion": (212, 56, 46), "gold": (238, 166, 86),
    },
    "dusk": {
        "paper0": (96, 102, 136), "paper1": (166, 154, 172), "paper2": (224, 198, 194),
        "ink_far": (86, 94, 124), "ink_mid": (46, 54, 82), "ink_near": (22, 26, 44),
        "mineral": (68, 104, 122), "vermilion": (204, 64, 58), "gold": (232, 184, 116),
    },
    "night": {
        "paper0": (18, 28, 48), "paper1": (34, 48, 74), "paper2": (64, 84, 108),
        "ink_far": (48, 68, 94), "ink_mid": (26, 42, 64), "ink_near": (12, 18, 32),
        "mineral": (48, 106, 112), "vermilion": (208, 68, 58), "gold": (242, 210, 138),
    },
    "overcast": {
        "paper0": (192, 200, 204), "paper1": (222, 224, 222), "paper2": (236, 234, 230),
        "ink_far": (116, 128, 136), "ink_mid": (64, 78, 88), "ink_near": (30, 38, 46),
        "mineral": (84, 122, 120), "vermilion": (194, 62, 54), "gold": (204, 178, 128),
    },
}

ROBE_BANK = [(242, 238, 228), (112, 158, 152), (186, 86, 82), (82, 108, 134), (218, 198, 162), (156, 134, 164)]


def _draw_classical_face(c: G.Canvas, cx: float, cy: float, r: float, face: str) -> None:
    """Classical Chinese gongbi-minimalist 16-emotion face (willow brows, phoenix eyes, cinnabar lip)."""
    ink = (36, 32, 38, 245)
    brow_c = (56, 48, 54, 220)
    lip = (204, 72, 68, 240)
    blush = (232, 134, 132, 115)
    tear_c = (144, 204, 236, 235)
    eye_y = cy + r * 0.04
    ex = r * 0.34
    ew = max(1.6, r * 0.056)

    # Delicate classical peach rouge
    if face in ("shy", "love", "smile", "laugh"):
        c.ell(cx - r * 0.44, cy + r * 0.22, r * 0.17, r * 0.10, fill=blush)
        c.ell(cx + r * 0.44, cy + r * 0.22, r * 0.17, r * 0.10, fill=blush)

    # Willow-leaf eyebrows (柳葉眉)
    by = eye_y - r * 0.25
    if face in ("angry", "firm"):
        sl = r * 0.11 if face == "angry" else r * 0.06
        c.line([(cx - ex - r * 0.16, by - sl), (cx - ex + r * 0.14, by + sl)], ink, ew * 1.1)
        c.line([(cx + ex - r * 0.14, by + sl), (cx + ex + r * 0.16, by - sl)], ink, ew * 1.1)
    elif face in ("sad", "tear", "cry", "worry", "lonely", "miss"):
        c.line([(cx - ex - r * 0.16, by + r * 0.09), (cx - ex + r * 0.14, by - r * 0.07)], brow_c, ew)
        c.line([(cx + ex - r * 0.14, by - r * 0.07), (cx + ex + r * 0.16, by + r * 0.09)], brow_c, ew)
    else:
        c.arc(cx - ex, by + r * 0.05, r * 0.18, r * 0.09, 200, 340, brow_c, ew)
        c.arc(cx + ex, by + r * 0.05, r * 0.18, r * 0.09, 200, 340, brow_c, ew)

    # Slender phoenix eyes (丹鳳眼)
    if face in ("laugh", "shy"):
        c.arc(cx - ex, eye_y + r * 0.04, r * 0.16, r * 0.10, 195, 345, ink, ew * 1.1)
        c.arc(cx + ex, eye_y + r * 0.04, r * 0.16, r * 0.10, 195, 345, ink, ew * 1.1)
    elif face in ("closed", "sleepy", "cry"):
        c.arc(cx - ex, eye_y - r * 0.02, r * 0.16, r * 0.08, 15, 165, ink, ew)
        c.arc(cx + ex, eye_y - r * 0.02, r * 0.16, r * 0.08, 15, 165, ink, ew)
    elif face == "love":
        for sx in (-ex, ex):
            c.ell(cx + sx, eye_y, r * 0.11, r * 0.09, fill=(198, 66, 64, 235))
            c.ell(cx + sx - r * 0.03, eye_y - r * 0.03, r * 0.035, r * 0.035, fill=(255, 250, 242, 240))
    else:
        # Elegant tapered almond eye with subtle upturned outer wing
        for side, sx in ((-1, -ex), (1, ex)):
            c.ell(cx + sx, eye_y, r * 0.10, r * (0.12 if face == "wow" else 0.085), fill=ink)
            c.line([(cx + sx - side * r * 0.12, eye_y + r * 0.02), (cx + sx + side * r * 0.16, eye_y - r * 0.05)], ink, ew * 1.05)
            c.ell(cx + sx - r * 0.025, eye_y - r * 0.025, r * 0.032, r * 0.028, fill=(255, 255, 255, 235))

    if face in ("tear", "cry"):
        for sx in (-ex, ex):
            ty0 = eye_y + r * 0.10
            if face == "cry":
                c.line([(cx + sx, ty0), (cx + sx, ty0 + r * 0.36)], tear_c, ew * 1.15)
            c.ell(cx + sx, ty0 + r * (0.36 if face == "cry" else 0.16), r * 0.065, r * 0.095, fill=tear_c)

    # Cinnabar classical lip (點絳唇)
    my = cy + r * 0.44
    if face == "laugh":
        c.pieslice(cx, my - r * 0.03, r * 0.17, r * 0.14, 0, 180, fill=lip, outline=ink, w=ew * 0.6)
    elif face in ("smile", "love", "shy"):
        c.ell(cx, my + r * 0.02, r * 0.09, r * 0.055, fill=lip)
        c.arc(cx, my - r * 0.06, r * 0.16, r * 0.10, 20, 160, ink, ew * 0.9)
    elif face == "wow":
        c.ell(cx, my + r * 0.03, r * 0.085, r * 0.10, fill=lip)
    elif face in ("sad", "tear", "cry", "worry", "lonely", "angry"):
        c.arc(cx, my + r * 0.12, r * 0.14, r * 0.09, 205, 335, ink, ew)
    elif face == "wry":
        c.line([(cx - r * 0.12, my + r * 0.03), (cx + r * 0.14, my - r * 0.04)], ink, ew)
    else:
        c.ell(cx, my + r * 0.02, r * 0.08, r * 0.045, fill=lip)


def _draw_hanfu_figure(c: G.Canvas, x: float, foot_y: float, h: float, role: str,
                       pose: str, face: str, back: bool, pal: Dict[str, Tuple[int, int, int]],
                       seed: int, lean_dir: int = 0) -> Dict[str, Any]:
    scale_role = {"child": 0.64, "father": 1.06, "mother": 0.96, "grandma": 0.89, "grandpa": 0.92}.get(role, 1.0)
    h *= scale_role
    s = h / 330.0
    female = role in ("girl", "mother", "grandma")
    elder = role in ("grandma", "grandpa")
    head_r = (35.0 if role == "child" else 30.0) * s
    sit = pose == "sit"
    jump_dy = 26 * s if pose == "jump" else 0.0
    foot_y -= jump_dy
    hip_y = foot_y - (64 if sit else 135) * s
    sh_y = hip_y - 98 * s
    lean_x = lean_dir * (10.0 * s if pose == "hug" else (6.0 * s if pose == "walk" else 0.0))
    head_x = x + lean_x
    head_y = sh_y - head_r * 1.28

    hair_c = (198, 200, 208) if elder else (32, 30, 38)
    robe_c = ROBE_BANK[(seed + (1 if female else 0)) % len(ROBE_BANK)]
    inner_c = (248, 244, 234)
    sash_c = pal["vermilion"] if (seed % 2 == 0) else pal["mineral"]
    skin_c = (254, 232, 216)

    # Flowing silk ribbon (披帛) curving gracefully behind shoulders & arms
    if female:
        arc_lift = 14 * s if pose in ("dance", "jump") else 0.0
        c.arc(head_x, sh_y + 18 * s - arc_lift, 72 * s, 34 * s, 195, 345, G.rgba(sash_c, 165), 8.5 * s)
        drift = -34 * s if pose == "walk" else 0.0
        c.line([(head_x - 64 * s, sh_y + 10 * s), (x - 86 * s + drift, hip_y + 16 * s), (x - 80 * s + drift, foot_y - 32 * s)], G.rgba(sash_c, 145), 7.5 * s)
        c.line([(head_x + 64 * s, sh_y + 10 * s), (x + 86 * s + drift, hip_y + 16 * s), (x + 80 * s + drift, foot_y - 32 * s)], G.rgba(sash_c, 145), 7.5 * s)

    # Classical long black hair + hairpin (髮簪) or topknot haircrown (束冠)
    if female:
        c.poly([
            (head_x - head_r * 1.05, head_y), (head_x + head_r * 1.05, head_y),
            (x + head_r * 1.32, sh_y + 96 * s), (x - head_r * 1.32, sh_y + 96 * s),
        ], fill=G.rgba(hair_c))
        c.ell(head_x, head_y - head_r * 1.05, head_r * 0.44, head_r * 0.36, fill=G.rgba(hair_c))
        c.line([(head_x - head_r * 0.95, head_y - head_r * 1.08), (head_x + head_r * 0.95, head_y - head_r * 1.02)], G.rgba(pal["gold"]), 4.0 * s)
        c.ell(head_x + head_r * 0.95, head_y - head_r * 1.02, 5.5 * s, 5.5 * s, fill=G.rgba(pal["vermilion"]))
    else:
        c.ell(head_x, head_y - head_r * 1.04, head_r * 0.34, head_r * 0.32, fill=G.rgba(hair_c))
        c.rect(head_x - head_r * 0.24, head_y - head_r * 1.24, head_x + head_r * 0.24, head_y - head_r * 0.96, fill=G.rgba(pal["gold"]), r=3 * s)

    # Wide-sleeve flowing Hanfu robe (交領廣袖) — wider flowing skirt when sitting or walking
    hem_w = ((82 if sit else (74 if pose == "walk" else 66)) if female else (66 if sit else 54)) * s
    trail = -24 * s if pose == "walk" else 0.0
    c.poly([
        (head_x - 32 * s, sh_y), (head_x + 32 * s, sh_y),
        (x + hem_w + trail, foot_y - 4 * s), (x - hem_w + trail, foot_y - 4 * s),
    ], fill=G.rgba(robe_c), outline=G.rgba(pal["ink_mid"], 115), w=2.2 * s)
    if not back:
        c.poly([(head_x - 22 * s, sh_y), (head_x + 22 * s, sh_y), (head_x, sh_y + 42 * s)], fill=G.rgba(inner_c))
        c.line([(head_x - 20 * s, sh_y + 2 * s), (head_x + 12 * s, sh_y + 48 * s)], G.rgba(sash_c), 5.0 * s)
        c.line([(head_x + 20 * s, sh_y + 2 * s), (head_x - 4 * s, sh_y + 34 * s)], G.rgba(sash_c), 4.2 * s)
    c.rect(head_x - 34 * s, hip_y - 26 * s, head_x + 34 * s, hip_y - 12 * s, fill=G.rgba(sash_c), r=3 * s)
    c.line([(head_x - 10 * s, hip_y - 14 * s), (x - 18 * s + trail * 0.5, foot_y - 44 * s)], G.rgba(sash_c), 6.5 * s)
    c.line([(head_x + 6 * s, hip_y - 14 * s), (x + 12 * s + trail * 0.5, foot_y - 58 * s)], G.rgba(sash_c), 5.0 * s)

    # Expressive Hanfu sleeves per pose
    hand_l = (x - 56 * s, hip_y - 6 * s)
    hand_r = (x + 56 * s, hip_y - 6 * s)
    if pose in ("dance", "jump"):
        hand_l, hand_r = (x - 90 * s, sh_y - 22 * s), (x + 90 * s, sh_y - 22 * s)
    elif pose == "hug":
        hand_l, hand_r = (x + 28 * s * (1 if lean_dir >= 0 else -1), sh_y + 34 * s), (x + 52 * s * (1 if lean_dir >= 0 else -1), sh_y + 24 * s)
    elif pose == "think":
        hand_r = (head_x + 18 * s, head_y + head_r * 0.65)
        hand_l = (x - 48 * s, hip_y + 2 * s)
    elif pose == "give":
        hand_r = (x + 70 * s, sh_y + 20 * s)
    elif pose == "wave":
        hand_r = (x + 78 * s, sh_y - 28 * s)
    elif pose == "sit":
        hand_l, hand_r = (x - 34 * s, hip_y + 18 * s), (x + 34 * s, hip_y + 18 * s)
    elif pose == "umbrella":
        hand_r = (x + 24 * s, sh_y + 16 * s)
        # Painted oil-paper umbrella (油紙傘)
        ux, uy = head_x + 10 * s, head_y - head_r * 2.15
        c.line([(hand_r[0], hand_r[1] + 10 * s), (ux, uy - 24 * s)], G.rgba(pal["ink_near"], 230), 4.0 * s)
        c.pieslice(ux, uy + 24 * s, 118 * s, 56 * s, 180, 360, fill=G.rgba(pal["vermilion"], 232), outline=G.rgba(pal["gold"], 220), w=2.5 * s)
        c.line([(ux - 98 * s, uy + 18 * s), (ux + 98 * s, uy + 18 * s)], G.rgba(pal["gold"], 210), 2.5 * s)

    c.poly([(head_x - 26 * s, sh_y + 8 * s), hand_l, (hand_l[0] + 10 * s, hand_l[1] + 50 * s), (head_x - 28 * s, hip_y + 12 * s)], fill=G.rgba(robe_c))
    c.poly([(head_x + 26 * s, sh_y + 8 * s), hand_r, (hand_r[0] - 10 * s, hand_r[1] + 50 * s), (head_x + 28 * s, hip_y + 12 * s)], fill=G.rgba(robe_c))

    # Neck & head
    c.rect(head_x - 8 * s, head_y + head_r * 0.72, head_x + 8 * s, sh_y + 8 * s, fill=G.rgba((238, 206, 188)), r=3 * s)
    if back:
        c.ell(head_x, head_y, head_r, head_r * 1.05, fill=G.rgba(hair_c))
    else:
        c.ell(head_x, head_y, head_r, head_r * 1.08, fill=G.rgba(skin_c))
        c.pieslice(head_x, head_y - head_r * 0.04, head_r * 1.04, head_r * 1.08, 195, 345, fill=G.rgba(hair_c))
        c.poly([(head_x - head_r, head_y - head_r * 0.1), (head_x - head_r * 0.76, head_y - head_r * 0.1), (head_x - head_r * 0.85, head_y + head_r * 0.9), (head_x - head_r * 1.05, head_y + head_r * 0.75)], fill=G.rgba(hair_c))
        c.poly([(head_x + head_r, head_y - head_r * 0.1), (head_x + head_r * 0.76, head_y - head_r * 0.1), (head_x + head_r * 0.85, head_y + head_r * 0.9), (head_x + head_r * 1.05, head_y + head_r * 0.75)], fill=G.rgba(hair_c))
        _draw_classical_face(c, head_x, head_y, head_r, face)
        if role == "grandpa":
            c.poly([(head_x - 8 * s, head_y + head_r * 0.85), (head_x + 8 * s, head_y + head_r * 0.85), (head_x, head_y + head_r * 1.55)], fill=(224, 224, 228, 235))

    return {"head": (head_x, head_y), "hand_l": hand_l, "hand_r": hand_r, "foot": (x, foot_y + jump_dy)}


def _draw_pavilion(c: G.Canvas, cx: float, base_y: float, s: float, pal: Dict[str, Tuple[int, int, int]]) -> None:
    """Classical Chinese upturned-eaves pavilion (飛簷古亭)."""
    ink = G.rgba(pal["ink_mid"], 235)
    red = G.rgba(pal["vermilion"], 225)
    # Platform + crimson pillars
    c.rect(cx - 105 * s, base_y - 16 * s, cx + 105 * s, base_y, fill=ink)
    for dx in (-72, -26, 26, 72):
        c.line([(cx + dx * s, base_y - 16 * s), (cx + dx * s, base_y - 108 * s)], red, 8 * s)
    # Double upturned curved roof eaves
    c.poly([(cx - 138 * s, base_y - 102 * s), (cx - 115 * s, base_y - 122 * s), (cx, base_y - 168 * s),
            (cx + 115 * s, base_y - 122 * s), (cx + 138 * s, base_y - 102 * s)], fill=ink)
    c.poly([(cx - 92 * s, base_y - 154 * s), (cx, base_y - 205 * s), (cx + 92 * s, base_y - 154 * s)], fill=ink)
    c.ell(cx, base_y - 214 * s, 8 * s, 10 * s, fill=G.rgba(pal["gold"], 235))
    # Hanging red lantern inside pavilion
    c.line([(cx, base_y - 106 * s), (cx, base_y - 78 * s)], ink, 2 * s)
    c.glow_dot(cx, base_y - 68 * s, 14 * s, pal["vermilion"], 195)


def _draw_plum_branch(c: G.Canvas, side: int, pal: Dict[str, Tuple[int, int, int]], r: random.Random) -> None:
    """Gnarled ink plum branch with crimson blossoms framing upper corner (紅梅)."""
    ink = G.rgba(pal["ink_near"], 225)
    x0 = 0.0 if side < 0 else float(W)
    dx = 1.0 if side < 0 else -1.0
    pts = [(x0, 120.0), (x0 + dx * 170, 175.0), (x0 + dx * 340, 145.0), (x0 + dx * 485, 225.0)]
    c.line(pts, ink, 10.0)
    c.line([(x0 + dx * 210, 165.0), (x0 + dx * 290, 260.0)], ink, 6.0)
    c.line([(x0 + dx * 320, 150.0), (x0 + dx * 410, 88.0)], ink, 5.0)
    for px, py in pts[1:] + [(x0 + dx * 275, 245.0), (x0 + dx * 395, 96.0), (x0 + dx * 440, 205.0), (x0 + dx * 155, 162.0)]:
        for _ in range(3):
            bx, by = px + r.uniform(-34, 34), py + r.uniform(-28, 28)
            c.ell(bx, by, r.uniform(9, 14), r.uniform(9, 14), fill=G.rgba(pal["vermilion"], 220))
            c.ell(bx, by, 3.5, 3.5, fill=G.rgba(pal["gold"], 240))


def _draw_cinnabar_seal(c: G.Canvas, x: float, y: float, pal: Dict[str, Tuple[int, int, int]]) -> None:
    """Traditional small vermilion seal mark in upper corner (朱砂印章)."""
    s = 42.0
    red = G.rgba(pal["vermilion"], 205)
    c.rect(x, y, x + s, y + s * 1.45, fill=red, r=4.0)
    # Abstract geometric seal-script glyph strokes inside
    ink_w = G.rgba(pal["paper1"], 230)
    c.rect(x + 6, y + 6, x + s - 6, y + s * 1.45 - 6, fill=None, outline=ink_w, w=2.2)
    c.line([(x + s * 0.5, y + 11), (x + s * 0.5, y + s * 1.45 - 11)], ink_w, 2.2)
    c.line([(x + 11, y + s * 0.55), (x + s - 11, y + s * 0.55)], ink_w, 2.2)
    c.line([(x + 12, y + s * 1.02), (x + s - 12, y + s * 1.02)], ink_w, 2.2)


def _draw_crane(c: G.Canvas, cx: float, cy: float, s: float, col: Tuple[int, ...], ink: Tuple[int, ...]) -> None:
    c.line([(cx - 34 * s, cy + 6 * s), (cx - 10 * s, cy - 16 * s), (cx, cy), (cx + 12 * s, cy - 18 * s), (cx + 36 * s, cy + 4 * s)], col, 4.5 * s)
    c.line([(cx, cy), (cx + 18 * s, cy + 8 * s)], ink, 3.0 * s)


def _draw_stone_bridge(c: G.Canvas, cx: float, wy: float, span: float, pal: Dict[str, Tuple[int, int, int]]) -> None:
    """Classical Song-style arched stone bridge sitting right on the water line (石拱橋)."""
    stone = G.rgba(G.lerp_rgb(pal["paper2"], pal["ink_far"], 0.24), 240)
    dark = G.rgba(pal["ink_near"], 235)
    c.poly([
        (cx - span, wy), (cx - span * 0.48, wy - 56), (cx, wy - 72), (cx + span * 0.48, wy - 56), (cx + span, wy),
        (cx + span * 0.54, wy), (cx + span * 0.34, wy - 36), (cx, wy - 48), (cx - span * 0.34, wy - 36), (cx - span * 0.54, wy),
    ], fill=stone, outline=dark, w=2.6)
    for dx, dy in ((-0.75, -24), (-0.38, -58), (0.0, -72), (0.38, -58), (0.75, -24)):
        c.line([(cx + dx * span, wy + dy), (cx + dx * span, wy + dy - 22)], dark, 4.0)


def _draw_ancient_world(bg_c: G.Canvas, sc: G.Canvas, family: str, sub: str, info: Dict[str, Any],
                        pal: Dict[str, Tuple[int, int, int]], orb_xy: Tuple[float, float], orb_r: float,
                        r: random.Random) -> Tuple[float, Optional[int], bool]:
    """Paint 7 genuinely distinct classical Chinese worlds."""
    ink_far = G.rgba(pal["ink_far"], 185)
    ink_mid = G.rgba(pal["ink_mid"], 225)
    ink_near = G.rgba(pal["ink_near"], 246)
    mineral = G.rgba(pal["mineral"], 212)
    red = G.rgba(pal["vermilion"], 220)
    gold = G.rgba(pal["gold"], 232)
    lm_side = 1440.0 if orb_xy[0] < 960 else (460.0 if info["pos"] != "l" else 1460.0)
    if abs(lm_side - orb_xy[0]) < 240:
        lm_side = 420.0 if orb_xy[0] > 960 else 1500.0
    is_moon = info["frame"] == "moon" or info["prop"] == "bigmoon" or info["light"] == "night"

    def shanshui_ridge(y0: float, peak_h: float, col: Tuple[int, ...], sharp: float = 1.0) -> None:
        pts = [(-40.0, H), (-40.0, y0)]
        phase = r.uniform(0.0, 3.14)
        for x in np.linspace(0, W, 13):
            dy = (abs(math.sin(x / 290.0 + phase)) * peak_h + abs(math.cos(x / 170.0)) * peak_h * 0.32) * sharp
            pts.append((float(x), y0 - dy))
        pts.append((W + 40.0, H))
        bg_c.poly(pts, fill=col)

    if family == "indoor":
        # Classical scholar's chamber overlooking moonlit peaks (軒窗望月)
        wall_c = G.rgba(G.lerp_rgb(pal["paper1"], pal["ink_near"], 0.16), 245)
        wood_c = G.rgba(pal["ink_near"], 248)
        shanshui_ridge(620, 175, ink_far)
        shanshui_ridge(690, 125, mineral)
        if info["frame"] != "window":
            sc.rect(0, 0, 410, H, fill=wall_c); sc.rect(1510, 0, W, H, fill=wall_c)
            sc.rect(410, 0, 1510, 130, fill=wall_c); sc.rect(410, 745, 1510, H, fill=wall_c)
            sc.rect(410, 130, 1510, 745, fill=None, outline=wood_c, w=18.0, r=18.0)
            sc.rect(424, 144, 1496, 731, fill=None, outline=G.rgba(pal["vermilion"], 175), w=4.0, r=12.0)
            sc.rect(1290, 795, 1480, 815, fill=wood_c, r=4)
            sc.rect(1335, 762, 1375, 795, fill=mineral, outline=wood_c, w=2.0, r=6)
            sc.ell(1425, 780, 16, 14, fill=G.rgba(pal["paper2"], 230), outline=wood_c, w=1.5)
        # Warm glowing silk palace lantern & dark wood window ledge
        sc.line([(650, 90), (650, 225)], wood_c, 3.0)
        sc.glow_dot(650, 265, 34, pal["gold"], 175)
        sc.ell(650, 265, 28, 36, fill=red, outline=wood_c, w=2.0)
        sc.rect(0, 800, W, H, fill=G.rgba(G.lerp_rgb(pal["ink_near"], (72, 46, 36), 0.35), 252))
        return 830.0 if info["frame"] == "window" else 905.0, None, False

    if family == "snow":
        # Crimson palace walls draped in white snow + winter red plum (雪落紅牆・踏雪尋梅)
        shanshui_ridge(655, 190, ink_far)
        red_wall = G.rgba(G.lerp_rgb(pal["vermilion"], pal["ink_mid"], 0.32), 236)
        sc.rect(0, 620, 560, 860, fill=red_wall)
        sc.rect(1360, 600, W, 860, fill=red_wall)
        # Upturned dark tiles + thick white snow cap along wall top
        sc.poly([(-20, 620), (590, 620), (575, 592), (-20, 592)], fill=ink_near)
        sc.poly([(1330, 600), (W + 20, 600), (W + 20, 572), (1345, 572)], fill=ink_near)
        sc.rect(-20, 580, 585, 602, fill=(248, 250, 255, 240), r=10)
        sc.rect(1335, 560, W + 20, 582, fill=(248, 250, 255, 240), r=10)
        _draw_pavilion(sc, lm_side, 710, 0.95, pal)
        _draw_plum_branch(sc, 1 if orb_xy[0] < 960 else -1, pal, r)
        # Snow-blanketed ground bank
        sc.poly([(-40, H), (-40, 845), (540, 825), (1320, 848), (W + 40, 830), (W + 40, H)],
                fill=G.rgba(G.lerp_rgb(pal["paper2"], (236, 242, 248), 0.65), 248))
        return 905.0, None, False

    if family == "urban":
        # Jiangnan stepped horse-head walls (馬頭牆), upturned eaves, warm windows & palace lanterns
        shanshui_ridge(615, 165, ink_far)
        wall_w = G.rgba(G.lerp_rgb(pal["paper2"], (236, 232, 224), 0.5), 242)
        for bx, bw, bh in ((60, 195, 210), (240, 230, 275), (455, 175, 195), (1280, 190, 235), (1450, 240, 285), (1675, 210, 220)):
            top_y = 830 - bh
            sc.rect(bx, top_y, bx + bw, 835, fill=wall_w, outline=ink_mid, w=2.4)
            # Stepped matouqiang gable crown + dark tiled eaves
            sc.poly([(bx - 16, top_y + 4), (bx + bw * 0.5, top_y - 44), (bx + bw + 16, top_y + 4)], fill=ink_near)
            sc.rect(bx + bw * 0.34, top_y + 52, bx + bw * 0.66, top_y + 104, fill=gold, outline=ink_mid, w=2.0, r=4)
            sc.glow_dot(bx + bw * 0.5, top_y + 78, 36, pal["gold"], 120)
        if info["landmark"] and info["landmark"] not in ("none", "rooftop", "signpost"):
            G.draw_parts_landmark(sc, info["landmark"], lm_side, 810, 0.90,
                                  {"M": pal["ink_mid"], "W": pal["gold"], "R": pal["vermilion"]}, pal["gold"])
        else:
            _draw_pavilion(sc, lm_side, 785, 0.92, pal)
        # Hanging red palace lanterns strung across upper eaves
        for lx in (350, 620, 1300, 1570):
            ly = 215 + abs(lx - 960) * 0.08
            sc.line([(lx, 120), (lx, ly)], ink_near, 2.5)
            sc.glow_dot(lx, ly + 22, 26, pal["gold"], 165)
            sc.ell(lx, ly + 22, 18, 22, fill=red, outline=ink_near, w=1.8)
        sc.poly([(-40, H), (-40, 825), (W + 40, 825), (W + 40, H)], fill=ink_near)
        sc.poly([(720, 825), (1200, 825), (1540, H), (380, H)], fill=G.rgba(G.lerp_rgb(pal["ink_near"], pal["ink_mid"], 0.35), 215))
        return 905.0, None, False

    if family == "water":
        # Arched stone bridge, weeping willow, lotus pads & river lanterns (荷塘石橋・畫舫)
        shanshui_ridge(630, 195, ink_far)
        shanshui_ridge(685, 135, mineral)
        hy = 690
        if sub == "bridge":
            _draw_stone_bridge(sc, lm_side, hy + 2, 235.0, pal)
        elif sub == "waterfall":
            sc.rect(lm_side - 52, 465, lm_side + 52, hy + 15, fill=(242, 246, 250, 200), r=18)
            sc.ell(lm_side, hy + 12, 110, 26, fill=(248, 250, 252, 185))
        elif sub == "coast":
            _draw_pavilion(sc, lm_side, 645, 0.96, pal)
            sx_j = 1920.0 - lm_side
            sc.poly([(sx_j - 42, hy + 14), (sx_j + 46, hy + 14), (sx_j + 28, hy + 28), (sx_j - 26, hy + 28)], fill=ink_near)
            sc.poly([(sx_j - 6, hy + 12), (sx_j - 6, hy - 68), (sx_j + 34, hy - 42), (sx_j + 26, hy + 10)], fill=ink_mid)
        else:
            _draw_pavilion(sc, lm_side, hy + 8, 0.96, pal)
        # Graceful weeping willow anchored from side bank curving across top corner (垂柳)
        wx0 = -20.0 if orb_xy[0] > 960 else W + 20.0
        wdx = 1.0 if wx0 < 960 else -1.0
        sc.line([(wx0, 520), (wx0 + wdx * 110, 265), (wx0 + wdx * 330, 185)], ink_near, 11.0)
        for k in range(11):
            t_b = 0.25 + k * 0.072
            vx = wx0 + wdx * (85 + k * 25)
            vy0 = 265 - (t_b * 75) + abs(k - 5) * 4
            len_y = r.uniform(145, 255)
            sway = wdx * r.uniform(18, 42)
            sc.line([(vx, vy0), (vx + sway * 0.45, vy0 + len_y * 0.55), (vx + sway, vy0 + len_y)], G.rgba(pal["mineral"], 205), 3.0)
        return 905.0, hy, True

    if family == "mountain":
        shanshui_ridge(640, 285, ink_far, sharp=1.22)
        if sub == "desert":
            bg_c.poly([(-40, H), (-40, 680), (540, 560), (1120, 645), (1680, 550), (W + 40, 660), (W + 40, H)], fill=G.rgba(pal["gold"], 120))
            sc.poly([(lm_side - 38, 725), (lm_side - 24, 585), (lm_side + 24, 585), (lm_side + 38, 725)], fill=ink_near)
            sc.poly([(-40, H), (-40, 845), (620, 820), (1320, 848), (W + 40, 830), (W + 40, H)], fill=ink_near)
            return 905.0, None, False
        if sub == "aurora":
            bg_c.line([(float(x), 240 + math.sin(x / 230.0) * 48.0) for x in range(0, W + 1, 120)], G.rgba(pal["mineral"], 125), 26.0)
        # Sea of clouds drifting between valleys
        for cy, cw in ((560, 560), (630, 720), (590, 480)):
            cx = r.uniform(280, W - 280)
            bg_c.rect(cx - cw * 0.5, cy - 22, cx + cw * 0.5, cy + 22, fill=G.rgba(pal["paper2"], 165), r=20)
        shanshui_ridge(705, 195, mineral, sharp=1.15)
        if sub == "terraces":
            for ty in (650, 705, 760):
                sc.line([(0, ty), (960, ty - 24), (W, ty + 16)], G.rgba(pal["gold"], 155), 3.0)
        else:
            wfx = 390.0 if orb_xy[0] > 960 else 1530.0
            sc.rect(wfx - 46, 460, wfx + 46, 855, fill=(242, 246, 250, 195), r=18)
            for sx in (-24, 0, 22):
                sc.line([(wfx + sx, 468), (wfx + sx, 845)], G.rgba(pal["paper2"], 210), 4.0)
            sc.ell(wfx, 845, 95, 28, fill=(248, 250, 252, 180))
        # Cliffside gnarled welcoming pine (迎客松)
        px0 = 1580.0 if wfx < 960 else 340.0
        sc.line([(px0, 845), (px0 - (px0 - 960) * 0.14, 595), (px0 - (px0 - 960) * 0.24, 535)], ink_near, 11.0)
        for dx, dy, rx in ((-70, -15, 76), (25, -42, 86), (92, -8, 68)):
            sc.ell(px0 - (px0 - 960) * 0.22 + dx, 540 + dy, rx, 26, fill=ink_mid)
        # Soaring cranes (仙鶴)
        for cr_x, cr_y, cs in ((720, 260, 0.95), (815, 225, 0.72), (1120, 290, 0.80)):
            _draw_crane(sc, cr_x, cr_y, cs, (250, 248, 244, 235), ink_mid)
        if info["landmark"] and info["landmark"] not in ("none",):
            G.draw_parts_landmark(sc, info["landmark"], lm_side, 780, 0.88,
                                  {"M": pal["ink_mid"], "W": pal["gold"], "R": pal["vermilion"]}, pal["gold"])
        sc.poly([(-40, H), (-40, 845), (620, 820), (1320, 848), (W + 40, 830), (W + 40, H)], fill=ink_near)
        return 905.0, None, False

    # family == "garden": bamboo / blossom / autumn / courtyard moon-gate
    shanshui_ridge(655, 195, ink_far)
    shanshui_ridge(720, 145, mineral)
    if sub == "bamboo":
        for bx0 in (110.0, W - 340.0):
            for k in range(4):
                bx = bx0 + k * 48 + r.uniform(-12, 12)
                lean = r.uniform(-30, 30)
                top_y = r.uniform(160, 310)
                sc.line([(bx, H), (bx + lean * 0.5, (H + top_y) * 0.5), (bx + lean, top_y)], G.rgba(pal["ink_mid"], r.randint(145, 210)), r.uniform(6, 10))
                for frac in (0.30, 0.52, 0.72, 0.88):
                    nx, ny = bx + lean * frac, H - (H - top_y) * frac
                    sl = -1 if (k + int(frac * 10)) % 2 == 0 else 1
                    for ao, ll in ((-0.4, 54), (0.0, 64), (0.3, 48)):
                        ang = (0.0 if sl > 0 else math.pi) + ao * sl
                        ex, ey = nx + math.cos(ang) * ll, ny + math.sin(ang) * ll * 0.72
                        sc.poly([(nx, ny), ((nx + ex) * 0.5, (ny + ey) * 0.5 - 6), (ex, ey), ((nx + ex) * 0.5, (ny + ey) * 0.5 + 8)], G.rgba(pal["ink_mid"], 180))
    elif sub == "blossom":
        # Pink peach-blossom archway framing both upper corners + floating petals (十里桃花)
        blossom_c = G.rgba(G.lerp_rgb(pal["vermilion"], (252, 178, 196), 0.55), 235)
        for side in (-1, 1):
            x0 = 0.0 if side < 0 else float(W)
            dx = 1.0 if side < 0 else -1.0
            sc.line([(x0, 260), (x0 + dx * 220, 200), (x0 + dx * 430, 235)], ink_near, 11.0)
            for px, py in ((x0 + dx * 180, 195), (x0 + dx * 310, 215), (x0 + dx * 410, 235)):
                for _ in range(5):
                    sc.ell(px + r.uniform(-48, 48), py + r.uniform(-36, 36), r.uniform(11, 18), r.uniform(10, 16), fill=blossom_c)
        for _ in range(28):
            sc.ell(r.uniform(120, W - 120), r.uniform(220, 820), 6, 4, fill=blossom_c)
    elif sub == "autumn":
        # Crimson maple & golden ginkgo grove (紅楓銀杏古道)
        maple_c = G.rgba(pal["vermilion"], 220)
        ginkgo_c = G.rgba(pal["gold"], 225)
        for tx, col in ((220, maple_c), (410, ginkgo_c), (1510, ginkgo_c), (1700, maple_c)):
            sc.line([(tx, 855), (tx, 460)], ink_near, 12.0)
            for dx, dy, rad in ((0, 0, 95), (-65, 30, 70), (68, 25, 72)):
                sc.ell(tx + dx, 460 + dy, rad, rad * 0.72, fill=col)
        for _ in range(26):
            sc.ell(r.uniform(80, W - 80), r.uniform(300, 830), 6, 4, fill=maple_c if r.random() < 0.5 else ginkgo_c)
    else:
        # Suzhou courtyard Moon-Gate wall (園林月洞門)
        wall_w = G.rgba(G.lerp_rgb(pal["paper2"], (236, 230, 218), 0.45), 235)
        gx = lm_side
        sc.rect(gx - 210, 560, gx + 210, 845, fill=wall_w, outline=ink_mid, w=3.0)
        sc.poly([(gx - 235, 560), (gx + 235, 560), (gx + 215, 534), (gx - 215, 534)], fill=ink_near)
        sc.ell(gx, 705, 112, 112, fill=G.rgba(pal["paper0"], 240), outline=ink_near, w=5.0)
        _draw_pavilion(sc, 1920.0 - gx, 745, 0.85, pal)
    sc.poly([(-40, H), (-40, 845), (560, 825), (1240, 852), (W + 40, 830), (W + 40, H)], fill=ink_near)
    return 905.0, None, False


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("ancient", spec, seed, info["n"] + int(look or 0) * 13)
    r = random.Random(h_seed)
    hue_deg, sat_mul = G.world_hue(world, h_seed)
    base_pal = ANCIENT_PAL.get(info["light"], ANCIENT_PAL["dawn"])
    pal = {k: G.shift_rgb(v, hue_deg * 0.45, sat_mul) for k, v in base_pal.items()}

    # 1. Warm Xuan rice-paper wash backdrop
    is_moon = info["frame"] == "moon" or info["prop"] == "bigmoon" or info["light"] == "night"
    orb_xy = (960.0, 360.0) if info["frame"] == "moon" else (1420.0 if info["pos"] != "r" else 500.0, 270.0)
    orb_r = 165.0 if info["frame"] == "moon" else 92.0
    base = G.gradient_sky(pal["paper0"], pal["paper1"], pal["paper2"], orb_xy=orb_xy, orb_r=orb_r,
                          glow_col=pal["gold"] if info["light"] == "night" else (255, 248, 236), glow_strength=0.30)

    # 2. Classify into 36+ classical Chinese scenery & full architectural worlds
    family, sub = G.classify_scene(info, h_seed, look=look)
    v = G.cycle_variant("ancient", spec, seed, info["n"], look, 3)
    bg_c = G.Canvas(h_seed ^ 0x11)
    show_ext_sky = (family != "indoor") and not (family == "world" and sub in PW.ENCLOSED_WORLDS)
    if info["weather"] != "rain" and show_ext_sky and family != "world":
        orb_col = (248, 242, 224) if is_moon else pal["vermilion"]
        bg_c.ell(orb_xy[0], orb_xy[1], orb_r, orb_r, fill=G.rgba(orb_col, 228 if is_moon else 198))
    if show_ext_sky:
        for _ in range(3):
            cx, cy = r.uniform(220, W - 220), r.uniform(135, 380)
            bg_c.rect(cx - 190, cy - 14, cx + 190, cy + 14, fill=G.rgba(pal["paper2"], 135), r=14)
            bg_c.rect(cx - 95, cy - 30, cx + 125, cy - 4, fill=G.rgba(pal["paper2"], 115), r=13)

    sc = G.Canvas(h_seed ^ 0x22)
    if family == "world":
        ground, water_y = PW.draw_world_pillow(sc, "ancient", sub, info, pal, orb_xy, orb_r, v)
        draw_lotus = False
    else:
        ground, water_y, draw_lotus = _draw_ancient_world(bg_c, sc, family, sub, info, pal, orb_xy, orb_r, r)
    _draw_cinnabar_seal(sc, W - 96 if orb_xy[0] < 960 else 54, 54, pal)
    base = bg_c.composite_onto(base, blur_px=1.8)
    base = sc.composite_onto(base)

    # 3. Water reflection + lotus pond / river lanterns / sampan boat
    if water_y is not None:
        base = G.water_reflect(base, water_y, pal["ink_far"], pal["paper2"], orb_xy, h_seed, clarity=0.60)
        wfg = G.Canvas(h_seed ^ 0x29)
        if family != "world":
            bx = 1480.0 if orb_xy[0] > 960 else 420.0
            wfg.poly([(bx - 92, water_y + 72), (bx + 92, water_y + 72), (bx + 62, water_y + 92), (bx - 62, water_y + 92)], fill=G.rgba(pal["ink_near"], 228))
            wfg.pieslice(bx - 10, water_y + 74, 38, 30, 180, 360, fill=G.rgba(pal["ink_mid"], 230))
        if draw_lotus:
            # Floating jade lotus leaves & pink blossoms + glowing river lanterns (荷花河燈)
            for lx, ly in ((240, 775), (340, 800), (1560, 780), (1680, 805)):
                wfg.ell(lx, ly, 42, 13, fill=G.rgba(pal["mineral"], 220))
                wfg.ell(lx + 18, ly - 8, 12, 10, fill=G.rgba(G.lerp_rgb(pal["vermilion"], (255, 195, 208), 0.5), 235))
            for rlx, rly in ((620, 745), (1280, 755)):
                wfg.glow_dot(rlx, rly, 22, pal["gold"], 180)
                wfg.rect(rlx - 10, rly - 10, rlx + 10, rly + 6, fill=G.rgba(pal["gold"], 235), r=2)
        wfg.poly([(-40, H), (-40, 880), (480, 845), (1040, 868), (1560, 848), (W + 40, 880), (W + 40, H)], fill=G.rgba(pal["ink_near"], 250))
        base = wfg.composite_onto(base)

    # 4. Foreground layer (balustrade, palace lanterns, stone lanterns, reeds, stones, flowers)
    fg_c = G.Canvas(h_seed ^ 0x2F)
    G.draw_foreground(fg_c, info["front"], ground, pal["ink_near"], pal["vermilion"], pal["gold"], "ancient", r)
    base = fg_c.composite_onto(base)

    # 5. Hanfu figures with classical 16-emotion faces + expressive poses + `hands` close-up
    cast_seed = G.song_cast_seed(world, seed)
    roles = G.resolve_cast_roles(info["subject"], info["frame"], info["who"], cast_seed)
    anchors: List[Dict[str, Any]] = []
    if info["frame"] == "hands":
        fc = G.Canvas(h_seed ^ 0x33)
        r0 = ROBE_BANK[cast_seed % len(ROBE_BANK)]
        r1 = ROBE_BANK[(cast_seed + 1) % len(ROBE_BANK)]
        G.draw_hands_closeup(fc, "ancient", r0, r1, pal["vermilion"], pal["gold"], (254, 232, 216))
        base = fc.composite_onto(base)
    elif roles:
        fc = G.Canvas(h_seed ^ 0x33)
        back = G.is_back_view(info["subject"], info["frame"])
        cx = {"l": 620.0, "c": 960.0, "r": 1300.0}.get(info["pos"], 960.0)
        fig_h = 850.0 if info["frame"] == "close" else (250.0 if info["frame"] in ("wide", "far", "moon") else 380.0)
        fy = (H + 305.0) if info["frame"] == "close" else ground
        pose = G.resolve_pose(info["subject"], info["frame"], info["weather"])
        if len(roles) == 2:
            gap_mul = {"hug": 0.22, "apart": 0.92, "give": 0.48}.get(pose, 0.36)
            gap = fig_h * gap_mul
            anchors.append(_draw_hanfu_figure(fc, cx - gap * 0.5, fy, fig_h, roles[0], pose, info["face"], back, pal, cast_seed + 1, lean_dir=1))
            anchors.append(_draw_hanfu_figure(fc, cx + gap * 0.5, fy, fig_h * 0.94, roles[1], pose, info["face"], back, pal, cast_seed + 5, lean_dir=-1))
        else:
            anchors.append(_draw_hanfu_figure(fc, cx, fy, fig_h, roles[0], pose, info["face"], back, pal, cast_seed + 3, lean_dir=0))
        base = fc.composite_onto(base)

    # 6. Props & weather in ink-wash mineral harmony
    pc = G.Canvas(h_seed ^ 0x44)
    if info["prop"] and info["prop"] != "none" and not (info["prop"] == "umbrella" and info["weather"] == "rain" and roles):
        spots = G.stage_prop_positions(info["frame"], anchors, ground, info["count"], info["n"], r, orb_xy=orb_xy, orb_r=orb_r)
        tint = lambda col: G.lerp_rgb((int(col[0]), int(col[1]), int(col[2])), pal["mineral"], 0.35)
        for px, py, psz in spots:
            if not G.draw_icon_harmonised(pc, info["prop"], px, py, psz, tint, alpha=228,
                                          outline_col=G.rgba(pal["ink_mid"], 115), glow_col=pal["gold"]):
                pc.glow_dot(px, py, psz * 0.22, pal["vermilion"], 195)
    if info["weather"] == "rain":
        for _ in range(150):
            rx, ry, L = r.uniform(-40, W + 40), r.uniform(-40, H), r.uniform(45, 95)
            pc.line([(rx, ry), (rx - L * 0.18, ry + L)], G.rgba(pal["ink_far"], 115), 1.8)
    elif info["weather"] == "snow":
        for _ in range(115):
            pc.ell(r.uniform(0, W), r.uniform(0, H), r.uniform(2, 5.5), r.uniform(2, 5.5), fill=(255, 252, 246, 200))
    base = pc.composite_onto(base)

    if info["frame"] in ("window", "photo", "split", "globe", "memory", "tilt"):
        base = G.apply_special_framing(base, info["frame"], pal["vermilion"], pal["ink_near"], pal["gold"], info["weather"], h_seed, style="ancient")
    return G.finish_card(base, pal["ink_near"], h_seed, grain_sigma=4.0, bottom_veil=0.20, border_col=pal["ink_mid"])
