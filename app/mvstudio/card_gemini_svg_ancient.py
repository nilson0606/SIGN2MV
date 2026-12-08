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
from . import card_gemini_svg_worlds as SW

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


def _draw_ancient_pavilion(doc: S.SVGDoc, cx: float, base_y: float, sc: float, near: Tuple[int, int, int], acc: Tuple[int, int, int], glow: Tuple[int, int, int]) -> None:
    doc.add(f'<g transform="translate({cx:.1f},{base_y:.1f}) scale({sc:.2f})">')
    doc.add(f'<rect x="-78" y="-12" width="156" height="18" rx="3" fill="{S.hx(near)}"/>')
    for px in (-54, -18, 18, 54):
        doc.add(f'<rect x="{px - 4}" y="-96" width="8" height="86" fill="{S.hx(acc)}"/>')
    doc.add(f'<path d="M-98,-92 Q-48,-102 0,-138 Q48,-102 98,-92 Q54,-82 0,-84 Q-54,-82 -98,-92 Z" fill="{S.hx(near)}"/>')
    doc.add(f'<path d="M-66,-126 Q-30,-134 0,-166 Q30,-134 66,-126 Z" fill="{S.hx(near)}"/>')
    doc.glow(0, -68, 38, glow, 0.72)
    doc.add(f'<circle cx="0" cy="-68" r="8" fill="#ffe18c"/>')
    doc.add('</g>')


def _draw_ancient_scene(
    doc: S.SVGDoc,
    family: str,
    sub: str,
    light: str,
    frame: str,
    pal: Dict[str, Any],
    r: random.Random,
    v: int = 0,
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
        ox, oy = (1435.0 if v != 1 else 485.0), 250.0 + (v - 1) * 18
        orb_xy = (ox, oy)
        orb_r = 58.0
        doc.glow(ox, oy, 280, glow, 0.85, core=(255, 252, 240))
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="58" fill="#fffdf3" opacity="0.96"/>')

    # Soft cloud wisps
    doc.add('<g opacity="0.40" filter="url(#b_md)">')
    doc.add(f'<path d="M{380 + v * 65},248 C510,222 650,226 770,246 C845,258 935,238 1025,254 C945,274 815,280 700,272 C585,284 465,270 {380 + v * 65},248 Z" fill="#e5d9d2"/>')
    doc.add(f'<path d="M{1125 - v * 45},318 C1245,294 1410,298 1565,316 C1645,324 1715,310 1775,324 C1685,340 1530,344 1380,334 C1260,340 1185,333 {1125 - v * 45},318 Z" fill="#efe3da"/>')
    doc.add('</g>')

    if family == "indoor":
        wall = S.mix(mid, pal["ivory"], 0.28)
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
        sky_g = doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])
        if sub == "library":
            doc.add(f'<circle cx="960" cy="405" r="265" fill="{sky_g}" stroke="{S.hx(near)}" stroke-width="14"/>')
            doc.add(f'<path d="M695,405 H1225 M960,140 V670" stroke="{S.hx(near)}" stroke-width="5" opacity="0.72"/>')
            for bx0 in (110, 1450):
                doc.add(f'<rect x="{bx0}" y="120" width="360" height="680" rx="8" fill="{S.hx(S.mix(near, acc, 0.16))}" stroke="{S.hx(near)}" stroke-width="6"/>')
                for sy in range(240, 740, 125):
                    doc.add(f'<line x1="{bx0 + 16}" y1="{sy}" x2="{bx0 + 344}" y2="{sy}" stroke="{S.hx(acc)}" stroke-width="4"/>')
                    for kx in range(bx0 + 36, bx0 + 320, 48):
                        doc.add(f'<rect x="{kx}" y="{sy - 44}" width="32" height="36" rx="4" fill="{S.hx(pal["jade"])}" opacity="0.82"/>')
        elif sub == "train":
            # Painted riverboat cabin (畫舫船艙) overlooking water lantern glow
            doc.add(f'<rect x="200" y="135" width="1520" height="545" rx="22" fill="{sky_g}" stroke="{S.hx(near)}" stroke-width="14"/>')
            doc.add(f'<path d="M210,165 Q480,310 210,480 M1710,165 Q1440,310 1710,480" fill="{S.hx(acc)}" opacity="0.72"/>')
            doc.add(f'<rect x="200" y="545" width="1520" height="135" fill="{S.hx(water)}" opacity="0.88"/>')
        elif sub == "cafe":
            # Open silk-draped waterside tea pavilion (臨水茶軒)
            doc.add(f'<rect x="180" y="90" width="1560" height="690" fill="{sky_g}"/>')
            for px in (240, 620, 1300, 1680):
                doc.add(f'<rect x="{px - 10}" y="80" width="20" height="740" fill="{S.hx(acc)}"/>')
            doc.add(f'<line x1="160" y1="680" x2="1760" y2="680" stroke="{S.hx(near)}" stroke-width="8"/>')
        elif v == 1:
            # Asymmetric left moon window + hanging landscape scroll right
            doc.add(f'<circle cx="670" cy="405" r="285" fill="{sky_g}" stroke="{S.hx(near)}" stroke-width="14"/>')
            doc.add(f'<path d="M385,405 H955 M670,120 V690" stroke="{S.hx(near)}" stroke-width="6" opacity="0.72"/>')
            doc.add(f'<rect x="1290" y="190" width="240" height="440" fill="{S.hx(pal["ivory"])}" stroke="{S.hx(near)}" stroke-width="6"/>')
            doc.add(f'<path d="M1410,235 Q1445,350 1390,565" fill="none" stroke="{S.hx(near)}" stroke-width="4" opacity="0.7"/>')
        elif v == 2:
            # Twin octagonal Xuan-chuang (花窗) flanking painted screen
            for cx0 in (480, 1440):
                doc.add(f'<polygon points="{cx0-180},260 {cx0-85},150 {cx0+85},150 {cx0+180},260 {cx0+180},520 {cx0+85},630 {cx0-85},630 {cx0-180},520" fill="{sky_g}" stroke="{S.hx(near)}" stroke-width="12"/>')
                doc.add(f'<path d="M{cx0-180},390 H{cx0+180} M{cx0},150 V630" stroke="{S.hx(near)}" stroke-width="5" opacity="0.7"/>')
            doc.add(f'<rect x="760" y="180" width="400" height="520" rx="12" fill="{S.hx(pal["ivory"])}" stroke="{S.hx(acc)}" stroke-width="8" opacity="0.88"/>')
        else:
            doc.add(f'<circle cx="960" cy="410" r="310" fill="{sky_g}" stroke="{S.hx(near)}" stroke-width="14"/>')
            doc.add(f'<path d="M650,410 H1270 M960,100 V720" stroke="{S.hx(near)}" stroke-width="6" opacity="0.72"/>')
        doc.glow(380, 265, 85, glow, 0.72)
        doc.add(f'<line x1="380" y1="0" x2="380" y2="235" stroke="{S.hx(near)}" stroke-width="3.5"/>')
        doc.add(f'<ellipse cx="380" cy="260" rx="20" ry="26" fill="{S.hx(acc)}" stroke="{S.hx(near)}" stroke-width="2"/>')
        # Indoor tea table with porcelain teapot & celadon incense burner on sill
        doc.add(f'<rect x="1320" y="688" width="220" height="14" rx="3" fill="{S.hx(near)}"/>')
        doc.add(f'<ellipse cx="1410" cy="672" rx="22" ry="15" fill="{S.hx(pal["jade"])}"/><circle cx="1410" cy="656" r="6" fill="{S.hx(pal["ivory"])}"/>')
        doc.add(f'<ellipse cx="1475" cy="679" rx="11" ry="8" fill="{S.hx(pal["ivory"])}"/>')
        doc.add(f'<rect x="0" y="{ground - 25:.1f}" width="{W}" height="{H - ground + 25:.1f}" fill="{S.hx(near)}"/>')
        return ground, orb_xy, orb_r

    # Ink-wash layered karst mountains (flipped dynamically for variety)
    far_g = doc.lin_grad([(0.0, far, 0.90), (0.72, S.mix(far, glow, 0.25), 0.52), (1.0, (205, 202, 198), 0.04)])
    mid_g = doc.lin_grad([(0.0, mid, 0.96), (0.78, S.mix(mid, far, 0.4), 0.72), (1.0, (168, 182, 188), 0.14)])
    flip_tf = f' transform="translate({W},0) scale(-1,1)"' if (v % 2 == 1) else ''
    doc.add(f'<g{flip_tf}>')
    doc.add(f'<path d="M-20,680 C160,540 270,395 385,385 C480,378 545,465 655,442 C785,418 890,515 1020,540 C1180,570 1320,370 1475,375 C1610,380 1730,520 1950,488 L1950,740 L-20,740 Z" fill="{far_g}"/>')
    doc.add('<ellipse cx="960" cy="600" rx="1150" ry="70" fill="#d8d6d4" opacity="0.28" filter="url(#b_lg)"/>')
    doc.add(f'<path d="M-20,730 C130,620 245,512 355,522 C460,532 550,618 695,622 C840,626 1020,568 1190,592 C1370,616 1540,508 1715,492 C1820,482 1880,528 1950,552 L1950,760 L-20,760 Z" fill="{mid_g}"/>')
    doc.add('</g>')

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
        if sub == "waterfall":
            wf_g = doc.lin_grad([(0.0, (245, 248, 252), 0.88), (1.0, glow, 0.35)])
            wfx = 440 if (orb_xy and orb_xy[0] > 960) else 1380
            doc.add(f'<rect x="{wfx}" y="475" width="115" height="245" rx="18" fill="{wf_g}"/>')
            doc.add(f'<ellipse cx="{wfx + 58}" cy="705" rx="170" ry="26" fill="#fffaf4" opacity="0.45" filter="url(#b_sm)"/>')
        elif sub == "coast":
            # Cliff pavilion & Chinese junk sail silhouettes on misty sea
            px = 290.0 if (orb_xy and orb_xy[0] > 960) else 1630.0
            _draw_ancient_pavilion(doc, px, 640, 1.05, near, acc, glow)
            for sx in (680, 1340):
                doc.add(f'<path d="M{sx - 45},712 L{sx + 48},712 L{sx + 32},726 L{sx - 30},726 Z" fill="{S.hx(near)}"/>')
                doc.add(f'<path d="M{sx - 8},710 L{sx - 8},620 L{sx + 34},648 L{sx + 28},708 Z" fill="{S.hx(mid)}"/>')
        elif sub == "river":
            # Waterside pavilion + drifting lotus leaves & river lanterns
            px = 275.0 if (orb_xy and orb_xy[0] > 960) else 1645.0
            _draw_ancient_pavilion(doc, px, 706, 1.15, near, acc, glow)
            for lx, ly in ((520, 775), (625, 800), (1320, 782), (1440, 805)):
                doc.add(f'<ellipse cx="{lx}" cy="{ly}" rx="38" ry="11" fill="{S.hx(pal["jade"])}" opacity="0.88"/>')
                doc.add(f'<circle cx="{lx + 12}" cy="{ly - 6}" r="7" fill="#f5a2ad"/>')
        else:
            # "bridge" or boardwalk: stone arch bridge + bridge lantern + sampan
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
            lx, ly = 640, 684
            doc.add(f'<path d="M{lx},{ly + 55} L{lx},{ly - 24} Q{lx},{ly - 38} {lx + 18},{ly - 38}" fill="none" stroke="#2c2930" stroke-width="4.2"/>')
            doc.glow(lx + 18, ly - 14, 115, glow, 0.8)
            doc.add(f'<rect x="{lx + 9}" y="{ly - 26}" width="18" height="24" rx="5" fill="#ffcf6e" stroke="#69341d" stroke-width="1.8"/>')
        # Sampan on river + floating lotus lanterns
        sx, sy = 1485, 784
        doc.add(f'<path d="M{sx - 105},{sy - 4} C{sx - 60},{sy + 18} {sx + 75},{sy + 18} {sx + 125},{sy - 10} L{sx + 95},{sy + 2} L{sx - 82},{sy + 2} Z" fill="#1b2432"/>')
        doc.add(f'<path d="M{sx - 32},{sy} C{sx - 28},{sy - 34} {sx + 34},{sy - 34} {sx + 38},{sy} Z" fill="#2c384a"/>')
        doc.glow(sx - 88, sy - 14, 52, glow, 0.8)
        doc.add(f'<circle cx="{sx - 88}" cy="{sy - 14}" r="4.5" fill="#ffe290"/>')
        for fx, fy in ((680, 816), (1245, 812), (1665, 825)):
            doc.glow(fx, fy - 6, 62, glow, 0.65)
            doc.add(f'<path d="M{fx - 12},{fy} Q{fx - 6},{fy - 11} {fx},{fy - 1} Q{fx + 6},{fy - 11} {fx + 12},{fy} Z" fill="#f7969e"/>')
            doc.add(f'<circle cx="{fx}" cy="{fy - 5}" r="4" fill="#fff0b8"/>')
    elif family == "urban":
        if sub == "lantern_street":
            # Jiangnan horse-head walls (馬頭牆) & hanging red palace lanterns
            wall_w = S.hx(S.mix(pal["ivory"], mid, 0.14))
            for bx, bw, bh in ((40, 195, 225), (225, 220, 285), (435, 175, 195), (1290, 185, 240), (1465, 235, 290), (1690, 200, 215)):
                ty = 860 - bh
                doc.add(f'<rect x="{bx}" y="{ty}" width="{bw}" height="{bh}" fill="{wall_w}" stroke="{S.hx(mid)}" stroke-width="2.5"/>')
                doc.add(f'<polygon points="{bx - 14},{ty + 4} {bx + bw * 0.5},{ty - 42} {bx + bw + 14},{ty + 4}" fill="{S.hx(near)}"/>')
                doc.glow(bx + bw * 0.5, ty + 78, 42, glow, 0.55)
                doc.add(f'<rect x="{bx + bw * 0.34}" y="{ty + 54}" width="{bw * 0.32}" height="48" rx="4" fill="{S.hx(glow)}" opacity="0.88"/>')
            for lx in (350, 620, 1300, 1570):
                ly = 215 + abs(lx - 960) * 0.08
                doc.add(f'<line x1="{lx}" y1="120" x2="{lx}" y2="{ly}" stroke="{S.hx(near)}" stroke-width="2.5"/>')
                doc.glow(lx, ly + 22, 54, acc, 0.78)
                doc.add(f'<ellipse cx="{lx}" cy="{ly + 22}" rx="17" ry="22" fill="{S.hx(acc)}" stroke="{S.hx(near)}" stroke-width="2"/>')
        else:
            # Grand Pavilion / Ten-mile ancient road post pavilion
            _draw_ancient_pavilion(doc, 360 if (orb_xy and orb_xy[0] > 960) else 1560, 825, 1.38, near, acc, glow)
            doc.add(f'<path d="M-20,760 Q480,715 960,745 Q1440,775 1940,730 L1940,{H} L-20,{H} Z" fill="{S.hx(mid)}" opacity="0.82"/>')
    elif family == "mountain":
        if sub == "desert":
            doc.add(f'<path d="M-20,860 Q420,565 920,665 T1940,585 L1940,860 Z" fill="{S.hx(S.mix(far, glow, 0.25))}"/>')
            doc.add(f'<path d="M-20,875 Q600,665 1180,725 T1940,670 L1940,880 Z" fill="{S.hx(mid)}"/>')
            # Lone frontier beacon tower (大漠烽火台)
            doc.add(f'<polygon points="335,705 352,585 418,585 435,705" fill="{S.hx(near)}"/>')
        elif sub == "aurora":
            doc.add(f'<path d="M-20,255 C340,145 720,305 1120,185 C1440,95 1720,235 1960,155 L1960,265 C1680,335 1380,210 1080,295 C720,390 320,250 -20,340 Z" fill="{S.hx(pal["jade"])}" opacity="0.34" filter="url(#b_md)"/>')
            _draw_ancient_pavilion(doc, 355 if (orb_xy and orb_xy[0] > 960) else 1565, 650, 0.95, near, acc, glow)
        elif sub == "terraces":
            for ty, amp in ((645, 22), (700, 28), (755, 32)):
                doc.add(f'<path d="M-20,{ty + 14} Q480,{ty - amp} 960,{ty} Q1440,{ty + amp} 1940,{ty - 12} L1940,870 L-20,870 Z" fill="{S.hx(S.mix(mid, glow, 0.18))}" stroke="{S.hx(near)}" stroke-width="2" opacity="0.86"/>')
        else:
            # Pine cliff ridge, ancient pavilion & flying cranes
            doc.add(f'<line x1="1580" y1="845" x2="1440" y2="545" stroke="{S.hx(near)}" stroke-width="11"/>')
            for dx, dy, rx in ((-65, -15, 74), (25, -42, 84), (88, -10, 64)):
                doc.add(f'<ellipse cx="{1440 + dx}" cy="{545 + dy}" rx="{rx}" ry="24" fill="{S.hx(mid)}"/>')
            _draw_ancient_pavilion(doc, 330, 675, 0.96, near, acc, glow)
            for cx_cr, cy_cr in ((760, 245), (845, 215), (925, 258)):
                doc.add(f'<path d="M{cx_cr - 26},{cy_cr + 6} Q{cx_cr - 10},{cy_cr - 12} {cx_cr},{cy_cr} Q{cx_cr + 10},{cy_cr - 12} {cx_cr + 26},{cy_cr + 6}" fill="none" stroke="{S.hx(near)}" stroke-width="2.6" opacity="0.72" stroke-linecap="round"/>')
    elif family == "garden" and sub == "bamboo":
        for bx in (135, 215, 295, 1615, 1705, 1795):
            lean = r.uniform(-24, 24)
            doc.add(f'<line x1="{bx}" y1="0" x2="{bx + lean:.1f}" y2="{ground + 20:.1f}" stroke="{S.hx(mid)}" stroke-width="{r.uniform(10, 16):.1f}" opacity="0.82"/>')
            for ny_b in (220, 410, 600):
                tx_b = bx + lean * (1.0 - ny_b / ground)
                doc.add(f'<line x1="{tx_b - 9:.1f}" y1="{ny_b}" x2="{tx_b + 9:.1f}" y2="{ny_b}" stroke="{S.hx(near)}" stroke-width="2.6" opacity="0.75"/>')
                doc.add(f'<ellipse cx="{tx_b + 22:.1f}" cy="{ny_b - 10}" rx="18" ry="5" transform="rotate(-18 {tx_b + 22:.1f} {ny_b - 10})" fill="{S.hx(pal["jade"])}" opacity="0.85"/>')
    elif family == "garden" and sub == "blossom":
        for side in (-1, 1):
            x0 = 0.0 if side < 0 else float(W)
            dx = 1.0 if side < 0 else -1.0
            doc.add(f'<path d="M{x0},260 Q{x0 + dx * 220},205 {x0 + dx * 430},245" fill="none" stroke="{S.hx(near)}" stroke-width="11"/>')
            for px, py in ((x0 + dx * 180, 200), (x0 + dx * 310, 220), (x0 + dx * 410, 242)):
                for _ in range(6):
                    doc.add(f'<ellipse cx="{px + r.uniform(-45, 45):.1f}" cy="{py + r.uniform(-32, 32):.1f}" rx="{r.uniform(11, 18):.1f}" ry="{r.uniform(10, 16):.1f}" fill="#f7a8be" opacity="0.88"/>')
    elif family == "garden" and sub == "autumn":
        for tx, col in ((220, acc), (400, glow), (1520, glow), (1700, acc)):
            doc.add(f'<line x1="{tx}" y1="855" x2="{tx}" y2="480" stroke="{S.hx(near)}" stroke-width="11"/>')
            for dx, dy, rad in ((0, 0, 90), (-58, 28, 65), (60, 24, 68)):
                doc.add(f'<ellipse cx="{tx + dx}" cy="{480 + dy}" rx="{rad}" ry="{rad * 0.72:.1f}" fill="{S.hx(col)}" opacity="0.86"/>')
    elif family == "garden":
        # Suzhou white courtyard Moon Gate wall (園林月洞門) + stone lantern & bamboo
        gx = 420 if (orb_xy and orb_xy[0] > 960) else 1500
        doc.add(f'<rect x="{gx - 205}" y="565" width="410" height="290" fill="{S.hx(pal["ivory"])}" stroke="{S.hx(mid)}" stroke-width="3" opacity="0.92"/>')
        doc.add(f'<polygon points="{gx - 225},565 {gx + 225},565 {gx + 205},538 {gx - 205},538" fill="{S.hx(near)}"/>')
        doc.add(f'<circle cx="{gx}" cy="710" r="108" fill="{S.hx(S.mix(far, pal["ivory"], 0.35))}" stroke="{S.hx(near)}" stroke-width="5"/>')
        lx_s = 1520 if gx < 960 else 400
        doc.add(f'<rect x="{lx_s - 12}" y="730" width="24" height="120" fill="{S.hx(near)}"/>')
        doc.glow(lx_s, 706, 56, glow, 0.74)
        doc.add(f'<rect x="{lx_s - 18}" y="688" width="36" height="40" rx="4" fill="{S.hx(glow)}"/>')
        doc.add(f'<polygon points="{lx_s - 34},688 {lx_s},658 {lx_s + 34},688" fill="{S.hx(near)}"/>')
    elif family == "snow":
        if sub == "town":
            # Crimson palace walls draped in white snow (雪落紅牆) + palace lantern
            doc.add(f'<rect x="0" y="610" width="560" height="260" fill="{S.hx(acc)}" opacity="0.88"/>')
            doc.add(f'<rect x="1360" y="595" width="560" height="275" fill="{S.hx(acc)}" opacity="0.88"/>')
            doc.add('<rect x="-15" y="582" width="590" height="28" rx="10" fill="#f7f9ff" opacity="0.94"/>')
            doc.add('<rect x="1345" y="568" width="590" height="28" rx="10" fill="#f7f9ff" opacity="0.94"/>')
            doc.glow(490, 665, 58, glow, 0.72)
            doc.add(f'<ellipse cx="490" cy="665" rx="16" ry="22" fill="{S.hx(glow)}"/>')
        else:
            doc.add(f'<rect x="0" y="720" width="{W}" height="360" fill="#dbe3ec" opacity="0.82"/>')
            doc.add(f'<path d="M180,855 L260,575 L340,855 Z M1580,855 L1665,555 L1750,855 Z" fill="{S.hx(mid)}"/>')
    else:
        doc.add(f'<path d="M-20,760 Q480,715 960,745 Q1440,775 1940,730 L1940,{H} L-20,{H} Z" fill="{S.hx(mid)}" opacity="0.85"/>')

    # Foreground dark stone terrace
    bank_g = doc.lin_grad([(0.0, near, 1.0), (1.0, S.mix(near, (8, 10, 16), 0.55), 1.0)])
    doc.add(f'<path d="M-10,875 Q480,842 960,848 Q1440,854 1930,878 L1930,{H + 10} L-10,{H + 10} Z" fill="{bank_g}"/>')
    if family in ("water", "garden") and sub != "bamboo":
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
    lean_dir: int = 0,
    is_close: bool = False,
) -> None:
    scale_role = {"child": 0.68, "father": 1.06, "mother": 0.96, "grandma": 0.90, "grandpa": 0.93}.get(role, 1.0)
    h *= scale_role
    r = h * 0.086
    sit_shift = h * 0.18 if pose == "sit" else (-h * 0.07 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift
    lean_x = lean_dir * (r * (0.44 if pose == "hug" else (0.28 if pose == "lean" else 0.0)))
    torso_top = fy - h * 0.72
    head_cx = cx + lean_x
    head_cy = torso_top - r * 1.48

    is_fem = role in ("girl", "mother", "grandma")
    robe_pool = (pal["ivory"], S.mix(pal["ivory"], pal["acc"], 0.16), S.mix(pal["ivory"], pal["jade"], 0.18)) if is_fem else (pal["jade"], pal["ivory"], S.mix(pal["mid"], pal["jade"], 0.5))
    robe_col = robe_pool[seed % len(robe_pool)]
    sash_col = S.mix(pal["jade"], (22, 42, 48), 0.52) if seed % 2 == 0 else S.mix(pal["acc"], (72, 24, 24), 0.35)
    hair_col = (25, 29, 43) if role not in ("grandma", "grandpa") else (196, 200, 212)
    skin_top, skin_bot = (255, 232, 216), (240, 200, 176)
    if sil:
        robe_col = sash_col = hair_col = skin_top = skin_bot = pal["near"]

    robe_g = doc.lin_grad([(0.0, robe_col, 1.0), (1.0, S.mix(robe_col, (28, 40, 44), 0.36), 1.0)], 0, 0, 0.35, 1)

    doc.add("<g>")
    # 1. Oil-paper umbrella (behind head & hair) when rain or prop == 'umbrella'
    if (pose == "umbrella" or prop == "umbrella") and not sil:
        uh = head_cx + (-r * 0.35 if not is_fem else r * 0.55)
        uy = head_cy - r * 2.55
        umb_col = pal["acc"] if not is_fem else S.mix(pal["acc"], (238, 128, 62), 0.4)
        ug = doc.rad_grad([(0.0, S.mix(umb_col, (255, 160, 120), 0.35), 1.0), (1.0, S.mix(umb_col, (60, 12, 12), 0.45), 1.0)], 0.42, 0.32, 0.72)
        doc.add(f'<line x1="{uh:.1f}" y1="{torso_top + r*1.6:.1f}" x2="{uh:.1f}" y2="{uy - r*1.2:.1f}" stroke="#5e3a28" stroke-width="{max(2.6, r*0.18):.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{uh - r*4.6:.1f},{uy:.1f} Q{uh:.1f},{uy - r*1.1:.1f} {uh + r*4.6:.1f},{uy:.1f} Q{uh:.1f},{uy + r*0.55:.1f} {uh - r*4.6:.1f},{uy:.1f} Z" fill="#541714" opacity="0.88"/>')
        doc.add(f'<path d="M{uh - r*4.75:.1f},{uy:.1f} C{uh - r*3.5:.1f},{uy - r*2.6:.1f} {uh + r*3.5:.1f},{uy - r*2.6:.1f} {uh + r*4.75:.1f},{uy:.1f} Q{uh:.1f},{uy - r*0.4:.1f} {uh - r*4.75:.1f},{uy:.1f} Z" fill="{ug}"/>')
        doc.add(f'<path d="M{uh - r*4.75:.1f},{uy:.1f} Q{uh:.1f},{uy - r*0.4:.1f} {uh + r*4.75:.1f},{uy:.1f}" fill="none" stroke="#ecd090" stroke-width="2.6" opacity="0.85"/>')

    # 2. Back cascading hair behind Hanfu shoulders
    hair_bot = head_cy + (r * 4.2 if is_fem else r * 1.9)
    doc.add(f'<path d="M{head_cx - r*1.05:.1f},{head_cy - r*0.35:.1f} C{head_cx - r*1.22:.1f},{head_cy + r*0.8:.1f} {head_cx - r*1.25:.1f},{hair_bot - r*0.8:.1f} {head_cx - r*1.0:.1f},{hair_bot:.1f} L{head_cx + r*1.0:.1f},{hair_bot:.1f} C{head_cx + r*1.25:.1f},{hair_bot - r*0.8:.1f} {head_cx + r*1.22:.1f},{head_cy + r*0.8:.1f} {head_cx + r*1.05:.1f},{head_cy - r*0.35:.1f} Z" fill="{S.hx(hair_col)}"/>')

    # 3. Layered Hanfu robe + draped sleeves + waist sash + flowing silk ribbons
    doc.add(f'<path d="M{head_cx - r*0.6:.1f},{torso_top:.1f} C{head_cx - r*1.25:.1f},{torso_top + r*0.08:.1f} {head_cx - r*1.75:.1f},{torso_top + r*0.5:.1f} {head_cx - r*1.95:.1f},{torso_top + r*1.6:.1f} C{cx - r*2.35:.1f},{fy - h*0.18:.1f} {cx - r*2.42:.1f},{fy - h*0.04:.1f} {cx - r*2.25:.1f},{fy:.1f} L{cx + r*2.25:.1f},{fy:.1f} C{cx + r*2.35:.1f},{fy - h*0.08:.1f} {cx + r*2.15:.1f},{torso_top + r*2.4:.1f} {head_cx + r*1.72:.1f},{torso_top + r*0.65:.1f} C{head_cx + r*1.4:.1f},{torso_top + r*0.15:.1f} {head_cx + r*0.85:.1f},{torso_top:.1f} {head_cx + r*0.55:.1f},{torso_top:.1f} Z" fill="{robe_g}"/>')
    if is_fem and not sil:
        doc.add(f'<path d="M{head_cx + r*1.05:.1f},{torso_top + r*0.8:.1f} C{head_cx + r*2.65:.1f},{torso_top + r*1.8:.1f} {head_cx + r*2.95:.1f},{torso_top + r*4.2:.1f} {cx + r*2.3:.1f},{fy - h*0.08:.1f} C{head_cx + r*2.65:.1f},{torso_top + r*4.8:.1f} {head_cx + r*2.15:.1f},{torso_top + r*2.6:.1f} {head_cx + r*0.85:.1f},{torso_top + r*1.5:.1f} Z" fill="{S.hx(pal["jade"])}" opacity="0.54"/>')
    sy = torso_top + h * 0.20
    doc.add(f'<path d="M{cx - r*1.25:.1f},{sy:.1f} Q{cx:.1f},{sy + r*0.4:.1f} {cx + r*1.20:.1f},{sy:.1f} L{cx + r*1.25:.1f},{sy + r*0.52:.1f} Q{cx:.1f},{sy + r*0.92:.1f} {cx - r*1.30:.1f},{sy + r*0.52:.1f} Z" fill="{S.hx(sash_col)}"/>')
    doc.add(f'<path d="M{cx - r*0.45:.1f},{sy + r*0.52:.1f} C{cx - r*0.65:.1f},{fy - h*0.18:.1f} {cx - r*0.95:.1f},{fy - h*0.05:.1f} {cx - r*1.15:.1f},{fy:.1f} L{cx - r*0.62:.1f},{fy:.1f} C{cx - r*0.45:.1f},{fy - h*0.08:.1f} {cx - r*0.25:.1f},{fy - h*0.18:.1f} {cx - r*0.12:.1f},{sy + r*0.52:.1f} Z" fill="{S.hx(sash_col)}"/>')
    if not sil:
        doc.add(f'<circle cx="{cx + r*0.35:.1f}" cy="{sy + r*0.72:.1f}" r="{r*0.20:.1f}" fill="{S.hx(pal["jade"])}" stroke="{S.hx(pal["glow"])}" stroke-width="1.4"/>')

    # Expressive Hanfu sleeves & hands for all poses
    slv_w = max(9.0, r * 0.72)
    def _sleeve_arm(sx0, sy0, ex, ey, hx_p, hy_p):
        doc.add(f'<path d="M{sx0:.1f},{sy0:.1f} Q{ex:.1f},{ey:.1f} {hx_p:.1f},{hy_p:.1f}" fill="none" stroke="{robe_g}" stroke-width="{slv_w:.1f}" stroke-linecap="round"/>')
        doc.add(f'<circle cx="{hx_p:.1f}" cy="{hy_p:.1f}" r="{r*0.24:.1f}" fill="{S.hx(skin_top)}"/>')

    if prop in ("coffee", "tea") and not sil and not back:
        S.draw_held_coffee_cup(doc, head_cx + (r * 0.9 if is_fem else -r * 0.9), torso_top + r * 2.2)
    elif pose in ("dance", "jump") and not is_close:
        _sleeve_arm(head_cx - r * 1.2, torso_top + r * 0.8, head_cx - r * 2.3, torso_top - r * 0.2, head_cx - r * 2.6, torso_top - r * 1.3)
        _sleeve_arm(head_cx + r * 1.2, torso_top + r * 0.8, head_cx + r * 2.3, torso_top - r * 0.2, head_cx + r * 2.6, torso_top - r * 1.3)
    elif pose == "wave" and not is_close:
        _sleeve_arm(head_cx + r * 1.2, torso_top + r * 0.8, head_cx + r * 2.2, torso_top - r * 0.1, head_cx + r * 2.0, torso_top - r * 1.3)
    elif pose == "hug" and lean_dir != 0:
        _sleeve_arm(head_cx + lean_dir * r * 1.1, torso_top + r * 0.9, cx + lean_dir * r * 2.1, torso_top + r * 1.5, cx + lean_dir * r * 2.4, torso_top + r * 1.2)
    elif pose == "hands" and lean_dir != 0:
        _sleeve_arm(head_cx + lean_dir * r * 1.1, torso_top + r * 1.0, cx + lean_dir * r * 1.55, torso_top + r * 2.1, cx + lean_dir * r * 1.65, torso_top + r * 3.0)
    elif pose == "pray" and not is_close:
        _sleeve_arm(head_cx - r * 1.1, torso_top + r * 0.9, cx - r * 1.3, torso_top + r * 1.9, cx - r * 0.15, torso_top + r * 1.65)
        _sleeve_arm(head_cx + r * 1.1, torso_top + r * 0.9, cx + r * 1.3, torso_top + r * 1.9, cx + r * 0.15, torso_top + r * 1.65)
    elif pose == "give":
        _sleeve_arm(head_cx + r * 1.1, torso_top + r * 0.9, cx + r * 2.0, torso_top + r * 1.7, cx + r * 2.4, torso_top + r * 2.0)

    # 4. Seamless neck + crossed Hanfu collar (jiaoling)
    doc.add(f'<path d="M{head_cx - r*0.30:.1f},{head_cy + r*0.60:.1f} L{head_cx + r*0.30:.1f},{head_cy + r*0.60:.1f} L{head_cx + r*0.38:.1f},{torso_top + r*1.4:.1f} L{head_cx - r*0.38:.1f},{torso_top + r*1.4:.1f} Z" fill="{S.hx(skin_bot)}"/>')
    doc.add(f'<path d="M{head_cx - r*0.75:.1f},{torso_top:.1f} L{head_cx + r*0.1:.1f},{torso_top + r*1.65:.1f} L{head_cx + r*0.85:.1f},{torso_top:.1f}" fill="none" stroke="{S.hx(sash_col)}" stroke-width="4.2" stroke-linejoin="round"/>')

    # 5. Topknot + jade/gold hairpin + expressive face
    doc.add(f'<circle cx="{head_cx:.1f}" cy="{head_cy - r*1.45:.1f}" r="{r*0.46:.1f}" fill="{S.hx(hair_col)}"/>')
    if not sil:
        doc.add(f'<line x1="{head_cx - r*0.75:.1f}" y1="{head_cy - r*1.40:.1f}" x2="{head_cx + r*0.85:.1f}" y2="{head_cy - r*1.25:.1f}" stroke="#ebd088" stroke-width="{max(2.0, r*0.10):.1f}" stroke-linecap="round"/>')
        if is_fem:
            doc.add(f'<circle cx="{head_cx + r*0.48:.1f}" cy="{head_cy - r*1.20:.1f}" r="{r*0.18:.1f}" fill="{S.hx(pal["acc"])}"/>')

    if back or sil:
        doc.add(f'<circle cx="{head_cx:.1f}" cy="{head_cy:.1f}" r="{r:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, head_cx, head_cy, r, face, skin_top, skin_bot, style="ancient", iris_col=(34, 41, 61))
        doc.add(
            f'<path d="M{head_cx - r*1.04:.1f},{head_cy - r*0.06:.1f} '
            f'C{head_cx - r*1.12:.1f},{head_cy - r*1.18:.1f} {head_cx - r*0.42:.1f},{head_cy - r*1.48:.1f} {head_cx:.1f},{head_cy - r*1.48:.1f} '
            f'C{head_cx + r*0.48:.1f},{head_cy - r*1.48:.1f} {head_cx + r*1.12:.1f},{head_cy - r*1.18:.1f} {head_cx + r*1.04:.1f},{head_cy - r*0.06:.1f} '
            f'C{head_cx + r*0.80:.1f},{head_cy - r*0.46:.1f} {head_cx + r*0.42:.1f},{head_cy - r*0.48:.1f} {head_cx + r*0.10:.1f},{head_cy - r*0.16:.1f} '
            f'C{head_cx - r*0.24:.1f},{head_cy - r*0.56:.1f} {head_cx - r*0.68:.1f},{head_cy - r*0.44:.1f} {head_cx - r*0.88:.1f},{head_cy - r*0.06:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        doc.add(f'<path d="M{head_cx + r*0.76:.1f},{head_cy - r*0.16:.1f} C{head_cx + r*1.05:.1f},{head_cy + r*0.65:.1f} {head_cx + r*1.05:.1f},{head_cy + r*1.75:.1f} {head_cx + r*0.86:.1f},{head_cy + r*2.45:.1f} C{head_cx + r*0.65:.1f},{head_cy + r*1.65:.1f} {head_cx + r*0.65:.1f},{head_cy + r*0.65:.1f} {head_cx + r*0.65:.1f},{head_cy + r*0.08:.1f} Z" fill="{S.hx(hair_col)}"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("svg_anc", spec, seed, info["n"] + int(look or 0) * 13)
    light = info["light"] if info["light"] in ANC_PAL else "dusk"
    bp = ANC_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, h_seed)

    def t(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return S.shift(c, hue_deg * 0.7, sat_mul)

    pal = {
        "sky": [(o, t(c)) for o, c in bp["sky"]],
        "glow": t(bp["glow"]), "far": t(bp["far"]), "mid": t(bp["mid"]),
        "near": t(bp["near"]), "acc": t(bp["acc"]), "water": t(bp["water"]),
        "jade": t(bp["jade"]), "ivory": bp["ivory"],
    }

    r_sc = random.Random(h_seed)
    doc = S.SVGDoc(h_seed)
    doc.sky_rect(pal["sky"], 0.0, 0.0, 0.18, 1.0)

    family, sub = G.classify_scene(info, h_seed, look=look)
    frame = str(info["frame"] or "mid").lower()
    if frame == "window" and family == "indoor":
        frame = "mid"
    pos = info["pos"]
    ref_x = 960.0 if pos == "c" else (580.0 if pos == "l" else 1340.0)

    if frame == "hands":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.58"/>')
        S.draw_vector_hands_closeup(doc, "ancient", pal["jade"], pal["ivory"], pal["acc"], pal["glow"], (255, 230, 214), (240, 200, 176), info["prop"])
        return S.finish_svg_card(doc, info, "ancient", pal["near"], (223, 216, 206), pal["mid"], pal["glow"], pal["acc"], ref_x, 852.0, None, 0.0, h_seed, has_seal=True)

    v = G.cycle_variant("svg_anc", spec, seed, info["n"], look, 3)
    if family == "world":
        ground, orb_xy, orb_r = SW.draw_world_svg(doc, "ancient", sub, light, frame, pal, r_sc, v)
    else:
        ground, orb_xy, orb_r = _draw_ancient_scene(doc, family, sub, light, frame, pal, r_sc, v)
        lm = info["landmark"]
        if not (family == "water" and lm == "bridge"):
            S.draw_vector_landmark(doc, lm, pos, info["view"], 680.0 if family == "water" else ground - 190.0,
                                   pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "ancient")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "ancient", r_sc)
    S.draw_ambient_enrichment(doc, "ancient", family, light, ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], r_sc, frame, info["front"])

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")

    if frame == "still":
        S.draw_still_life_stage(doc, "ancient", ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], info["prop"])
    elif roles:
        fig_h = 250.0 if frame == "far" else (630.0 if frame == "close" else 385.0)
        foot_y = ground + (280.0 if frame == "close" else (60.0 if frame == "mid" else 18.0))
        if pose == "sit" and frame not in ("close", "far"):
            bench_w = 360.0 if len(roles) == 2 else 220.0
            S.draw_sitting_bench(doc, ref_x, foot_y + fig_h * 0.18, bench_w, "ancient", pal["near"], pal["acc"], pal["glow"])
        if len(roles) == 2:
            gap = 104.0 if pose == "hug" else (245.0 if pose == "apart" else (116.0 if pose in ("hands", "lean") else 155.0))
            if pose == "hands" and not sil:
                doc.glow(ref_x, foot_y - fig_h * 0.44, 48, pal["glow"], 0.46)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                ld = (1 if idx == 0 else -1) if pose in ("hug", "hands", "lean") else 0
                _draw_ancient_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"], lean_dir=ld, is_close=(frame == "close"))
        else:
            _draw_ancient_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"], is_close=(frame == "close"))

    if frame == "over":
        S.draw_over_shoulder_foreground(doc, ref_x, pal["near"], pal["glow"])

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "ancient", r_sc, has_people=bool(roles and frame != "still"))

    return S.finish_svg_card(doc, info, "ancient", pal["near"], (223, 216, 206), pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, h_seed, has_seal=True, water_col=pal["water"])
