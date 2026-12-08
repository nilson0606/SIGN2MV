"""SVG Vector Style 3: Pastel Macaron Storybook Illustration (極簡_SVG・可愛).

Features cotton-candy cloud puffs, gentle pastel hills with tiny daisies,
dreamy twinkling fairy stars, cozy storybook cottages, and chibi-proportioned
characters with extra-large glossy eyes, berets, ribbons, and pastel umbrellas.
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

CUTE_PAL: Dict[str, Dict[str, Any]] = {
    "dawn": {
        "sky": [(0.0, (255, 206, 224)), (0.50, (255, 232, 214)), (1.0, (226, 244, 255))],
        "glow": (255, 246, 198), "far": (212, 208, 242), "mid": (170, 216, 194), "near": (118, 174, 152),
        "acc": (248, 134, 156), "water": (176, 224, 246),
    },
    "day": {
        "sky": [(0.0, (148, 214, 252)), (0.52, (206, 238, 255)), (1.0, (246, 254, 248))],
        "glow": (255, 246, 176), "far": (182, 226, 236), "mid": (152, 216, 176), "near": (104, 174, 132),
        "acc": (250, 136, 158), "water": (146, 216, 248),
    },
    "golden": {
        "sky": [(0.0, (252, 196, 168)), (0.50, (255, 224, 182)), (1.0, (255, 246, 216))],
        "glow": (255, 238, 166), "far": (228, 186, 196), "mid": (198, 202, 152), "near": (144, 148, 108),
        "acc": (244, 128, 124), "water": (224, 204, 196),
    },
    "sunset": {
        "sky": [(0.0, (194, 166, 232)), (0.48, (252, 182, 194)), (1.0, (255, 226, 192))],
        "glow": (255, 234, 184), "far": (196, 164, 212), "mid": (158, 146, 188), "near": (106, 98, 142),
        "acc": (250, 136, 152), "water": (204, 172, 214),
    },
    "dusk": {
        "sky": [(0.0, (132, 134, 202)), (0.50, (206, 168, 216)), (1.0, (252, 212, 218))],
        "glow": (255, 224, 182), "far": (162, 152, 208), "mid": (122, 120, 174), "near": (78, 78, 126),
        "acc": (248, 144, 172), "water": (146, 152, 204),
    },
    "night": {
        "sky": [(0.0, (54, 66, 124)), (0.50, (92, 102, 168)), (1.0, (148, 146, 202))],
        "glow": (255, 242, 176), "far": (88, 96, 158), "mid": (66, 76, 132), "near": (44, 52, 96),
        "acc": (248, 158, 182), "water": (68, 86, 144),
    },
    "overcast": {
        "sky": [(0.0, (186, 208, 228)), (0.55, (220, 232, 242)), (1.0, (244, 246, 248))],
        "glow": (255, 246, 216), "far": (182, 202, 216), "mid": (152, 182, 184), "near": (106, 136, 142),
        "acc": (240, 144, 158), "water": (172, 202, 222),
    },
}

CUTE_HAIR = [(126, 86, 72), (176, 128, 94), (92, 74, 96), (206, 158, 106), (78, 68, 86)]
CUTE_WEAR = [(250, 152, 172), (146, 206, 198), (172, 158, 222), (248, 198, 118), (154, 196, 236)]


def _draw_cotton_cloud(doc: S.SVGDoc, cx: float, cy: float, sc: float, col: Tuple[int, int, int]) -> None:
    c = S.hx(col)
    doc.add(f'<g opacity="0.90" transform="translate({cx:.1f},{cy:.1f}) scale({sc:.2f})">')
    for dx, dy, rad in ((-70, 12, 42), (-25, -14, 56), (34, -8, 50), (76, 14, 38), (4, 18, 48)):
        doc.add(f'<circle cx="{dx}" cy="{dy}" r="{rad}" fill="{c}"/>')
    doc.add('</g>')


def _draw_cute_cottage(doc: S.SVGDoc, cx: float, by: float, sc: float, col: Tuple[int, int, int], glow: Tuple[int, int, int]) -> None:
    doc.add(f'<g transform="translate({cx:.1f},{by:.1f}) scale({sc:.2f})">')
    doc.add(f'<rect x="-42" y="-52" width="84" height="56" rx="10" fill="#fff7ee"/>')
    doc.add(f'<path d="M-54,-48 Q0,-96 54,-48 Z" fill="{S.hx(col)}"/>')
    doc.glow(0, -24, 24, glow, 0.72)
    doc.add('<circle cx="0" cy="-24" r="11" fill="#ffe794"/>')
    doc.add('</g>')


def _draw_cute_scene(
    doc: S.SVGDoc,
    family: str,
    sub: str,
    light: str,
    frame: str,
    pal: Dict[str, Any],
    r: random.Random,
    v: int = 0,
) -> Tuple[float, Optional[Tuple[float, float]], float]:
    ground = 795.0
    far, mid, near, acc, glow, water = pal["far"], pal["mid"], pal["near"], pal["acc"], pal["glow"], pal["water"]

    orb_xy: Optional[Tuple[float, float]] = None
    orb_r = 74.0
    if frame in ("moon", "sil"):
        orb_xy = (960.0, 425.0)
        orb_r = 240.0
        doc.glow(960, 425, 420, glow, 0.90)
        doc.add(f'<circle cx="960" cy="425" r="235" fill="{S.hx(glow)}" opacity="0.95"/>')
    elif light == "night":
        ox, oy = (1480.0 if v != 1 else 440.0), 215.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 210, glow, 0.78)
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="58" fill="{S.hx(glow)}"/>')
        doc.add(f'<circle cx="{ox + 20:.1f}" cy="{oy - 12:.1f}" r="48" fill="{S.hx(pal["sky"][0][1])}"/>')
        for _ in range(34):
            sx, sy, sr = r.uniform(60, W - 60), r.uniform(40, 380), r.uniform(2, 5)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#fffbe2" opacity="0.88"/>')
    else:
        ox, oy = (1450.0 if v != 1 else 470.0), 225.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 240, glow, 0.85)
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="66" fill="{S.hx(glow)}"/>')

    if family == "indoor":
        wall = S.mix(pal["sky"][1][1], (255, 246, 236), 0.55)
        sky_g = doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
        if sub == "train":
            for wx0 in (180, 740, 1300):
                doc.add(f'<rect x="{wx0}" y="145" width="440" height="390" rx="44" fill="{sky_g}" stroke="#fffaf4" stroke-width="14"/>')
                _draw_cotton_cloud(doc, wx0 + 210, 260, 0.75, (255, 252, 248))
            doc.add('<path d="M180,95 Q960,155 1740,95" fill="none" stroke="#f79bb4" stroke-width="5" stroke-dasharray="18 14"/>')
        elif sub in ("library", "classroom"):
            doc.add(f'<rect x="640" y="105" width="640" height="525" rx="28" fill="{sky_g}" stroke="#fffaf4" stroke-width="14"/>')
            for bx0 in (120, 1440):
                doc.add(f'<rect x="{bx0}" y="110" width="360" height="650" rx="18" fill="{S.hx(S.mix(far, (255, 244, 232), 0.35))}" stroke="#fffaf4" stroke-width="8"/>')
                for sy in range(215, 700, 115):
                    doc.add(f'<line x1="{bx0 + 18}" y1="{sy}" x2="{bx0 + 342}" y2="{sy}" stroke="#fffaf4" stroke-width="7" stroke-linecap="round"/>')
                    for kx in range(bx0 + 34, bx0 + 320, 34):
                        bc = CUTE_WEAR[kx % len(CUTE_WEAR)]
                        doc.add(f'<rect x="{kx}" y="{sy - 56}" width="24" height="52" rx="6" fill="{S.hx(bc)}"/>')
        elif sub == "cafe":
            doc.add(f'<rect x="260" y="115" width="1400" height="520" rx="34" fill="{sky_g}" stroke="#fffaf4" stroke-width="16"/>')
            # Striped pastry-shop awning at top of window
            for ix, bx in enumerate(range(260, 1660, 140)):
                col = acc if ix % 2 == 0 else (255, 248, 240)
                doc.add(f'<path d="M{bx},115 L{bx + 140},115 L{bx + 140},178 A70,28 0 0,1 {bx},178 Z" fill="{S.hx(col)}"/>')
        else:
            if v == 1:
                doc.add(f'<rect x="260" y="105" width="580" height="515" rx="36" fill="{sky_g}" stroke="#fffaf4" stroke-width="14"/>')
                doc.add(f'<rect x="1080" y="105" width="580" height="515" rx="36" fill="{sky_g}" stroke="#fffaf4" stroke-width="14"/>')
            elif v == 2:
                doc.add(f'<path d="M460,640 L460,290 A500,185 0 0,1 1460,290 L1460,640 Z" fill="{sky_g}" stroke="#fffaf4" stroke-width="16"/>')
                doc.add(f'<circle cx="310" cy="560" r="68" fill="{S.hx(acc)}" opacity="0.65"/>')
                doc.add(f'<rect x="278" y="610" width="64" height="72" rx="12" fill="{S.hx(mid)}"/>')
            else:
                doc.add(f'<rect x="300" y="95" width="1320" height="545" rx="34" fill="{sky_g}" stroke="#fffaf4" stroke-width="16"/>')
                doc.add(f'<line x1="960" y1="95" x2="960" y2="640" stroke="#fffaf4" stroke-width="10"/>')
                doc.add(f'<rect x="355" y="592" width="42" height="50" rx="8" fill="#e09270"/><circle cx="376" cy="575" r="24" fill="#82c496"/>')
                doc.add(f'<circle cx="1540" cy="585" r="14" fill="{S.hx(acc)}"/><circle cx="1540" cy="585" r="5" fill="#fff4a8"/>')
            # Cute pennant garland
            doc.add(f'<path d="M320,135 Q960,210 1600,135" fill="none" stroke="{S.hx(acc)}" stroke-width="4"/>')
            for ix_p, px_p in enumerate(range(420, 1520, 180)):
                py_p = 148 + 56 * math.sin(math.pi * (px_p - 320) / 1280.0)
                doc.add(f'<polygon points="{px_p - 16},{py_p:.1f} {px_p + 16},{py_p:.1f} {px_p},{py_p + 26:.1f}" fill="{S.hx(acc if ix_p % 2 == 0 else glow)}" opacity="0.88"/>')
        doc.add(f'<rect x="0" y="{ground - 20:.1f}" width="{W}" height="{H - ground + 20:.1f}" fill="{S.hx(S.mix(mid, (238, 220, 198), 0.5))}"/>')
        return ground, orb_xy, orb_r

    for cx0, cy0, sc in ((280 + v * 45, 185, 1.15), (760 + v * 35, 130, 0.85), (1210 - v * 35, 210, 1.25), (1650 - v * 25, 160, 0.9)):
        _draw_cotton_cloud(doc, cx0, cy0, sc, (255, 252, 248) if light != "night" else far)

    if family == "water":
        wg = doc.lin_grad([(0.0, water, 1.0), (1.0, S.mix(water, near, 0.35), 1.0)])
        doc.add(f'<rect x="0" y="625" width="{W}" height="{ground - 625:.1f}" fill="{wg}"/>')
        for wy in range(648, int(ground) - 10, 28):
            wx = 260 + (wy * 37) % 1100
            doc.add(f'<path d="M{wx},{wy} Q{wx + 45},{wy - 8} {wx + 90},{wy}" fill="none" stroke="#fffdf8" stroke-width="3" opacity="0.48" stroke-linecap="round"/>')
        if sub == "boardwalk":
            doc.add(f'<circle cx="340" cy="465" r="128" fill="none" stroke="{S.hx(acc)}" stroke-width="8" opacity="0.72"/>')
            for a in range(0, 360, 45):
                gx = 340 + 128 * math.cos(math.radians(a))
                gy = 465 + 128 * math.sin(math.radians(a))
                doc.add(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="14" fill="{S.hx(glow)}"/>')
        elif sub == "bridge":
            doc.add(f'<path d="M220,685 Q960,555 1700,685 L1700,720 Q960,605 220,720 Z" fill="#fff7ee"/>')
            doc.add(f'<path d="M220,665 Q960,535 1700,665" fill="none" stroke="{S.hx(acc)}" stroke-width="6"/>')
        elif sub == "coast":
            lx = 260 if v != 1 else 1660
            doc.add(f'<polygon points="{lx - 26},630 {lx - 14},435 {lx + 14},435 {lx + 26},630" fill="#fffaf4"/>')
            doc.add(f'<rect x="{lx - 20}" y="515" width="40" height="24" fill="{S.hx(acc)}"/>')
            doc.glow(lx, 425, 65, glow, 0.85)
            doc.add(f'<circle cx="{lx}" cy="425" r="14" fill="{S.hx(glow)}"/>')
        # Cute little pastel sailboat & gulls
        sbx = 1490 if v != 1 else 430
        doc.add(f'<path d="M{sbx - 36},622 L{sbx + 36},622 L{sbx + 24},638 L{sbx - 24},638 Z" fill="#fff8f0"/>')
        doc.add(f'<polygon points="{sbx - 4},620 {sbx - 4},555 {sbx + 30},614" fill="{S.hx(acc)}"/>')
        for gx_c, gy_c in ((680, 310), (740, 290)):
            doc.add(f'<path d="M{gx_c - 14},{gy_c} Q{gx_c - 6},{gy_c - 9} {gx_c},{gy_c - 2} Q{gx_c + 6},{gy_c - 9} {gx_c + 14},{gy_c}" fill="none" stroke="{S.hx(near)}" stroke-width="2.6" stroke-linecap="round"/>')

    # Soft rolling pastel hills
    doc.add(f'<path d="M-20,{ground + 20} C340,560 660,565 960,635 C1280,555 1620,560 1940,630 L1940,{ground + 30} Z" fill="{S.hx(far)}" opacity="0.92"/>')
    doc.add(f'<path d="M-20,{ground + 25} C380,625 760,665 1140,635 C1480,605 1740,645 1940,675 L1940,{ground + 35} Z" fill="{S.hx(mid)}"/>')

    if family == "mountain":
        if sub == "aurora":
            doc.add(f'<path d="M-20,255 C340,155 720,305 1100,185 C1420,95 1720,235 1960,155 L1960,260 C1680,330 1380,210 1080,290 C720,385 320,245 -20,335 Z" fill="{S.hx(glow)}" opacity="0.45" filter="url(#b_md)"/>')
        elif sub == "desert":
            doc.add(f'<path d="M-20,795 Q420,545 920,645 T1940,565 L1940,815 Z" fill="{S.hx(S.mix(glow, acc, 0.25))}"/>')
        else:
            # Rainbow arc & hot air balloon!
            for k, rcol in enumerate(((252, 174, 184), (252, 218, 152), (176, 226, 184), (166, 214, 246))):
                doc.add(f'<path d="M{260 + k * 24},720 A{700 - k * 24},{430 - k * 18} 0 0,1 {1660 - k * 24},720" fill="none" stroke="{S.hx(rcol)}" stroke-width="14" opacity="0.52"/>')
            bx, by = (340 if v != 1 else 1560), 275
            doc.add(f'<ellipse cx="{bx}" cy="{by}" rx="56" ry="68" fill="{S.hx(acc)}"/>')
            doc.add(f'<ellipse cx="{bx}" cy="{by}" rx="28" ry="68" fill="{S.hx(glow)}" opacity="0.82"/>')
            doc.add(f'<rect x="{bx - 16}" y="{by + 84}" width="32" height="22" rx="4" fill="#b47e5c"/>')
    elif family == "urban":
        if sub == "plaza":
            doc.add(f'<circle cx="1560" cy="465" r="130" fill="none" stroke="{S.hx(acc)}" stroke-width="8" opacity="0.78"/>')
            for a in range(0, 360, 45):
                doc.add(f'<circle cx="{1560 + 130 * math.cos(math.radians(a)):.1f}" cy="{465 + 130 * math.sin(math.radians(a)):.1f}" r="14" fill="{S.hx(glow)}"/>')
        elif sub in ("station", "highway"):
            _draw_cute_cottage(doc, 260, 665, 1.0, acc, glow)
            doc.add(f'<path d="M560,805 Q960,670 1360,720 Q1680,760 1940,690 L1940,835 Z" fill="#f7eadb" opacity="0.88"/>')
        else:
            for cx, sc_c, ccol in ((240, 1.0, acc), (445, 0.85, (156, 212, 224)), (1450, 0.92, (252, 214, 146)), (1670, 1.05, (210, 186, 238))):
                _draw_cute_cottage(doc, cx, 675, sc_c, ccol, glow)
            # Cute warm streetlamp & red storybook mailbox
            doc.add(f'<rect x="615" y="545" width="10" height="145" rx="4" fill="#fffaf4"/>')
            doc.glow(620, 540, 36, glow, 0.72)
            doc.add(f'<circle cx="620" cy="540" r="14" fill="{S.hx(glow)}"/>')
            doc.add(f'<rect x="1310" y="618" width="28" height="42" rx="10" fill="{S.hx(acc)}"/><rect x="1320" y="655" width="8" height="35" fill="#fffaf4"/>')
    elif family == "snow":
        if sub == "town":
            for cx, sc_c in ((240, 1.0), (455, 0.82), (1655, 0.96)):
                _draw_cute_cottage(doc, cx, 660, sc_c, acc, glow)
        else:
            # Cute scarfed snowman + frosted evergreens
            sx = 280 if v != 1 else 1640
            for ex_p in (160, 1740):
                doc.add(f'<polygon points="{ex_p},515 {ex_p - 44},690 {ex_p + 44},690" fill="{S.hx(mid)}"/><polygon points="{ex_p},515 {ex_p - 24},595 {ex_p + 24},595" fill="#ffffff"/>')
            doc.add(f'<ellipse cx="{sx}" cy="745" rx="42" ry="36" fill="#ffffff"/>')
            doc.add(f'<ellipse cx="{sx}" cy="692" rx="28" ry="26" fill="#ffffff"/>')
            doc.add(f'<rect x="{sx - 22}" y="712" width="44" height="12" rx="5" fill="{S.hx(acc)}"/>')
            doc.add(f'<circle cx="{sx - 9}" cy="688" r="3" fill="#5e4338"/><circle cx="{sx + 9}" cy="688" r="3" fill="#5e4338"/>')
    elif family == "garden":
        if sub == "lavender":
            doc.add(f'<rect x="260" y="555" width="38" height="115" fill="#fff7ee"/>')
            doc.add(f'<path d="M225,575 L333,575 M279,520 L279,630" stroke="{S.hx(acc)}" stroke-width="6"/>')
            for k in range(-4, 5):
                doc.add(f'<line x1="{960 + k * 75}" y1="710" x2="{960 + k * 215}" y2="{H}" stroke="#b694ec" stroke-width="14" opacity="0.65"/>')
        elif sub == "blossom":
            for tx in (210, 1710):
                doc.add(f'<circle cx="{tx}" cy="610" r="95" fill="#ffb8ce" opacity="0.88"/>')
                doc.add(f'<circle cx="{tx + 45}" cy="640" r="65" fill="#ffd2e0" opacity="0.82"/>')
        elif sub == "bamboo":
            for bx in (150, 235, 1685, 1770):
                doc.add(f'<line x1="{bx}" y1="795" x2="{bx + r.uniform(-18, 18):.1f}" y2="85" stroke="{S.hx(near)}" stroke-width="14" opacity="0.82"/>')
        else:
            _draw_cute_cottage(doc, 240 if v != 1 else 1680, 650, 1.0, acc, glow)
            tx_t = 1660 if v != 1 else 260
            doc.add(f'<rect x="{tx_t - 14}" y="535" width="28" height="130" rx="6" fill="#9a725c"/>')
            doc.add(f'<circle cx="{tx_t}" cy="515" r="78" fill="{S.hx(mid)}"/>')
            doc.add(f'<circle cx="{tx_t - 45}" cy="540" r="52" fill="{S.hx(near)}" opacity="0.85"/>')

    fg_g = doc.lin_grad([(0.0, mid if family != "snow" else (246, 250, 255), 1.0), (1.0, near if family != "snow" else (216, 228, 246), 1.0)])
    doc.add(f'<path d="M-20,{ground + 12:.1f} Q480,{ground - 36:.1f} 960,{ground - 12:.1f} Q1440,{ground + 12:.1f} 1940,{ground - 22:.1f} L1940,{H} L-20,{H} Z" fill="{fg_g}"/>')
    if family in ("garden", "mountain"):
        for _ in range(22):
            fx, fy = r.uniform(40, W - 40), r.uniform(ground + 16, H - 45)
            doc.add(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="6.5" fill="#fffaf4" opacity="0.88"/>')
            doc.add(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="2.8" fill="#ffd26e"/>')
    return ground, orb_xy, orb_r


def _draw_cute_person(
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
    scale_role = {"child": 0.70, "father": 1.04, "mother": 0.96, "grandma": 0.90, "grandpa": 0.92}.get(role, 1.0)
    h *= scale_role
    # Chibi storybook proportions: large expressive head (1:3.6)!
    r = h * 0.125
    sit_shift = h * 0.16 if pose == "sit" else (-h * 0.08 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift
    lean_x = lean_dir * (r * (0.38 if pose == "hug" else (0.24 if pose == "lean" else 0.0)))
    leg_top = fy - h * 0.34
    torso_top = fy - h * 0.62
    head_cx = cx + lean_x
    head_cy = torso_top - r * 1.18

    is_fem = role in ("girl", "mother", "grandma")
    prng = random.Random((seed & 0xFFFF) + (17 if is_fem else 31))
    hair_col = prng.choice(CUTE_HAIR) if role not in ("grandma", "grandpa") else (206, 208, 220)
    wear_col = prng.choice(CUTE_WEAR)
    hair_style = prng.choice(("twin", "bob", "long", "ponytail")) if is_fem else "short"
    skin_top, skin_bot = (255, 232, 218), (246, 208, 190)
    if sil:
        hair_col = wear_col = skin_top = skin_bot = pal["near"]

    doc.add("<g>")
    # Back hair for cute persona
    if is_fem:
        doc.add(f'<ellipse cx="{head_cx:.1f}" cy="{head_cy + r*0.55:.1f}" rx="{r*1.25:.1f}" ry="{r*1.35:.1f}" fill="{S.hx(hair_col)}"/>')
        if hair_style == "twin":
            doc.add(f'<circle cx="{head_cx - r*1.12:.1f}" cy="{head_cy + r*0.75:.1f}" r="{r*0.42:.1f}" fill="{S.hx(hair_col)}"/>')
            doc.add(f'<circle cx="{head_cx + r*1.12:.1f}" cy="{head_cy + r*0.75:.1f}" r="{r*0.42:.1f}" fill="{S.hx(hair_col)}"/>')
        elif hair_style == "ponytail":
            doc.add(f'<ellipse cx="{head_cx + r*1.16:.1f}" cy="{head_cy + r*0.65:.1f}" rx="{r*0.36:.1f}" ry="{r*0.82:.1f}" fill="{S.hx(hair_col)}"/>')

    # Short boots & legs
    stride = r * 0.25 if pose == "walk" else 0.0
    doc.add(f'<rect x="{cx - r*0.65 - stride:.1f}" y="{leg_top:.1f}" width="{r*0.42:.1f}" height="{fy - leg_top:.1f}" rx="6" fill="{S.hx(skin_bot if is_fem else (92, 98, 128))}"/>')
    doc.add(f'<rect x="{cx + r*0.23 + stride:.1f}" y="{leg_top:.1f}" width="{r*0.42:.1f}" height="{fy - leg_top:.1f}" rx="6" fill="{S.hx(skin_bot if is_fem else (92, 98, 128))}"/>')
    doc.add(f'<ellipse cx="{cx - r*0.46 - stride:.1f}" cy="{fy:.1f}" rx="{r*0.46:.1f}" ry="{r*0.24:.1f}" fill="#fff8f2"/>')
    doc.add(f'<ellipse cx="{cx + r*0.46 + stride:.1f}" cy="{fy:.1f}" rx="{r*0.46:.1f}" ry="{r*0.24:.1f}" fill="#fff8f2"/>')

    # Soft rounded storybook dress / cozy sweater tunic
    wg = doc.lin_grad([(0.0, wear_col, 1.0), (1.0, S.mix(wear_col, (90, 72, 110), 0.25), 1.0)])
    bot_w = r * (1.72 if is_fem else 1.25)
    doc.add(f'<path d="M{head_cx - r*1.12:.1f},{torso_top + r*0.18:.1f} C{head_cx - r*0.75:.1f},{torso_top - r*0.04:.1f} {head_cx + r*0.75:.1f},{torso_top - r*0.04:.1f} {head_cx + r*1.12:.1f},{torso_top + r*0.18:.1f} L{cx + bot_w:.1f},{leg_top + r*0.35:.1f} Q{cx:.1f},{leg_top + r*0.55:.1f} {cx - bot_w:.1f},{leg_top + r*0.35:.1f} Z" fill="{wg}"/>')
    if not sil:
        doc.add(f'<ellipse cx="{head_cx - r*0.32:.1f}" cy="{torso_top + r*0.22:.1f}" rx="{r*0.36:.1f}" ry="{r*0.18:.1f}" fill="#fffbf5"/>')
        doc.add(f'<ellipse cx="{head_cx + r*0.32:.1f}" cy="{torso_top + r*0.22:.1f}" rx="{r*0.36:.1f}" ry="{r*0.18:.1f}" fill="#fffbf5"/>')

    # Expressive chibi arms & held props for all poses
    arm_w = max(7.0, r * 0.44)
    sh_l = (head_cx - r * 1.02, torso_top + r * 0.42)
    sh_r = (head_cx + r * 1.02, torso_top + r * 0.42)
    def _carm(sh, el, ha):
        doc.add(f'<path d="M{sh[0]:.1f},{sh[1]:.1f} Q{el[0]:.1f},{el[1]:.1f} {ha[0]:.1f},{ha[1]:.1f}" fill="none" stroke="{wg}" stroke-width="{arm_w:.1f}" stroke-linecap="round"/>')
        doc.add(f'<circle cx="{ha[0]:.1f}" cy="{ha[1]:.1f}" r="{r*0.22:.1f}" fill="{S.hx(skin_top)}"/>')

    if (pose == "umbrella" or prop == "umbrella") and not sil:
        uy = head_cy - r * 2.15
        _carm(sh_r, (head_cx + r * 1.25, torso_top + r * 1.0), (head_cx + r * 0.45, torso_top + r * 1.25))
        _carm(sh_l, (cx - r * 1.35, torso_top + r * 1.15), (cx - r * 1.18, torso_top + r * 1.85))
        doc.add(f'<line x1="{head_cx + r*0.3:.1f}" y1="{torso_top + r*1.2:.1f}" x2="{head_cx + r*0.3:.1f}" y2="{uy - r*0.8:.1f}" stroke="#9a7b6c" stroke-width="{max(2.5, r*0.11):.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{head_cx - r*3.3:.1f},{uy:.1f} C{head_cx - r*2.3:.1f},{uy - r*2.0:.1f} {head_cx + r*2.9:.1f},{uy - r*2.0:.1f} {head_cx + r*3.9:.1f},{uy:.1f} Q{head_cx + r*0.3:.1f},{uy - r*0.3:.1f} {head_cx - r*3.3:.1f},{uy:.1f} Z" fill="{S.hx(pal["acc"])}" opacity="0.92"/>')
    elif prop in ("coffee", "tea") and not sil and not back:
        _carm(sh_r, (cx + r * 1.4, torso_top + r * 1.1), (cx + r * 0.95, torso_top + r * 1.45))
        _carm(sh_l, (cx - r * 1.35, torso_top + r * 1.15), (cx - r * 1.18, torso_top + r * 1.85))
        S.draw_held_coffee_cup(doc, cx + (r * 0.9 if is_fem else -r * 0.9), torso_top + r * 1.45)
    elif pose in ("dance", "jump") and not is_close:
        _carm(sh_l, (head_cx - r * 1.6, torso_top - r * 0.1), (head_cx - r * 1.9, torso_top - r * 0.85))
        _carm(sh_r, (head_cx + r * 1.6, torso_top - r * 0.1), (head_cx + r * 1.9, torso_top - r * 0.85))
    elif pose == "wave" and not is_close:
        _carm(sh_l, (cx - r * 1.35, torso_top + r * 1.15), (cx - r * 1.18, torso_top + r * 1.85))
        _carm(sh_r, (head_cx + r * 1.75, torso_top - r * 0.1), (head_cx + r * 1.55, torso_top - r * 0.95))
    elif pose == "hug" and lean_dir != 0:
        _carm(sh_r if lean_dir > 0 else sh_l, (cx + lean_dir * r * 1.5, torso_top + r * 0.9), (cx + lean_dir * r * 1.85, torso_top + r * 0.7))
        _carm(sh_l if lean_dir > 0 else sh_r, (cx - lean_dir * r * 1.1, torso_top + r * 1.2), (cx + lean_dir * r * 0.75, torso_top + r * 1.4))
    elif pose == "hands" and lean_dir != 0:
        _carm(sh_r if lean_dir > 0 else sh_l, (cx + lean_dir * r * 1.25, torso_top + r * 1.25), (cx + lean_dir * r * 1.38, torso_top + r * 1.75))
        _carm(sh_l if lean_dir > 0 else sh_r, (cx - lean_dir * r * 1.35, torso_top + r * 1.15), (cx - lean_dir * r * 1.18, torso_top + r * 1.85))
    elif pose == "pray" and not is_close:
        _carm(sh_l, (cx - r * 1.15, torso_top + r * 1.1), (cx - r * 0.12, torso_top + r * 0.95))
        _carm(sh_r, (cx + r * 1.15, torso_top + r * 1.1), (cx + r * 0.12, torso_top + r * 0.95))
    elif pose == "think" and not is_close:
        _carm(sh_l, (cx - r * 1.35, torso_top + r * 1.15), (cx - r * 1.18, torso_top + r * 1.85))
        _carm(sh_r, (cx + r * 1.35, torso_top + r * 0.9), (head_cx + r * 0.45, head_cy + r * 0.8))
    elif pose == "give":
        _carm(sh_l, (cx - r * 1.35, torso_top + r * 1.15), (cx - r * 1.18, torso_top + r * 1.85))
        _carm(sh_r, (cx + r * 1.45, torso_top + r * 0.9), (cx + r * 1.8, torso_top + r * 1.15))
    else:
        _carm(sh_l, (cx - r * 1.35, torso_top + r * 1.15), (cx - r * 1.18, torso_top + r * 1.85))
        _carm(sh_r, (cx + r * 1.35, torso_top + r * 1.15), (cx + r * 1.18, torso_top + r * 1.85))

    # Seamless neck overlapping collarbone & head
    doc.add(f'<path d="M{head_cx - r*0.28:.1f},{head_cy + r*0.52:.1f} L{head_cx + r*0.28:.1f},{head_cy + r*0.52:.1f} L{head_cx + r*0.34:.1f},{torso_top + r*0.38:.1f} L{head_cx - r*0.34:.1f},{torso_top + r*0.38:.1f} Z" fill="{S.hx(skin_bot)}"/>')

    if back or sil:
        doc.add(f'<circle cx="{head_cx:.1f}" cy="{head_cy:.1f}" r="{r*1.02:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, head_cx, head_cy, r, face, skin_top, skin_bot, style="cute", iris_col=(88, 60, 72))
        doc.add(
            f'<path d="M{head_cx - r*1.05:.1f},{head_cy - r*0.05:.1f} '
            f'C{head_cx - r*1.12:.1f},{head_cy - r*1.16:.1f} {head_cx - r*0.4:.1f},{head_cy - r*1.45:.1f} {head_cx:.1f},{head_cy - r*1.45:.1f} '
            f'C{head_cx + r*0.45:.1f},{head_cy - r*1.45:.1f} {head_cx + r*1.12:.1f},{head_cy - r*1.16:.1f} {head_cx + r*1.05:.1f},{head_cy - r*0.05:.1f} '
            f'C{head_cx + r*0.76:.1f},{head_cy - r*0.42:.1f} {head_cx + r*0.35:.1f},{head_cy - r*0.45:.1f} {head_cx:.1f},{head_cy - r*0.18:.1f} '
            f'C{head_cx - r*0.35:.1f},{head_cy - r*0.45:.1f} {head_cx - r*0.76:.1f},{head_cy - r*0.42:.1f} {head_cx - r*1.05:.1f},{head_cy - r*0.05:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        if is_fem:
            doc.add(f'<circle cx="{head_cx + r*0.86:.1f}" cy="{head_cy - r*0.86:.1f}" r="{r*0.22:.1f}" fill="{S.hx(pal["acc"])}"/>')
        else:
            doc.add(f'<ellipse cx="{head_cx + r*0.1:.1f}" cy="{head_cy - r*1.18:.1f}" rx="{r*0.86:.1f}" ry="{r*0.32:.1f}" fill="{S.hx(wear_col)}"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("svg_cute", spec, seed, info["n"] + int(look or 0) * 13)
    light = info["light"] if info["light"] in CUTE_PAL else "day"
    bp = CUTE_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, h_seed)

    def t(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return S.shift(c, hue_deg * 0.65, sat_mul)

    pal = {
        "sky": [(o, t(c)) for o, c in bp["sky"]],
        "glow": t(bp["glow"]), "far": t(bp["far"]), "mid": t(bp["mid"]),
        "near": t(bp["near"]), "acc": t(bp["acc"]), "water": t(bp["water"]),
    }

    r_sc = random.Random(h_seed)
    doc = S.SVGDoc(h_seed)
    doc.sky_rect(pal["sky"], 0.0, 0.0, 0.25, 1.0)

    family, sub = G.classify_scene(info, h_seed, look=look)
    frame = str(info["frame"] or "mid").lower()
    if frame == "window" and family == "indoor":
        frame = "mid"
    pos = info["pos"]
    ref_x = 960.0 if pos == "c" else (580.0 if pos == "l" else 1340.0)

    if frame == "hands":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.56"/>')
        S.draw_vector_hands_closeup(doc, "cute", (248, 152, 174), (154, 212, 204), pal["acc"], pal["glow"], (255, 232, 218), (246, 208, 190), info["prop"])
        return S.finish_svg_card(doc, info, "cute", pal["near"], (255, 248, 240), pal["mid"], pal["glow"], pal["acc"], ref_x, 795.0, None, 0.0, h_seed)

    v = G.cycle_variant("svg_cute", spec, seed, info["n"], look, 3)
    if family == "world":
        ground, orb_xy, orb_r = SW.draw_world_svg(doc, "cute", sub, light, frame, pal, r_sc, v)
    else:
        ground, orb_xy, orb_r = _draw_cute_scene(doc, family, sub, light, frame, pal, r_sc, v)
        S.draw_vector_landmark(doc, info["landmark"], pos, info["view"], 625.0 if family == "water" else ground - 165.0,
                               pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "cute")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "cute", r_sc)
    S.draw_ambient_enrichment(doc, "cute", family, light, ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], r_sc, frame, info["front"])

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")

    if frame == "still":
        S.draw_still_life_stage(doc, "cute", ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], info["prop"])
    elif roles:
        fig_h = 250.0 if frame == "far" else (610.0 if frame == "close" else 365.0)
        foot_y = ground + (295.0 if frame == "close" else (120.0 if frame == "mid" else 28.0))
        if pose == "sit" and frame not in ("close", "far"):
            bench_w = 340.0 if len(roles) == 2 else 210.0
            S.draw_sitting_bench(doc, ref_x, foot_y + fig_h * 0.16, bench_w, "cute", pal["near"], pal["acc"], pal["glow"])
        if len(roles) == 2:
            gap = 100.0 if pose == "hug" else (240.0 if pose == "apart" else (112.0 if pose in ("hands", "lean") else 148.0))
            if pose == "hands" and not sil:
                doc.glow(ref_x, foot_y - fig_h * 0.42, 46, pal["glow"], 0.48)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                ld = (1 if idx == 0 else -1) if pose in ("hug", "hands", "lean") else 0
                _draw_cute_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"], lean_dir=ld, is_close=(frame == "close"))
        else:
            _draw_cute_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"], is_close=(frame == "close"))

    if frame == "over":
        S.draw_over_shoulder_foreground(doc, ref_x, pal["near"], pal["glow"])

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "cute", r_sc, has_people=bool(roles and frame != "still"))

    return S.finish_svg_card(doc, info, "cute", pal["near"], (255, 248, 240), pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, h_seed, water_col=pal["water"])
