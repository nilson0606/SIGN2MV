"""SVG Vector Style 2: Ancient Ink-Wash Guofeng Illustration (極簡_SVG・古風).

Features misty multi-layer cubic Bézier karst mountains, hazy glowing moon/sun,
arched stone bridges with water reflections, weeping willows, sampans, red palace
lanterns, flowing Hanfu robes with silk ribbons, oil-paper umbrellas, and red seal.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from . import card_gemini as G
from . import card_gemini_svg as S

W, H = S.W, S.H

ANC_PAL: Dict[str, Dict[str, Any]] = {
    "dawn": {
        "sky": [(0.0, (56, 72, 102)), (0.45, (148, 138, 152)), (1.0, (238, 214, 192))],
        "glow": (255, 224, 170), "far": (122, 126, 150), "mid": (74, 96, 112), "near": (26, 36, 48),
        "acc": (196, 68, 56), "water": (94, 116, 132), "jade": (92, 146, 136), "ivory": (244, 238, 226),
    },
    "day": {
        "sky": [(0.0, (132, 174, 198)), (0.50, (194, 218, 226)), (1.0, (238, 240, 232))],
        "glow": (255, 244, 206), "far": (118, 148, 158), "mid": (68, 112, 114), "near": (30, 50, 54),
        "acc": (198, 66, 54), "water": (96, 142, 152), "jade": (82, 142, 132), "ivory": (246, 242, 232),
    },
    "golden": {
        "sky": [(0.0, (86, 102, 128)), (0.48, (186, 162, 138)), (1.0, (245, 218, 170))],
        "glow": (255, 222, 148), "far": (136, 124, 118), "mid": (78, 86, 84), "near": (32, 34, 42),
        "acc": (192, 72, 54), "water": (112, 118, 116), "jade": (94, 138, 126), "ivory": (246, 238, 222),
    },
    "sunset": {
        "sky": [(0.0, (68, 58, 92)), (0.44, (158, 96, 106)), (0.80, (226, 154, 120)), (1.0, (248, 206, 164))],
        "glow": (255, 202, 132), "far": (122, 88, 108), "mid": (74, 62, 82), "near": (30, 26, 40),
        "acc": (204, 66, 52), "water": (118, 86, 98), "jade": (86, 128, 122), "ivory": (244, 234, 222),
    },
    "dusk": {
        "sky": [(0.0, (34, 45, 69)), (0.38, (68, 84, 112)), (0.72, (124, 138, 158)), (1.0, (191, 182, 178))],
        "glow": (255, 220, 146), "far": (86, 99, 125), "mid": (56, 77, 94), "near": (26, 34, 48),
        "acc": (184, 54, 44), "water": (78, 104, 124), "jade": (84, 134, 125), "ivory": (244, 238, 228),
    },
    "night": {
        "sky": [(0.0, (14, 20, 42)), (0.45, (32, 46, 78)), (1.0, (66, 82, 116))],
        "glow": (255, 236, 184), "far": (42, 56, 84), "mid": (26, 40, 62), "near": (14, 20, 34),
        "acc": (198, 68, 54), "water": (32, 48, 72), "jade": (74, 118, 112), "ivory": (228, 226, 220),
    },
    "overcast": {
        "sky": [(0.0, (98, 112, 128)), (0.50, (152, 166, 178)), (1.0, (206, 212, 214))],
        "glow": (244, 240, 224), "far": (118, 130, 142), "mid": (74, 92, 102), "near": (32, 42, 50),
        "acc": (186, 62, 52), "water": (94, 114, 124), "jade": (86, 132, 124), "ivory": (240, 236, 228),
    },
}


def _draw_weeping_willow(doc: S.SVGDoc) -> None:
    doc.add('<g>')
    doc.add('<path d="M-20,520 C45,380 95,285 185,215 C255,160 355,115 475,92 C360,132 275,180 205,242 C115,322 65,425 8,555 Z" fill="#17202a"/>')
    doc.add('<path d="M120,265 C195,195 270,152 385,132 C285,165 215,212 145,280 Z" fill="#1d2833"/>')
    for sx0, sy0, length, sway, col in (
        (65, 365, 290, 18, "#24433f"),
        (108, 315, 345, 24, "#2a4e48"),
        (158, 265, 370, 28, "#315750"),
        (216, 216, 355, 24, "#386259"),
        (276, 178, 385, 28, "#294b45"),
        (340, 144, 320, 22, "#39655c"),
        (408, 114, 265, 18, "#2f544c"),
    ):
        ex0, ey0 = sx0 + sway, sy0 + length
        doc.add(f'<path d="M{sx0},{sy0} Q{sx0 + sway*0.4},{sy0 + length*0.5} {ex0},{ey0}" fill="none" stroke="{col}" stroke-width="1.9" opacity="0.86"/>')
        steps = int(length / 22)
        for k in range(1, steps):
            t = k / steps
            lx = (1 - t) ** 2 * sx0 + 2 * (1 - t) * t * (sx0 + sway * 0.4) + t ** 2 * ex0
            ly = (1 - t) ** 2 * sy0 + 2 * (1 - t) * t * (sy0 + length * 0.5) + t ** 2 * ey0
            side = 1 if k % 2 == 0 else -1
            doc.add(f'<ellipse cx="{lx + side*4.5:.1f}" cy="{ly:.1f}" rx="3.2" ry="10.5" transform="rotate({22*side} {lx + side*4.5:.1f} {ly:.1f})" fill="{col}" opacity="0.88"/>')
    doc.add('</g>')


def _draw_ancient_scene(
    doc: S.SVGDoc,
    family: str,
    sub: str,
    light: str,
    frame: str,
    pal: Dict[str, Any],
    r: random.Random,
) -> Tuple[float, Optional[Tuple[float, float]], float]:
    ground = 852.0
    far, mid, near, acc, glow, water = pal["far"], pal["mid"], pal["near"], pal["acc"], pal["glow"], pal["water"]

    # Hazy moon / golden orb
    orb_xy: Optional[Tuple[float, float]] = None
    orb_r = 70.0
    if frame in ("moon", "sil"):
        orb_xy = (960.0, 425.0)
        orb_r = 250.0
        doc.glow(960, 425, 440, glow, 0.90)
        doc.add('<circle cx="960" cy="425" r="240" fill="#fff8e4" opacity="0.94"/>')
    elif light in ("dusk", "night", "dawn", "sunset", "golden"):
        ox, oy = 1435.0, 250.0
        orb_xy = (ox, oy)
        orb_r = 58.0
        doc.glow(ox, oy, 280, glow, 0.85, core=(255, 252, 240))
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="58" fill="#fffdf3" opacity="0.96"/>')

    # Soft cloud wisps
    doc.add('<g opacity="0.40" filter="url(#b_md)">')
    doc.add('<path d="M400,248 C510,222 650,226 770,246 C845,258 935,238 1025,254 C945,274 815,280 700,272 C585,284 465,270 400,248 Z" fill="#e5d9d2"/>')
    doc.add('<path d="M1135,318 C1245,294 1410,298 1565,316 C1645,324 1715,310 1775,324 C1685,340 1530,344 1380,334 C1260,340 1185,333 1135,318 Z" fill="#efe3da"/>')
    doc.add('</g>')

    if family == "indoor":
        wall = S.mix(mid, pal["ivory"], 0.28)
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
        doc.add(f'<circle cx="960" cy="410" r="310" fill="{doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])}" stroke="{S.hx(near)}" stroke-width="14"/>')
        doc.add(f'<path d="M650,410 H1270 M960,100 V720" stroke="{S.hx(near)}" stroke-width="6" opacity="0.72"/>')
        doc.add(f'<rect x="0" y="{ground - 25:.1f}" width="{W}" height="{H - ground + 25:.1f}" fill="{S.hx(near)}"/>')
        return ground, orb_xy, orb_r

    # Ink-wash layered karst mountains with misty bottom fade
    far_g = doc.lin_grad([(0.0, far, 0.90), (0.72, S.mix(far, glow, 0.25), 0.52), (1.0, (205, 202, 198), 0.04)])
    mid_g = doc.lin_grad([(0.0, mid, 0.96), (0.78, S.mix(mid, far, 0.4), 0.72), (1.0, (168, 182, 188), 0.14)])
    doc.add(f'<path d="M-20,680 C160,540 270,395 385,385 C480,378 545,465 655,442 C785,418 890,515 1020,540 C1180,570 1320,370 1475,375 C1610,380 1730,520 1950,488 L1950,740 L-20,740 Z" fill="{far_g}"/>')
    doc.add('<ellipse cx="960" cy="600" rx="1150" ry="70" fill="#d8d6d4" opacity="0.28" filter="url(#b_lg)"/>')
    doc.add(f'<path d="M-20,730 C130,620 245,512 355,522 C460,532 550,618 695,622 C840,626 1020,568 1190,592 C1370,616 1540,508 1715,492 C1820,482 1880,528 1950,552 L1950,760 L-20,760 Z" fill="{mid_g}"/>')

    if family == "water":
        w_g = doc.lin_grad([(0.0, S.mix(water, glow, 0.18), 1.0), (0.5, water, 1.0), (1.0, near, 1.0)])
        doc.add(f'<rect x="0" y="695" width="{W}" height="385" fill="{w_g}"/>')
        if orb_xy:
            doc.add('<g filter="url(#b_md)" opacity="0.44">')
            for i in range(10):
                ry = 716 + i * 19
                rw = 34 + (i % 3) * 24 + i * 7
                doc.add(f'<ellipse cx="{orb_xy[0]:.1f}" cy="{ry}" rx="{rw}" ry="4.5" fill="{S.hx(glow)}" opacity="{0.65 - i*0.045:.2f}"/>')
            doc.add('</g>')
        # Graceful arched stone bridge left-midground
        bx0, bx1 = 175.0, 735.0
        bxm = (bx0 + bx1) * 0.5
        doc.add(f'<path d="M{bx0},776 Q{bxm},648 {bx1},776 L{bx1 - 45},776 Q{bxm},698 {bx0 + 45},776 Z" fill="#c2bcb6"/>')
        doc.add(f'<path d="M{bx0 + 42},776 Q{bxm},696 {bx1 - 42},776 Q{bxm},712 {bx0 + 52},776 Z" fill="#2c3648" opacity="0.86"/>')
        doc.add(f'<path d="M{bx0 + 6},754 Q{bxm},626 {bx1 - 6},754" fill="none" stroke="#b9b2ac" stroke-width="5"/>')
        for k in range(9):
            t = k / 8.0
            px_b = bx0 + 22 + (bx1 - bx0 - 44) * t
            py_top = (1 - t) ** 2 * 754 + 2 * (1 - t) * t * 626 + t ** 2 * 754
            py_bot = (1 - t) ** 2 * 774 + 2 * (1 - t) * t * 648 + t ** 2 * 774
            doc.add(f'<line x1="{px_b:.1f}" y1="{py_top - 4:.1f}" x2="{px_b:.1f}" y2="{py_bot:.1f}" stroke="#8d8a90" stroke-width="4.2"/>')
            doc.add(f'<circle cx="{px_b:.1f}" cy="{py_top - 6:.1f}" r="4.2" fill="#dcd6cf"/>')
        # Warm glowing bridge lantern + sampan boat
        lx, ly = 640, 684
        doc.add(f'<path d="M{lx},{ly + 55} L{lx},{ly - 24} Q{lx},{ly - 38} {lx + 18},{ly - 38}" fill="none" stroke="#2c2930" stroke-width="4.2"/>')
        doc.glow(lx + 18, ly - 14, 115, glow, 0.8)
        doc.add(f'<rect x="{lx + 9}" y="{ly - 26}" width="18" height="24" rx="5" fill="#ffcf6e" stroke="#69341d" stroke-width="1.8"/>')
        # Sampan on river right
        sx, sy = 1485, 784
        doc.add(f'<path d="M{sx - 105},{sy - 4} C{sx - 60},{sy + 18} {sx + 75},{sy + 18} {sx + 125},{sy - 10} L{sx + 95},{sy + 2} L{sx - 82},{sy + 2} Z" fill="#1b2432"/>')
        doc.add(f'<path d="M{sx - 32},{sy} C{sx - 28},{sy - 34} {sx + 34},{sy - 34} {sx + 38},{sy} Z" fill="#2c384a"/>')
        doc.glow(sx - 88, sy - 14, 52, glow, 0.8)
        doc.add(f'<circle cx="{sx - 88}" cy="{sy - 14}" r="4.5" fill="#ffe290"/>')
        # Floating lotus lanterns
        for fx, fy in ((680, 816), (1245, 812), (1665, 825)):
            doc.glow(fx, fy - 6, 62, glow, 0.65)
            doc.add(f'<path d="M{fx - 12},{fy} Q{fx - 6},{fy - 11} {fx},{fy - 1} Q{fx + 6},{fy - 11} {fx + 12},{fy} Z" fill="#f7969e"/>')
            doc.add(f'<circle cx="{fx}" cy="{fy - 5}" r="4" fill="#fff0b8"/>')
    elif family == "garden" and sub == "bamboo":
        for bx in (150, 235, 310, 1620, 1710, 1790):
            doc.add(f'<line x1="{bx}" y1="0" x2="{bx + r.uniform(-24, 24):.1f}" y2="{ground + 20:.1f}" stroke="{S.hx(mid)}" stroke-width="{r.uniform(10, 16):.1f}" opacity="0.82"/>')
    elif family == "snow":
        doc.add(f'<rect x="0" y="720" width="{W}" height="360" fill="#dbe3ec" opacity="0.82"/>')
    else:
        doc.add(f'<path d="M-20,760 Q480,715 960,745 Q1440,775 1940,730 L1940,{H} L-20,{H} Z" fill="{S.hx(mid)}" opacity="0.85"/>')

    # Foreground dark stone terrace
    bank_g = doc.lin_grad([(0.0, near, 1.0), (1.0, S.mix(near, (8, 10, 16), 0.55), 1.0)])
    doc.add(f'<path d="M-10,875 Q480,842 960,848 Q1440,854 1930,878 L1930,{H + 10} L-10,{H + 10} Z" fill="{bank_g}"/>')
    if family in ("water", "garden"):
        _draw_weeping_willow(doc)
    return ground, orb_xy, orb_r


def _draw_ancient_person(
    doc: S.SVGDoc,
    cx: float,
    foot_y: float,
    h: float,
    role: str,
    pose: str,
    face: str,
    back: bool,
    pal: Dict[str, Any],
    seed: int,
    sil: bool = False,
    prop: str = "none",
) -> None:
    scale_role = {"child": 0.68, "father": 1.06, "mother": 0.96, "grandma": 0.90, "grandpa": 0.93}.get(role, 1.0)
    h *= scale_role
    r = h * 0.086
    sit_shift = h * 0.18 if pose == "sit" else (-h * 0.07 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift
    torso_top = fy - h * 0.72
    head_cy = torso_top - r * 1.48

    is_fem = role in ("girl", "mother", "grandma")
    robe_col = pal["ivory"] if is_fem else pal["jade"]
    sash_col = S.mix(pal["jade"], (22, 42, 48), 0.52)
    hair_col = (25, 29, 43) if role not in ("grandma", "grandpa") else (196, 200, 212)
    skin_top, skin_bot = (255, 232, 216), (240, 200, 176)
    if sil:
        robe_col = sash_col = hair_col = skin_top = skin_bot = pal["near"]

    robe_g = doc.lin_grad([(0.0, robe_col, 1.0), (1.0, S.mix(robe_col, (28, 40, 44), 0.36), 1.0)], 0, 0, 0.35, 1)

    doc.add("<g>")
    # 1. Oil-paper umbrella (behind head & hair) when rain or prop == 'umbrella'
    if (pose == "umbrella" or prop == "umbrella") and not sil:
        uh = cx + (-r * 0.35 if not is_fem else r * 0.55)
        uy = head_cy - r * 2.55
        umb_col = pal["acc"] if not is_fem else S.mix(pal["acc"], (238, 128, 62), 0.4)
        ug = doc.rad_grad([(0.0, S.mix(umb_col, (255, 160, 120), 0.35), 1.0), (1.0, S.mix(umb_col, (60, 12, 12), 0.45), 1.0)], 0.42, 0.32, 0.72)
        doc.add(f'<line x1="{uh:.1f}" y1="{torso_top + r*1.6:.1f}" x2="{uh:.1f}" y2="{uy - r*1.2:.1f}" stroke="#5e3a28" stroke-width="{max(2.6, r*0.18):.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{uh - r*4.6:.1f},{uy:.1f} Q{uh:.1f},{uy - r*1.1:.1f} {uh + r*4.6:.1f},{uy:.1f} Q{uh:.1f},{uy + r*0.55:.1f} {uh - r*4.6:.1f},{uy:.1f} Z" fill="#541714" opacity="0.88"/>')
        doc.add(f'<path d="M{uh - r*4.75:.1f},{uy:.1f} C{uh - r*3.5:.1f},{uy - r*2.6:.1f} {uh + r*3.5:.1f},{uy - r*2.6:.1f} {uh + r*4.75:.1f},{uy:.1f} Q{uh:.1f},{uy - r*0.4:.1f} {uh - r*4.75:.1f},{uy:.1f} Z" fill="{ug}"/>')
        doc.add(f'<path d="M{uh - r*4.75:.1f},{uy:.1f} Q{uh:.1f},{uy - r*0.4:.1f} {uh + r*4.75:.1f},{uy:.1f}" fill="none" stroke="#ecd090" stroke-width="2.6" opacity="0.85"/>')

    # 2. Back cascading hair behind Hanfu shoulders (drawn BEFORE robes so zero chin beard!)
    hair_bot = head_cy + (r * 4.2 if is_fem else r * 1.9)
    doc.add(f'<path d="M{cx - r*1.05:.1f},{head_cy - r*0.35:.1f} C{cx - r*1.22:.1f},{head_cy + r*0.8:.1f} {cx - r*1.25:.1f},{hair_bot - r*0.8:.1f} {cx - r*1.0:.1f},{hair_bot:.1f} L{cx + r*1.0:.1f},{hair_bot:.1f} C{cx + r*1.25:.1f},{hair_bot - r*0.8:.1f} {cx + r*1.22:.1f},{head_cy + r*0.8:.1f} {cx + r*1.05:.1f},{head_cy - r*0.35:.1f} Z" fill="{S.hx(hair_col)}"/>')

    # 3. Layered Hanfu robe + draped sleeves + waist sash + flowing silk ribbons
    doc.add(f'<path d="M{cx - r*0.6:.1f},{torso_top:.1f} C{cx - r*1.25:.1f},{torso_top + r*0.08:.1f} {cx - r*1.75:.1f},{torso_top + r*0.5:.1f} {cx - r*1.95:.1f},{torso_top + r*1.6:.1f} C{cx - r*2.35:.1f},{fy - h*0.18:.1f} {cx - r*2.42:.1f},{fy - h*0.04:.1f} {cx - r*2.25:.1f},{fy:.1f} L{cx + r*2.25:.1f},{fy:.1f} C{cx + r*2.35:.1f},{fy - h*0.08:.1f} {cx + r*2.15:.1f},{torso_top + r*2.4:.1f} {cx + r*1.72:.1f},{torso_top + r*0.65:.1f} C{cx + r*1.4:.1f},{torso_top + r*0.15:.1f} {cx + r*0.85:.1f},{torso_top:.1f} {cx + r*0.55:.1f},{torso_top:.1f} Z" fill="{robe_g}"/>')
    # Flowing silk pibo scarf for feminine role
    if is_fem and not sil:
        doc.add(f'<path d="M{cx + r*1.05:.1f},{torso_top + r*0.8:.1f} C{cx + r*2.65:.1f},{torso_top + r*1.8:.1f} {cx + r*2.95:.1f},{torso_top + r*4.2:.1f} {cx + r*2.3:.1f},{fy - h*0.08:.1f} C{cx + r*2.65:.1f},{torso_top + r*4.8:.1f} {cx + r*2.15:.1f},{torso_top + r*2.6:.1f} {cx + r*0.85:.1f},{torso_top + r*1.5:.1f} Z" fill="{S.hx(pal["jade"])}" opacity="0.54"/>')
    # Waist sash & trailing belt ribbons
    sy = torso_top + h * 0.20
    doc.add(f'<path d="M{cx - r*1.25:.1f},{sy:.1f} Q{cx:.1f},{sy + r*0.4:.1f} {cx + r*1.20:.1f},{sy:.1f} L{cx + r*1.25:.1f},{sy + r*0.52:.1f} Q{cx:.1f},{sy + r*0.92:.1f} {cx - r*1.30:.1f},{sy + r*0.52:.1f} Z" fill="{S.hx(sash_col)}"/>')
    doc.add(f'<path d="M{cx - r*0.45:.1f},{sy + r*0.52:.1f} C{cx - r*0.65:.1f},{fy - h*0.18:.1f} {cx - r*0.95:.1f},{fy - h*0.05:.1f} {cx - r*1.15:.1f},{fy:.1f} L{cx - r*0.62:.1f},{fy:.1f} C{cx - r*0.45:.1f},{fy - h*0.08:.1f} {cx - r*0.25:.1f},{fy - h*0.18:.1f} {cx - r*0.12:.1f},{sy + r*0.52:.1f} Z" fill="{S.hx(sash_col)}"/>')

    # 4. Seamless neck + crossed Hanfu collar (jiaoling)
    doc.add(f'<path d="M{cx - r*0.30:.1f},{head_cy + r*0.60:.1f} L{cx + r*0.30:.1f},{head_cy + r*0.60:.1f} L{cx + r*0.38:.1f},{torso_top + r*1.4:.1f} L{cx - r*0.38:.1f},{torso_top + r*1.4:.1f} Z" fill="{S.hx(skin_bot)}"/>')
    doc.add(f'<path d="M{cx - r*0.75:.1f},{torso_top:.1f} L{cx + r*0.1:.1f},{torso_top + r*1.65:.1f} L{cx + r*0.85:.1f},{torso_top:.1f}" fill="none" stroke="{S.hx(sash_col)}" stroke-width="4.2" stroke-linejoin="round"/>')

    if prop in ("coffee", "tea") and not sil and not back:
        S.draw_held_coffee_cup(doc, cx + (r * 0.9 if is_fem else -r * 0.9), torso_top + r * 2.2)

    # 5. Topknot + jade/gold hairpin + expressive face
    doc.add(f'<circle cx="{cx:.1f}" cy="{head_cy - r*1.45:.1f}" r="{r*0.46:.1f}" fill="{S.hx(hair_col)}"/>')
    if not sil:
        doc.add(f'<line x1="{cx - r*0.75:.1f}" y1="{head_cy - r*1.40:.1f}" x2="{cx + r*0.85:.1f}" y2="{head_cy - r*1.25:.1f}" stroke="#ebd088" stroke-width="{max(2.0, r*0.10):.1f}" stroke-linecap="round"/>')
        if is_fem:
            doc.add(f'<circle cx="{cx + r*0.48:.1f}" cy="{head_cy - r*1.20:.1f}" r="{r*0.18:.1f}" fill="{S.hx(pal["acc"])}"/>')

    if back or sil:
        doc.add(f'<circle cx="{cx:.1f}" cy="{head_cy:.1f}" r="{r:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, cx, head_cy, r, face, skin_top, skin_bot, style="ancient", iris_col=(34, 41, 61))
        doc.add(
            f'<path d="M{cx - r*1.04:.1f},{head_cy - r*0.06:.1f} '
            f'C{cx - r*1.12:.1f},{head_cy - r*1.18:.1f} {cx - r*0.42:.1f},{head_cy - r*1.48:.1f} {cx:.1f},{head_cy - r*1.48:.1f} '
            f'C{cx + r*0.48:.1f},{head_cy - r*1.48:.1f} {cx + r*1.12:.1f},{head_cy - r*1.18:.1f} {cx + r*1.04:.1f},{head_cy - r*0.06:.1f} '
            f'C{cx + r*0.80:.1f},{head_cy - r*0.46:.1f} {cx + r*0.42:.1f},{head_cy - r*0.48:.1f} {cx + r*0.10:.1f},{head_cy - r*0.16:.1f} '
            f'C{cx - r*0.24:.1f},{head_cy - r*0.56:.1f} {cx - r*0.68:.1f},{head_cy - r*0.44:.1f} {cx - r*0.88:.1f},{head_cy - r*0.06:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        doc.add(f'<path d="M{cx + r*0.76:.1f},{head_cy - r*0.16:.1f} C{cx + r*1.05:.1f},{head_cy + r*0.65:.1f} {cx + r*1.05:.1f},{head_cy + r*1.75:.1f} {cx + r*0.86:.1f},{head_cy + r*2.45:.1f} C{cx + r*0.65:.1f},{head_cy + r*1.65:.1f} {cx + r*0.65:.1f},{head_cy + r*0.65:.1f} {cx + r*0.65:.1f},{head_cy + r*0.08:.1f} Z" fill="{S.hx(hair_col)}"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    light = info["light"] if info["light"] in ANC_PAL else "dusk"
    bp = ANC_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, seed)

    def t(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return S.shift(c, hue_deg * 0.7, sat_mul)

    pal = {
        "sky": [(o, t(c)) for o, c in bp["sky"]],
        "glow": t(bp["glow"]), "far": t(bp["far"]), "mid": t(bp["mid"]),
        "near": t(bp["near"]), "acc": t(bp["acc"]), "water": t(bp["water"]),
        "jade": t(bp["jade"]), "ivory": bp["ivory"],
    }

    r_sc = random.Random(G.make_seed("svg_anc", spec, seed, info["n"]))
    doc = S.SVGDoc(seed)
    doc.sky_rect(pal["sky"], 0.0, 0.0, 0.18, 1.0)

    family, sub = G.classify_scene(info, seed)
    frame = str(info["frame"] or "mid").lower()
    if frame == "window" and family == "indoor":
        frame = "mid"
    pos = info["pos"]
    ref_x = 960.0 if pos == "c" else (580.0 if pos == "l" else 1340.0)

    if frame == "hands":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.58"/>')
        S.draw_vector_hands_closeup(doc, "ancient", pal["jade"], pal["ivory"], pal["acc"], pal["glow"], (255, 230, 214), (240, 200, 176), info["prop"])
        return S.finish_svg_card(doc, info, "ancient", pal["near"], (223, 216, 206), pal["mid"], pal["glow"], pal["acc"], ref_x, 852.0, None, 0.0, seed, has_seal=True)

    ground, orb_xy, orb_r = _draw_ancient_scene(doc, family, sub, light, frame, pal, r_sc)
    lm = info["landmark"]
    if not (family == "water" and lm == "bridge"):
        S.draw_vector_landmark(doc, lm, pos, info["view"], 680.0 if family == "water" else ground - 190.0,
                               pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "ancient")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "ancient", r_sc)

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")

    if frame != "still" and roles:
        fig_h = 250.0 if frame == "far" else (630.0 if frame == "close" else 385.0)
        foot_y = ground + (280.0 if frame == "close" else (60.0 if frame == "mid" else 18.0))
        if len(roles) == 2:
            gap = 108.0 if pose == "hug" else (245.0 if pose == "apart" else 155.0)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                _draw_ancient_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"])
        else:
            _draw_ancient_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"])

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "ancient", r_sc, has_people=bool(roles and frame != "still"))

    return S.finish_svg_card(doc, info, "ancient", pal["near"], (223, 216, 206), pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, seed, has_seal=True)
