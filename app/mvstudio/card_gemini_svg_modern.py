"""SVG Vector Style 1: Modern City-Pop / Makoto Shinkai Illustration (極簡_SVG・現代).

Features luminous 6-stop sky gradients, sculpted backlit cumulonimbus clouds,
sunset/moon harbor reflections, crisp urban skylines & seaside promenades,
and clean anime figures with sunset rim-lights and 16-emotion vector faces.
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

MOD_PAL: Dict[str, Dict[str, Any]] = {
    "dawn": {
        "sky": [(0.0, (44, 68, 128)), (0.35, (148, 118, 174)), (0.72, (242, 174, 158)), (1.0, (255, 230, 198))],
        "glow": (255, 224, 186), "far": (122, 108, 156), "mid": (74, 72, 116), "near": (32, 34, 62),
        "acc": (244, 128, 112), "water": (96, 110, 156), "cloud_top": (255, 236, 222), "cloud_bot": (146, 120, 166),
        "rim": (255, 214, 178),
    },
    "day": {
        "sky": [(0.0, (32, 116, 206)), (0.38, (94, 178, 238)), (0.76, (186, 228, 252)), (1.0, (238, 250, 255))],
        "glow": (255, 250, 226), "far": (118, 168, 206), "mid": (62, 112, 154), "near": (28, 52, 82),
        "acc": (240, 112, 92), "water": (64, 152, 214), "cloud_top": (255, 255, 255), "cloud_bot": (176, 204, 232),
        "rim": (255, 248, 220),
    },
    "golden": {
        "sky": [(0.0, (42, 74, 138)), (0.35, (168, 106, 122)), (0.72, (245, 168, 106)), (1.0, (255, 232, 162))],
        "glow": (255, 232, 166), "far": (142, 100, 114), "mid": (82, 58, 78), "near": (36, 26, 46),
        "acc": (238, 106, 82), "water": (146, 104, 102), "cloud_top": (255, 242, 204), "cloud_bot": (136, 94, 120),
        "rim": (255, 212, 148),
    },
    "sunset": {
        "sky": [(0.0, (30, 40, 84)), (0.28, (72, 59, 117)), (0.54, (158, 77, 112)), (0.76, (223, 113, 92)), (1.0, (255, 224, 156))],
        "glow": (255, 198, 122), "far": (114, 72, 108), "mid": (62, 42, 78), "near": (34, 30, 56),
        "acc": (212, 78, 72), "water": (182, 94, 106), "cloud_top": (255, 236, 202), "cloud_bot": (126, 84, 126),
        "rim": (255, 194, 136),
    },
    "dusk": {
        "sky": [(0.0, (22, 28, 74)), (0.38, (74, 58, 126)), (0.75, (176, 112, 148)), (1.0, (242, 168, 164))],
        "glow": (255, 188, 174), "far": (86, 68, 124), "mid": (46, 40, 84), "near": (22, 20, 46),
        "acc": (236, 114, 144), "water": (66, 58, 108), "cloud_top": (250, 192, 184), "cloud_bot": (84, 68, 116),
        "rim": (255, 182, 168),
    },
    "night": {
        "sky": [(0.0, (10, 16, 44)), (0.42, (24, 38, 86)), (0.78, (54, 74, 128)), (1.0, (92, 108, 158))],
        "glow": (220, 238, 255), "far": (36, 52, 96), "mid": (20, 32, 66), "near": (11, 18, 38),
        "acc": (248, 198, 104), "water": (24, 40, 82), "cloud_top": (108, 128, 172), "cloud_bot": (32, 46, 86),
        "rim": (188, 218, 255),
    },
    "overcast": {
        "sky": [(0.0, (78, 98, 122)), (0.45, (134, 156, 178)), (1.0, (206, 218, 228))],
        "glow": (236, 244, 250), "far": (112, 134, 154), "mid": (68, 88, 108), "near": (32, 42, 58),
        "acc": (212, 112, 98), "water": (88, 112, 134), "cloud_top": (232, 240, 246), "cloud_bot": (132, 152, 172),
        "rim": (226, 236, 244),
    },
}

HAIR_BANK = [(44, 42, 58), (94, 60, 50), (132, 88, 62), (28, 34, 52), (108, 62, 72)]
COAT_BANK = [(74, 106, 146), (218, 106, 94), (212, 174, 134), (72, 128, 122), (118, 92, 142), (56, 68, 92)]
TOP_BANK = [(250, 247, 242), (234, 242, 252), (252, 238, 234)]


def _draw_modern_clouds(doc: S.SVGDoc, pal: Dict[str, Any], r: random.Random, v: int = 0) -> None:
    ct, cb = pal["cloud_top"], pal["cloud_bot"]
    cgrad = doc.lin_grad([(0.0, ct, 0.94), (0.55, S.mix(ct, cb, 0.45), 0.88), (1.0, cb, 0.78)])
    lx = 95 + v * 110
    rx_shift = -v * 95
    # Sculpted cumulonimbus left
    doc.add(f'<g opacity="0.90" transform="translate({lx - 95}, {v * 14})">')
    doc.add(f'<path d="M95,388 C108,336 168,312 228,330 C262,274 352,262 408,308 C458,288 518,312 534,358 C574,362 602,388 590,412 C556,428 502,424 456,416 C404,430 338,428 286,416 C220,430 148,426 95,388 Z" fill="{cgrad}"/>')
    doc.add(f'<path d="M134,370 C162,338 208,330 252,344 C288,298 352,292 398,326 C442,310 492,324 514,360" fill="none" stroke="{S.hx(pal["rim"])}" stroke-width="5" opacity="0.68" filter="url(#b_xs)"/>')
    doc.add('</g>')
    # Sculpted towering cumulus right
    doc.add(f'<g opacity="0.92" transform="translate({rx_shift}, {-v * 10})">')
    doc.add(f'<path d="M1040,408 C1068,364 1132,350 1180,368 C1218,314 1294,296 1350,332 C1392,264 1494,244 1570,292 C1628,262 1706,284 1736,338 C1788,336 1848,364 1862,414 C1800,432 1725,424 1655,416 C1575,432 1475,434 1395,418 C1310,432 1220,430 1150,416 C1105,424 1065,422 1040,408 Z" fill="{cgrad}"/>')
    doc.add(f'<path d="M1180,368 C1218,314 1294,296 1350,332 C1392,264 1494,244 1570,292 C1628,262 1706,284 1736,338" fill="none" stroke="{S.hx(pal["rim"])}" stroke-width="6" opacity="0.74" filter="url(#b_xs)"/>')
    doc.add('</g>')
    # High wispy streaks
    doc.add('<g opacity="0.52" filter="url(#b_xs)">')
    for cx0, cy0 in ((580 + r.randint(0, 180), 175 + r.randint(-25, 35)), (1180 + r.randint(0, 180), 135 + r.randint(-20, 35))):
        doc.add(f'<path d="M{cx0},{cy0} Q{cx0 + 160},{cy0 - 18} {cx0 + 320},{cy0 - 2} Q{cx0 + 185},{cy0 + 12} {cx0},{cy0} Z" fill="{S.hx(ct)}"/>')
    doc.add('</g>')


def _draw_modern_indoor(doc: S.SVGDoc, sub: str, pal: Dict[str, Any], ground: float,
                        orb_xy: Optional[Tuple[float, float]], r: random.Random, v: int = 0) -> None:
    mid, near, acc, glow = pal["mid"], pal["near"], pal["acc"], pal["glow"]
    sky_grad = doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])
    wall = S.mix(mid, near, 0.56)

    if sub == "train":
        # Commuter train carriage looking out at passing sky, distant skyline & hanging hand-straps
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
        for wx0 in (180, 740, 1300):
            doc.add(f'<rect x="{wx0}" y="145" width="440" height="390" rx="28" fill="{sky_grad}" stroke="{S.hx(near)}" stroke-width="12"/>')
            doc.add(f'<path d="M{wx0 + 8},528 L{wx0 + 8},455 L{wx0 + 110},455 L{wx0 + 110},420 L{wx0 + 210},420 L{wx0 + 210},470 L{wx0 + 340},470 L{wx0 + 340},435 L{wx0 + 432},435 L{wx0 + 432},528 Z" fill="{S.hx(pal["far"])}" opacity="0.48"/>')
            doc.add(f'<line x1="{wx0 + 150}" y1="145" x2="{wx0 + 120}" y2="535" stroke="{S.hx(near)}" stroke-width="5" opacity="0.35"/>')
            doc.add(f'<line x1="{wx0 + 25}" y1="305" x2="{wx0 + 415}" y2="285" stroke="{S.hx(glow)}" stroke-width="3" opacity="0.4"/>')
        doc.add(f'<line x1="120" y1="88" x2="1800" y2="88" stroke="{S.hx(S.mix(mid, glow, 0.3))}" stroke-width="8"/>')
        for sx in range(280, 1680, 220):
            doc.add(f'<line x1="{sx}" y1="88" x2="{sx}" y2="152" stroke="{S.hx(near)}" stroke-width="4"/>')
            doc.add(f'<circle cx="{sx}" cy="166" r="14" fill="none" stroke="{S.hx(glow)}" stroke-width="4" opacity="0.8"/>')
        doc.add(f'<rect x="140" y="675" width="1640" height="98" rx="18" fill="{S.hx(acc)}" opacity="0.72"/>')
        doc.add(f'<rect x="0" y="{ground - 20:.1f}" width="{W}" height="{H - ground + 20:.1f}" fill="{S.hx(near)}"/>')
        return

    if sub == "library":
        # Tall gallery window flanked by backlit wooden bookshelves, wall clock & reading desk lamps
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(S.mix(near, (48, 32, 26), 0.45))}"/>')
        doc.add(f'<path d="M580,680 L580,260 A380,180 0 0,1 1340,260 L1340,680 Z" fill="{sky_grad}" stroke="{S.hx(near)}" stroke-width="14"/>')
        if orb_xy:
            doc.glow(960, 320, 170, glow, 0.65)
        for bx0 in (80, 1460):
            doc.add(f'<rect x="{bx0}" y="80" width="380" height="690" rx="8" fill="{S.hx(S.mix(near, (38, 24, 18), 0.5))}" stroke="{S.hx(S.mix(mid, glow, 0.25))}" stroke-width="4"/>')
            for sy in range(180, 720, 110):
                doc.add(f'<line x1="{bx0 + 12}" y1="{sy}" x2="{bx0 + 368}" y2="{sy}" stroke="{S.hx(acc)}" stroke-width="5"/>')
                for kx in range(bx0 + 22, bx0 + 350, 28):
                    bh = r.randint(52, 88)
                    bc = S.mix(mid, acc if r.random() < 0.35 else glow, 0.45)
                    doc.add(f'<rect x="{kx}" y="{sy - bh}" width="21" height="{bh}" rx="2" fill="{S.hx(bc)}" opacity="0.88"/>')
        doc.glow(960, 140, 140, (255, 224, 156), 0.55)
        doc.add(f'<circle cx="960" cy="118" r="24" fill="#fffaf0" stroke="{S.hx(near)}" stroke-width="4"/>')
        doc.add(f'<path d="M960,104 V118 L970,124" fill="none" stroke="{S.hx(near)}" stroke-width="2.5"/>')
        doc.add(f'<rect x="0" y="{ground - 20:.1f}" width="{W}" height="{H - ground + 20:.1f}" fill="{S.hx(near)}"/>')
        return

    if sub == "classroom":
        # Sunlit school classroom windows, chalkboard with chalk ledge, wall clock, desks & slanting light beams
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
        doc.add(f'<rect x="210" y="130" width="690" height="390" rx="8" fill="{S.hx(S.mix(near, (22, 54, 46), 0.65))}" stroke="{S.hx(S.mix(mid, glow, 0.3))}" stroke-width="12"/>')
        doc.add(f'<rect x="200" y="514" width="710" height="16" rx="4" fill="{S.hx(S.mix(mid, glow, 0.35))}"/>')
        doc.add(f'<circle cx="555" cy="84" r="24" fill="#fffaf0" stroke="{S.hx(near)}" stroke-width="4"/>')
        doc.add(f'<path d="M555,70 V84 L566,90" fill="none" stroke="{S.hx(near)}" stroke-width="2.5"/>')
        doc.add(f'<rect x="970" y="95" width="760" height="545" rx="10" fill="{sky_grad}" stroke="{S.hx(near)}" stroke-width="12"/>')
        doc.add(f'<line x1="1350" y1="95" x2="1350" y2="640" stroke="{S.hx(near)}" stroke-width="8"/>')
        doc.add(f'<line x1="970" y1="365" x2="1730" y2="365" stroke="{S.hx(near)}" stroke-width="6"/>')
        doc.add(f'<polygon points="970,130 1710,130 1400,820 560,820" fill="{S.hx(glow)}" opacity="0.11"/>')
        for dx_d in (250, 1460):
            doc.add(f'<rect x="{dx_d}" y="685" width="210" height="16" rx="3" fill="{S.hx(S.mix(mid, (196, 152, 112), 0.55))}"/>')
            doc.add(f'<rect x="{dx_d + 16}" y="701" width="12" height="75" fill="{S.hx(near)}"/><rect x="{dx_d + 182}" y="701" width="12" height="75" fill="{S.hx(near)}"/>')
        doc.add(f'<rect x="0" y="{ground - 20:.1f}" width="{W}" height="{H - ground + 20:.1f}" fill="{S.hx(near)}"/>')
        return

    # "room" (3 distinct layouts) or "cafe"
    doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
    if sub == "cafe":
        doc.add(f'<rect x="220" y="105" width="1480" height="560" rx="16" fill="{sky_grad}" stroke="{S.hx(near)}" stroke-width="14"/>')
        doc.add(f'<line x1="710" y1="105" x2="710" y2="665" stroke="{S.hx(near)}" stroke-width="8"/><line x1="1210" y1="105" x2="1210" y2="665" stroke="{S.hx(near)}" stroke-width="8"/>')
        for lx in (380, 960, 1540):
            doc.glow(lx, 200, 125, (255, 224, 156), 0.55)
            doc.add(f'<line x1="{lx}" y1="0" x2="{lx}" y2="175" stroke="{S.hx(near)}" stroke-width="4"/>')
            doc.add(f'<path d="M{lx - 38},196 L{lx + 38},196 L{lx + 20},166 L{lx - 20},166 Z" fill="{S.hx(acc)}"/>')
        # Cafe sill coffee cup & potted fern
        S.draw_held_coffee_cup(doc, 360, 646)
        doc.add(f'<rect x="1555" y="622" width="46" height="50" rx="6" fill="#c87856"/><circle cx="1578" cy="604" r="28" fill="#5b9a6f"/>')
    elif v == 1:
        # Asymmetrical right loft window + distant skyline + warm floor lamp & framed art left
        doc.add(f'<rect x="640" y="95" width="1060" height="585" rx="18" fill="{sky_grad}" stroke="{S.hx(near)}" stroke-width="14"/>')
        doc.add(f'<path d="M645,674 L645,560 L780,560 L780,510 L920,510 L920,580 L1140,580 L1140,490 L1320,490 L1320,550 L1560,550 L1560,520 L1695,520 L1695,674 Z" fill="{S.hx(pal["far"])}" opacity="0.58"/>')
        doc.add(f'<line x1="1170" y1="95" x2="1170" y2="680" stroke="{S.hx(near)}" stroke-width="9"/>')
        doc.add(f'<rect x="195" y="185" width="320" height="245" rx="8" fill="{S.hx(mid)}" stroke="{S.hx(glow)}" stroke-width="5"/>')
        doc.add(f'<circle cx="355" cy="300" r="65" fill="{S.hx(acc)}" opacity="0.72"/>')
        doc.add(f'<rect x="290" y="618" width="44" height="54" rx="5" fill="#b47052"/><circle cx="312" cy="598" r="26" fill="#5e9b72"/>')
        doc.glow(1780, 310, 140, (255, 218, 148), 0.52)
    elif v == 2:
        # Grand arch window + rolling distant hills + drifting sheer curtains + pendant lamp
        doc.add(f'<path d="M360,680 L360,290 A600,195 0 0,1 1560,290 L1560,680 Z" fill="{sky_grad}" stroke="{S.hx(near)}" stroke-width="14"/>')
        doc.add(f'<path d="M366,674 Q640,525 960,575 Q1280,505 1554,565 L1554,674 Z" fill="{S.hx(pal["far"])}" opacity="0.52"/>')
        doc.add(f'<path d="M360,240 Q495,450 405,680 L330,680 L330,240 Z" fill="{S.hx(pal["cloud_top"])}" opacity="0.42"/>')
        doc.add(f'<path d="M1560,240 Q1425,450 1515,680 L1590,680 L1590,240 Z" fill="{S.hx(pal["cloud_top"])}" opacity="0.42"/>')
        doc.glow(245, 285, 115, acc, 0.58)
        doc.add(f'<line x1="245" y1="0" x2="245" y2="255" stroke="{S.hx(near)}" stroke-width="4"/><circle cx="245" cy="272" r="22" fill="{S.hx(glow)}"/>')
    else:
        # Left wide veranda sliding glass doors + rooftop silhouette + bookshelf right + sill plant
        doc.add(f'<rect x="190" y="95" width="1120" height="585" rx="14" fill="{sky_grad}" stroke="{S.hx(near)}" stroke-width="14"/>')
        doc.add(f'<path d="M196,674 L196,550 L390,550 L390,480 L580,480 L580,535 L860,535 L860,505 L1100,505 L1100,555 L1304,555 L1304,674 Z" fill="{S.hx(pal["far"])}" opacity="0.55"/>')
        doc.add(f'<line x1="750" y1="95" x2="750" y2="680" stroke="{S.hx(near)}" stroke-width="10"/>')
        doc.add(f'<line x1="190" y1="390" x2="1310" y2="390" stroke="{S.hx(near)}" stroke-width="6" opacity="0.8"/>')
        doc.add(f'<rect x="1420" y="160" width="290" height="520" rx="8" fill="{S.hx(S.mix(near, mid, 0.35))}" stroke="{S.hx(mid)}" stroke-width="4"/>')
        for sy in (280, 410, 540):
            doc.add(f'<line x1="1434" y1="{sy}" x2="1696" y2="{sy}" stroke="{S.hx(acc)}" stroke-width="5"/>')
        doc.add(f'<rect x="260" y="618" width="44" height="54" rx="5" fill="#b47052"/><circle cx="282" cy="598" r="25" fill="#5e9b72"/>')
    if orb_xy:
        doc.glow(min(1550, max(350, orb_xy[0])), min(520, max(180, orb_xy[1])), 165, glow, 0.72)
    doc.add(f'<rect x="0" y="{ground - 20:.1f}" width="{W}" height="{H - ground + 20:.1f}" fill="{S.hx(near)}"/>')
    doc.add(f'<rect x="220" y="672" width="1480" height="22" fill="{S.hx(S.mix(mid, glow, 0.25))}"/>')


def _draw_modern_scene(
    doc: S.SVGDoc,
    family: str,
    sub: str,
    light: str,
    frame: str,
    pal: Dict[str, Any],
    r: random.Random,
    v: int = 0,
) -> Tuple[float, Optional[Tuple[float, float]], float]:
    hy = 585.0
    ground = 790.0
    far, mid, near, acc, glow, water = pal["far"], pal["mid"], pal["near"], pal["acc"], pal["glow"], pal["water"]

    # Celestial orb (sun/moon) + horizon glow
    orb_xy: Optional[Tuple[float, float]] = None
    orb_r = 82.0
    if frame in ("moon", "sil"):
        orb_xy = (960.0, 420.0)
        orb_r = 250.0
        doc.glow(960, 420, 460, glow, 0.92)
        doc.add(f'<circle cx="960" cy="420" r="245" fill="{S.hx(S.mix(glow, (255,255,255), 0.7))}" opacity="0.95"/>')
    elif light in ("sunset", "golden", "dawn", "dusk"):
        ox = 1445.0 if (v != 1 and r.random() < 0.72) else 475.0
        oy = 515.0 if light == "sunset" else 440.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 360, glow, 0.92, core=(255, 255, 255))
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="84" fill="#fff8d6"/>')
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="70" fill="#ffffff" opacity="0.92"/>')
        doc.add(f'<circle cx="{ox - 210:.1f}" cy="{oy - 110:.1f}" r="22" fill="{S.hx(glow)}" opacity="0.14"/>')
        doc.add(f'<circle cx="{ox - 315:.1f}" cy="{oy - 165:.1f}" r="13" fill="{S.hx(acc)}" opacity="0.18"/>')
    elif light == "night":
        ox, oy = (1480.0 if v != 2 else 440.0), 230.0
        orb_xy = (ox, oy)
        orb_r = 66.0
        for _ in range(40):
            doc.add(f'<circle cx="{r.uniform(30, W-30):.1f}" cy="{r.uniform(30, 380):.1f}" r="{r.uniform(1.0, 2.3):.1f}" fill="#fffbe8" opacity="{r.uniform(0.35, 0.9):.2f}"/>')
        doc.glow(ox, oy, 230, glow, 0.75)
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="62" fill="#fffbe6"/>')
    elif light == "day":
        ox, oy = (1420.0 if v != 2 else 510.0), 210.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 250, glow, 0.78)

    if family == "indoor":
        _draw_modern_indoor(doc, sub, pal, ground, orb_xy, r, v)
        return ground, orb_xy, orb_r

    if light != "night" and not (family == "mountain" and sub == "aurora"):
        _draw_modern_clouds(doc, pal, r, v)

    if family == "water":
        w_grad = doc.lin_grad([
            (0.0, S.mix(water, glow, 0.48), 1.0),
            (0.32, water, 1.0),
            (1.0, S.mix(near, water, 0.35), 1.0),
        ])
        doc.add(f'<rect x="0" y="{hy:.1f}" width="{W}" height="{ground - hy + 20:.1f}" fill="{w_grad}"/>')
        if orb_xy:
            ox = orb_xy[0]
            doc.add('<g filter="url(#b_xs)">')
            for i in range(18):
                wy = hy + 10 + i * 10.5
                ww = 42 + i * 14 + (i % 3) * 24
                wx = ox - ww * 0.5 + math.sin(i * 1.3) * 16
                op = max(0.16, 0.82 - i * 0.036)
                doc.add(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{ww:.1f}" height="4.2" rx="2" fill="{S.hx(glow)}" opacity="{op:.2f}"/>')
            doc.add('</g>')
        if sub == "bridge":
            # Cable-stayed suspension bridge spanning the bay
            doc.add(f'<rect x="0" y="540" width="{W}" height="18" fill="{S.hx(near)}"/>')
            for tx in (430, 1490):
                doc.add(f'<polygon points="{tx - 16},{hy + 15} {tx - 8},315 {tx + 8},315 {tx + 16},{hy + 15}" fill="{S.hx(near)}"/>')
                for cx_off in range(-280, 285, 56):
                    doc.add(f'<line x1="{tx}" y1="335" x2="{tx + cx_off}" y2="540" stroke="{S.hx(glow)}" stroke-width="2.2" opacity="0.62"/>')
        elif sub == "boardwalk":
            # Harbor railing posts + festive string lights + distant Ferris wheel silhouette
            doc.add(f'<circle cx="320" cy="445" r="115" fill="none" stroke="{S.hx(far)}" stroke-width="5" opacity="0.72"/>')
            doc.add(f'<circle cx="320" cy="445" r="88" fill="none" stroke="{S.hx(glow)}" stroke-width="2" stroke-dasharray="10 14" opacity="0.65"/>')
            doc.add(f'<line x1="0" y1="685" x2="{W}" y2="685" stroke="{S.hx(near)}" stroke-width="7"/>')
            for px in range(80, W, 190):
                doc.add(f'<rect x="{px - 6}" y="670" width="12" height="125" fill="{S.hx(near)}"/>')
                doc.glow(px, 666, 26, glow, 0.65)
            doc.add(f'<path d="M0,165 Q480,235 960,175 Q1440,235 1920,165" fill="none" stroke="{S.hx(near)}" stroke-width="3"/>')
            for lx in range(120, W, 160):
                ly = 175 + 48 * abs(math.sin(lx / 305.0))
                doc.glow(lx, ly, 24, glow, 0.72)
                doc.add(f'<circle cx="{lx}" cy="{ly:.1f}" r="5.5" fill="#fff7d4"/>')
        elif sub == "river":
            # Grassy riverbank levee + red truss railway viaduct across distance
            doc.add(f'<rect x="0" y="510" width="{W}" height="18" fill="{S.hx(acc)}" opacity="0.88"/>')
            for px in range(80, W, 150):
                doc.add(f'<rect x="{px - 7}" y="526" width="14" height="65" fill="{S.hx(mid)}"/>')
            doc.add(f'<path d="M0,745 Q480,712 960,730 Q1440,745 1920,718 L1920,{ground} L0,{ground} Z" fill="{S.hx(mid)}" opacity="0.9"/>')
        elif sub == "waterfall":
            # Dramatic cliff gorge framing a glowing mist waterfall
            doc.add(f'<path d="M0,250 L490,340 L630,{hy + 15} L0,{hy + 15} Z" fill="{S.hx(mid)}"/>')
            doc.add(f'<path d="M{W},235 L1380,330 L1240,{hy + 15} L{W},{hy + 15} Z" fill="{S.hx(mid)}"/>')
            wf_g = doc.lin_grad([(0.0, (245, 250, 255), 0.92), (1.0, glow, 0.58)])
            doc.add(f'<rect x="780" y="325" width="210" height="{hy - 305:.1f}" rx="20" fill="{wf_g}" opacity="0.86"/>')
            doc.add(f'<ellipse cx="885" cy="{hy + 12:.1f}" rx="260" ry="38" fill="#fffaf4" opacity="0.45" filter="url(#b_sm)"/>')
        else:
            # "coast": 3 compositions + distant sailboats, gulls & shoreline railing
            city_g = doc.lin_grad([(0.0, far, 0.92), (1.0, S.mix(far, glow, 0.2), 0.62)])
            if v == 1:
                doc.add(f'<path d="M-20,{hy + 10} C180,455 390,475 560,{hy + 10} Z" fill="{city_g}"/>')
                doc.add(f'<path d="M1360,{hy + 10} C1520,465 1740,425 1940,{hy + 10} Z" fill="{S.hx(mid)}"/>')
            elif v == 2:
                doc.add(f'<path d="M180,{hy + 8} Q460,465 780,{hy + 8} Z" fill="{city_g}"/>')
                for bx, bw, by in ((1320, 120, 495), (1440, 140, 445), (1580, 110, 480)):
                    doc.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{hy - by + 8}" fill="{city_g}"/>')
            else:
                for bx, bw, by in ((0, 120, 465), (115, 95, 485), (205, 130, 435), (325, 90, 495), (410, 115, 425), (520, 135, 470), (650, 95, 505)):
                    doc.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{hy - by + 8}" fill="{city_g}"/>')
            for sx_c, sc_c in ((1140, 0.85), (1320, 0.65)):
                doc.add(f'<polygon points="{sx_c - 22*sc_c:.1f},{hy:.1f} {sx_c + 22*sc_c:.1f},{hy:.1f} {sx_c + 14*sc_c:.1f},{hy + 9*sc_c:.1f} {sx_c - 14*sc_c:.1f},{hy + 9*sc_c:.1f}" fill="{S.hx(near)}"/>')
                doc.add(f'<polygon points="{sx_c:.1f},{hy - 2:.1f} {sx_c:.1f},{hy - 52*sc_c:.1f} {sx_c + 22*sc_c:.1f},{hy - 8*sc_c:.1f}" fill="{S.hx(pal["cloud_top"])}" opacity="0.88"/>')
        deck_g = doc.lin_grad([(0.0, near, 1.0), (1.0, S.mix(near, (10, 10, 18), 0.5), 1.0)])
        doc.add(f'<rect x="0" y="{ground:.1f}" width="{W}" height="{H - ground:.1f}" fill="{deck_g}"/>')
        if orb_xy:
            doc.add(f'<polygon points="820,{ground:.1f} 1920,{ground:.1f} 1920,{H} 540,{H}" fill="{S.hx(glow)}" opacity="0.08"/>')
        return ground, orb_xy, orb_r

    if family == "urban":
        far_g = doc.lin_grad([(0.0, far, 0.92), (1.0, S.mix(far, glow, 0.25), 0.7)])
        mid_g = doc.lin_grad([(0.0, mid, 1.0), (1.0, S.mix(mid, near, 0.5), 1.0)])
        if sub == "rooftop":
            x = 0
            while x < W:
                bw, bh = r.randint(90, 160), r.randint(155, 345)
                doc.add(f'<rect x="{x}" y="{ground - bh:.1f}" width="{bw}" height="{bh + 12:.1f}" fill="{far_g}"/>')
                x += bw - 10
            doc.add(f'<rect x="190" y="{ground - 220}" width="115" height="105" rx="14" fill="{S.hx(near)}"/>')
            doc.add(f'<line x1="212" y1="{ground - 115}" x2="200" y2="{ground}" stroke="{S.hx(near)}" stroke-width="8"/>')
            doc.add(f'<line x1="282" y1="{ground - 115}" x2="294" y2="{ground}" stroke="{S.hx(near)}" stroke-width="8"/>')
            for ry in (715, 750, 785):
                doc.add(f'<line x1="0" y1="{ry}" x2="{W}" y2="{ry}" stroke="{S.hx(glow)}" stroke-width="2.5" opacity="0.58"/>')
            for rx in range(60, W, 160):
                doc.add(f'<line x1="{rx}" y1="705" x2="{rx}" y2="{ground}" stroke="{S.hx(near)}" stroke-width="5"/>')
        elif sub == "station":
            doc.add(f'<path d="M-20,{ground} L440,625 L920,730 L1460,610 L1940,745 L1940,{ground} Z" fill="{far_g}"/>')
            doc.add(f'<polygon points="80,355 760,415 760,450 80,412" fill="{S.hx(near)}"/>')
            doc.add(f'<line x1="300" y1="420" x2="300" y2="{ground}" stroke="{S.hx(near)}" stroke-width="14"/>')
            doc.add(f'<line x1="600" y1="438" x2="600" y2="{ground}" stroke="{S.hx(near)}" stroke-width="14"/>')
            doc.add(f'<line x1="0" y1="260" x2="{W}" y2="232" stroke="{S.hx(near)}" stroke-width="3" opacity="0.72"/>')
            doc.add(f'<line x1="0" y1="295" x2="{W}" y2="270" stroke="{S.hx(near)}" stroke-width="2" opacity="0.55"/>')
            doc.add(f'<rect x="1350" y="545" width="260" height="82" rx="10" fill="{S.hx(near)}" stroke="{S.hx(glow)}" stroke-width="3"/>')
            doc.glow(1480, 586, 48, acc, 0.72)
        elif sub == "highway":
            doc.add(f'<path d="M-20,665 Q680,580 1240,655 T1940,615 L1940,{ground} L-20,{ground} Z" fill="{far_g}"/>')
            doc.add(f'<path d="M-20,745 Q620,635 1940,725 L1940,785 L-20,785 Z" fill="{S.hx(mid)}"/>')
            for sx in (240, 660, 1140, 1600):
                doc.add(f'<path d="M{sx},{ground} L{sx},460 Q{sx},425 {sx + 48},425" fill="none" stroke="{S.hx(near)}" stroke-width="6"/>')
                doc.glow(sx + 52, 435, 95, glow, 0.72)
        elif sub in ("plaza", "lantern_street"):
            for side, bx0 in ((-1, 80), (-1, 290), (1, 1460), (1, 1680)):
                bh = r.randint(240, 380)
                by = ground - bh
                doc.add(f'<rect x="{bx0}" y="{by}" width="185" height="{bh + 15}" fill="{mid_g}"/>')
                doc.add(f'<rect x="{bx0 + 35}" y="{by + 45}" width="115" height="90" rx="6" fill="{S.hx(glow)}" opacity="0.45"/>')
            if sub == "lantern_street":
                doc.add(f'<path d="M120,250 Q960,360 1800,250" fill="none" stroke="{S.hx(near)}" stroke-width="3.5"/>')
                for lx in range(280, 1700, 190):
                    ly = 265 + 75 * (1 - ((lx - 960) / 840.0) ** 2)
                    doc.glow(lx, ly + 22, 52, acc, 0.78)
                    doc.add(f'<ellipse cx="{lx}" cy="{ly + 20:.1f}" rx="18" ry="24" fill="{S.hx(acc)}"/>')
            else:
                # Grand illuminated clocktower spire on left/right + plaza fountain
                doc.add(f'<rect x="330" y="295" width="110" height="495" fill="{S.hx(mid)}"/>')
                doc.add(f'<polygon points="320,295 385,185 450,295" fill="{S.hx(near)}"/>')
                doc.glow(385, 365, 68, glow, 0.8)
                doc.add(f'<circle cx="385" cy="365" r="28" fill="#fff7dc"/>')
        else:
            x = 0
            while x < W:
                bw, bh = r.randint(85, 155), r.randint(155, 320)
                doc.add(f'<rect x="{x}" y="{ground - bh:.1f}" width="{bw}" height="{bh + 12:.1f}" fill="{far_g}"/>')
                x += bw - 12
            x = 20
            while x < W:
                bw, bh = r.randint(90, 145), r.randint(115, 275)
                by = ground - bh
                doc.add(f'<rect x="{x}" y="{by:.1f}" width="{bw}" height="{bh + 15:.1f}" fill="{mid_g}"/>')
                doc.add(f'<rect x="{x + bw - 5}" y="{by:.1f}" width="5" height="{bh + 15:.1f}" fill="{S.hx(glow)}" opacity="0.32"/>')
                for wy in range(int(by) + 18, int(ground) - 18, 22):
                    for wx in range(x + 14, x + bw - 18, 20):
                        if r.random() < 0.34:
                            doc.add(f'<rect x="{wx}" y="{wy}" width="7" height="9" rx="1" fill="{S.hx(glow)}" opacity="0.72"/>')
                x += bw + r.randint(10, 32)
            # Streetlamps & overhead utility wires for anime city-pop depth
            doc.add(f'<path d="M0,330 Q960,405 1920,330" fill="none" stroke="{S.hx(near)}" stroke-width="2.4" opacity="0.48"/>')
            for sx_u in (240, 1680):
                doc.add(f'<line x1="{sx_u}" y1="{ground}" x2="{sx_u}" y2="495" stroke="{S.hx(near)}" stroke-width="6"/>')
                doc.glow(sx_u + (34 if sx_u < 960 else -34), 502, 56, glow, 0.72)
                doc.add(f'<line x1="{sx_u}" y1="498" x2="{sx_u + (36 if sx_u < 960 else -36)}" y2="498" stroke="{S.hx(near)}" stroke-width="4.5"/>')
        doc.add(f'<rect x="0" y="{ground:.1f}" width="{W}" height="{H - ground:.1f}" fill="{S.hx(near)}"/>')
        return ground, orb_xy, orb_r

    if family == "snow":
        far_g = doc.lin_grad([(0.0, S.mix(far, (235, 242, 250), 0.45), 0.95), (1.0, (226, 236, 246), 0.85)])
        doc.add(f'<path d="M-20,{ground} C260,460 580,470 920,565 C1240,460 1580,450 1940,545 L1940,{ground} Z" fill="{far_g}"/>')
        if sub == "town":
            for hx0, hs in ((220, 1.0), (430, 0.82), (1490, 0.88), (1685, 1.05)):
                hw, hh = 95 * hs, 88 * hs
                doc.add(f'<rect x="{hx0 - hw:.1f}" y="{ground - hh:.1f}" width="{hw * 2:.1f}" height="{hh + 20:.1f}" fill="{S.hx(mid)}"/>')
                doc.add(f'<rect x="{hx0 + hw*0.35:.1f}" y="{ground - hh - 62 * hs:.1f}" width="{16*hs:.1f}" height="{32*hs:.1f}" fill="{S.hx(near)}"/>')
                doc.add(f'<circle cx="{hx0 + hw*0.42:.1f}" cy="{ground - hh - 76 * hs:.1f}" r="{10*hs:.1f}" fill="#ffffff" opacity="0.45"/>')
                doc.add(f'<polygon points="{hx0 - hw - 18:.1f},{ground - hh:.1f} {hx0},{ground - hh - 74 * hs:.1f} {hx0 + hw + 18:.1f},{ground - hh:.1f}" fill="#f6f9ff"/>')
                doc.glow(hx0, ground - hh * 0.5, 42 * hs, glow, 0.78)
                doc.add(f'<rect x="{hx0 - 18 * hs:.1f}" y="{ground - hh * 0.65:.1f}" width="{36 * hs:.1f}" height="{34 * hs:.1f}" rx="4" fill="#ffe6a2"/>')
        else:
            for tx in (180, 310, 1600, 1740):
                doc.add(f'<polygon points="{tx},465 {tx - 65},{ground} {tx + 65},{ground}" fill="{S.hx(mid)}"/>')
                doc.add(f'<polygon points="{tx},465 {tx - 38},590 {tx + 38},590" fill="#f6f9ff" opacity="0.92"/>')
            for sx_l in (490, 1430):
                doc.add(f'<line x1="{sx_l}" y1="{ground}" x2="{sx_l}" y2="615" stroke="{S.hx(near)}" stroke-width="5"/>')
                doc.glow(sx_l, 610, 44, glow, 0.72)
        snow_g = doc.lin_grad([(0.0, (236, 244, 252), 1.0), (1.0, S.mix(mid, (216, 226, 242), 0.6), 1.0)])
        doc.add(f'<path d="M-20,{ground + 18:.1f} Q480,{ground - 36:.1f} 960,{ground - 12:.1f} Q1440,{ground + 14:.1f} 1940,{ground - 24:.1f} L1940,{H} L-20,{H} Z" fill="{snow_g}"/>')
        return ground, orb_xy, orb_r

    if family == "mountain":
        far_g = doc.lin_grad([(0.0, far, 0.92), (1.0, S.mix(far, glow, 0.25), 0.55)])
        mid_g = doc.lin_grad([(0.0, mid, 0.98), (1.0, S.mix(mid, near, 0.4), 1.0)])
        if sub == "aurora":
            for _ in range(55):
                doc.add(f'<circle cx="{r.uniform(25, W-25):.1f}" cy="{r.uniform(25, 420):.1f}" r="{r.uniform(1.0, 2.3):.1f}" fill="#f0faff" opacity="0.78"/>')
            aur_g = doc.lin_grad([(0.0, glow, 0.0), (0.5, acc, 0.36), (1.0, (112, 236, 188), 0.12)])
            doc.add(f'<path d="M-40,260 C340,120 680,310 1040,165 C1360,65 1680,225 1960,130 L1960,295 C1660,360 1340,210 1020,315 C660,415 320,255 -40,360 Z" fill="{aur_g}" filter="url(#b_md)"/>')
            doc.add(f'<path d="M-20,{ground} L280,505 L560,625 L920,465 L1280,610 L1640,480 L1940,620 L1940,{ground} Z" fill="{S.hx(near)}"/>')
        elif sub == "desert":
            d1 = doc.lin_grad([(0.0, S.mix(glow, acc, 0.38), 1.0), (1.0, mid, 1.0)])
            doc.add(f'<path d="M-20,{ground} Q420,515 880,625 T1940,545 L1940,{ground} Z" fill="{d1}"/>')
            doc.add(f'<path d="M-20,{ground + 20} Q560,605 1120,695 T1940,645 L1940,{ground + 20} Z" fill="{mid_g}"/>')
        elif sub == "canyon":
            doc.add(f'<polygon points="-20,310 480,395 690,{ground} -20,{ground}" fill="{mid_g}"/>')
            doc.add(f'<polygon points="{W + 20},275 1420,375 1210,{ground} {W + 20},{ground}" fill="{S.hx(near)}"/>')
        else:
            # cloudsea or terraces
            doc.add(f'<path d="M-20,{ground} C240,470 540,455 880,575 C1220,445 1580,450 1940,565 L1940,{ground} Z" fill="{far_g}"/>')
            if sub == "terraces":
                for ty, amp in ((635, 22), (685, 26), (735, 30)):
                    doc.add(f'<path d="M-20,{ty + 18} Q480,{ty - amp} 960,{ty} Q1440,{ty + amp} 1940,{ty - 12} L1940,{ground + 15} L-20,{ground + 15} Z" fill="{S.hx(S.mix(mid, glow, 0.22))}" stroke="{S.hx(glow)}" stroke-width="2" opacity="0.82"/>')
            else:
                doc.add('<g opacity="0.62" filter="url(#b_sm)">')
                doc.add(f'<ellipse cx="520" cy="645" rx="460" ry="42" fill="{S.hx(pal["cloud_top"])}"/>')
                doc.add(f'<ellipse cx="1410" cy="665" rx="510" ry="46" fill="{S.hx(pal["cloud_top"])}"/>')
                doc.add('</g>')
        near_g = doc.lin_grad([(0.0, near, 1.0), (1.0, S.mix(near, (12, 14, 24), 0.45), 1.0)])
        doc.add(f'<path d="M-20,{ground + 10:.1f} Q480,{ground - 28:.1f} 960,{ground - 8:.1f} Q1440,{ground + 12:.1f} 1940,{ground - 18:.1f} L1940,{H} L-20,{H} Z" fill="{near_g}"/>')
        return ground, orb_xy, orb_r

    # family == "garden": bamboo / lavender / blossom / autumn / meadow
    far_g = doc.lin_grad([(0.0, far, 0.92), (1.0, S.mix(far, glow, 0.25), 0.55)])
    mid_g = doc.lin_grad([(0.0, mid, 0.98), (1.0, S.mix(mid, near, 0.4), 1.0)])
    doc.add(f'<path d="M-20,{ground} C240,510 540,490 880,585 C1220,480 1580,485 1940,580 L1940,{ground} Z" fill="{far_g}"/>')
    doc.add(f'<path d="M-20,{ground} C320,585 680,625 1040,585 C1400,545 1700,605 1940,635 L1940,{ground + 20} L-20,{ground + 20} Z" fill="{mid_g}"/>')
    if sub == "bamboo":
        for bx in (130, 210, 295, 1625, 1715, 1795):
            lean = r.uniform(-22, 22)
            doc.add(f'<line x1="{bx}" y1="{ground + 20}" x2="{bx + lean:.1f}" y2="20" stroke="{S.hx(near)}" stroke-width="{r.uniform(11, 17):.1f}" opacity="0.86"/>')
    elif sub == "lavender":
        for k in range(-5, 6):
            doc.add(f'<line x1="{960 + k * 70}" y1="680" x2="{960 + k * 235}" y2="{H}" stroke="#8c5dc8" stroke-width="{8 + abs(k) * 2}" opacity="0.72"/>')
    elif sub == "blossom":
        for tx in (210, 1710):
            doc.add(f'<circle cx="{tx}" cy="{ground - 155:.1f}" r="115" fill="#f7b2c8" opacity="0.45" filter="url(#b_sm)"/>')
            doc.add(f'<circle cx="{tx}" cy="{ground - 165:.1f}" r="88" fill="#ffc4d6" opacity="0.82"/>')
    elif sub == "autumn":
        for tx in (235, 1685):
            doc.add(f'<rect x="{tx - 14}" y="{ground - 155:.1f}" width="28" height="165" fill="{S.hx(near)}"/>')
            doc.add(f'<circle cx="{tx}" cy="{ground - 175:.1f}" r="96" fill="{S.hx(acc)}" opacity="0.86"/>')
            doc.add(f'<circle cx="{tx - 58}" cy="{ground - 135:.1f}" r="66" fill="{S.hx(glow)}" opacity="0.72"/>')
    elif v == 1:
        # Solo spreading tree silhouette + wooden country fence
        doc.add(f'<rect x="335" y="{ground - 185:.1f}" width="26" height="195" fill="{S.hx(near)}"/>')
        doc.add(f'<circle cx="348" cy="{ground - 205:.1f}" r="102" fill="{S.hx(mid)}"/>')
        doc.add(f'<line x1="0" y1="{ground - 36:.1f}" x2="{W}" y2="{ground - 36:.1f}" stroke="{S.hx(near)}" stroke-width="5" opacity="0.7"/>')
    else:
        # Park lamp & meadow wildflower clusters
        doc.add(f'<line x1="260" y1="{ground}" x2="260" y2="565" stroke="{S.hx(near)}" stroke-width="5.5"/>')
        doc.glow(260, 560, 46, glow, 0.68)
        for fx_g, fy_g in ((180, ground + 25), (340, ground + 42), (1560, ground + 34), (1710, ground + 20)):
            doc.add(f'<circle cx="{fx_g}" cy="{fy_g}" r="8" fill="{S.hx(acc)}" opacity="0.82"/><circle cx="{fx_g}" cy="{fy_g}" r="3.5" fill="#fff7d6"/>')
    near_g = doc.lin_grad([(0.0, near, 1.0), (1.0, S.mix(near, (12, 14, 24), 0.45), 1.0)])
    doc.add(f'<path d="M-20,{ground + 10:.1f} Q480,{ground - 28:.1f} 960,{ground - 8:.1f} Q1440,{ground + 12:.1f} 1940,{ground - 18:.1f} L1940,{H} L-20,{H} Z" fill="{near_g}"/>')
    return ground, orb_xy, orb_r


def _draw_modern_person(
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
    mirror_plane: Optional[float] = None,
    lean_dir: int = 0,
    is_close: bool = False,
) -> None:
    scale_role = {"child": 0.68, "father": 1.06, "mother": 0.96, "grandma": 0.90, "grandpa": 0.93}.get(role, 1.0)
    h *= scale_role
    r = h * 0.088
    sit_shift = h * 0.20 if pose == "sit" else (-h * 0.08 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift

    # Anchor coordinates relative to height h
    lean_x = lean_dir * (r * (0.45 if pose == "hug" else (0.28 if pose == "lean" else 0.0)))
    leg_top = fy - h * 0.44
    torso_top = fy - h * 0.72
    head_cx = cx + lean_x
    head_cy = torso_top - r * 1.48

    is_fem = role in ("girl", "mother", "grandma")
    prng = random.Random((seed & 0xFFFF) + (11 if is_fem else 23))
    hair_col = prng.choice(HAIR_BANK) if role not in ("grandma", "grandpa") else (196, 200, 212)
    coat_col = prng.choice(COAT_BANK)
    top_col = prng.choice(TOP_BANK)
    hair_style = prng.choice(("long", "bob", "ponytail", "twin")) if is_fem else "short"
    has_scarf = (seed % 3 == 0) and not sil
    scarf_col = pal["acc"] if is_fem else S.mix(pal["acc"], pal["glow"], 0.45)
    pant_col = (42, 46, 68)
    skin_top, skin_bot = (255, 230, 214), (240, 198, 174)
    if sil:
        coat_col = top_col = pant_col = hair_col = skin_top = skin_bot = pal["near"]

    rim = None if sil else pal["rim"]
    hx_coat = S.hx(coat_col)
    coat_grad = doc.lin_grad([(0.0, coat_col, 1.0), (1.0, S.mix(coat_col, (20, 24, 38), 0.34), 1.0)], 0, 0, 0.3, 1)

    if mirror_plane is not None and not sil:
        doc.add(f'<ellipse cx="{cx:.1f}" cy="{mirror_plane + 18:.1f}" rx="{h*0.11:.1f}" ry="{h*0.03:.1f}" fill="{hx_coat}" opacity="0.22" filter="url(#b_sm)"/>')

    doc.add("<g>")
    # 1. Back hair for feminine roles (long / bob / ponytail / twin)
    if is_fem:
        if hair_style == "bob":
            doc.add(
                f'<path d="M{head_cx - r*1.08:.1f},{head_cy - r*0.28:.1f} '
                f'C{head_cx - r*1.42:.1f},{head_cy + r*0.55:.1f} {head_cx - r*1.40:.1f},{head_cy + r*1.45:.1f} {head_cx - r*1.12:.1f},{head_cy + r*1.75:.1f} '
                f'L{head_cx + r*1.12:.1f},{head_cy + r*1.75:.1f} C{head_cx + r*1.40:.1f},{head_cy + r*1.45:.1f} {head_cx + r*1.42:.1f},{head_cy + r*0.55:.1f} {head_cx + r*1.08:.1f},{head_cy - r*0.28:.1f} Z" fill="{S.hx(hair_col)}"/>'
            )
        elif hair_style == "ponytail":
            doc.add(f'<path d="M{head_cx + r*0.65:.1f},{head_cy - r*0.2:.1f} C{head_cx + r*1.65:.1f},{head_cy + r*0.4:.1f} {head_cx + r*1.82:.1f},{head_cy + r*2.1:.1f} {head_cx + r*1.32:.1f},{head_cy + r*3.1:.1f} C{head_cx + r*1.05:.1f},{head_cy + r*2.0:.1f} {head_cx + r*1.0:.1f},{head_cy + r*0.8:.1f} {head_cx + r*0.5:.1f},{head_cy + r*0.1:.1f} Z" fill="{S.hx(hair_col)}"/>')
        elif hair_style == "twin":
            for sx_t in (-1, 1):
                doc.add(f'<path d="M{head_cx + sx_t*r*0.85:.1f},{head_cy + r*0.1:.1f} C{head_cx + sx_t*r*1.65:.1f},{head_cy + r*0.7:.1f} {head_cx + sx_t*r*1.72:.1f},{head_cy + r*2.4:.1f} {head_cx + sx_t*r*1.22:.1f},{head_cy + r*3.2:.1f} C{head_cx + sx_t*r*0.95:.1f},{head_cy + r*2.1:.1f} {head_cx + sx_t*r*0.9:.1f},{head_cy + r*0.9:.1f} {head_cx + sx_t*r*0.7:.1f},{head_cy + r*0.3:.1f} Z" fill="{S.hx(hair_col)}"/>')
        else:
            doc.add(
                f'<path d="M{head_cx - r*1.08:.1f},{head_cy - r*0.28:.1f} '
                f'C{head_cx - r*1.58:.1f},{head_cy + r*0.92:.1f} {head_cx - r*1.75:.1f},{head_cy + r*2.65:.1f} {head_cx - r*1.45:.1f},{head_cy + r*4.0:.1f} '
                f'C{head_cx - r*0.6:.1f},{head_cy + r*4.2:.1f} {head_cx + r*0.7:.1f},{head_cy + r*4.0:.1f} {head_cx + r*1.25:.1f},{head_cy + r*3.3:.1f} '
                f'C{head_cx + r*1.32:.1f},{head_cy + r*1.8:.1f} {head_cx + r*1.25:.1f},{head_cy + r*0.6:.1f} {head_cx + r*1.05:.1f},{head_cy - r*0.28:.1f} Z" '
                f'fill="{S.hx(hair_col)}"/>'
            )

    # 2. Legs / Skirt
    stride = h * 0.06 if pose == "walk" else 0.0
    if is_fem:
        doc.add(f'<rect x="{cx - r*0.78:.1f}" y="{fy - h*0.18:.1f}" width="{r*0.50:.1f}" height="{h*0.17:.1f}" rx="4" fill="{S.hx(skin_bot)}"/>')
        doc.add(f'<rect x="{cx + r*0.28:.1f}" y="{fy - h*0.18:.1f}" width="{r*0.50:.1f}" height="{h*0.17:.1f}" rx="4" fill="{S.hx(skin_bot)}"/>')
        doc.add(f'<ellipse cx="{cx - r*0.55:.1f}" cy="{fy:.1f}" rx="{r*0.56:.1f}" ry="{r*0.28:.1f}" fill="#f6f3ef"/>')
        doc.add(f'<ellipse cx="{cx + r*0.55:.1f}" cy="{fy:.1f}" rx="{r*0.56:.1f}" ry="{r*0.28:.1f}" fill="#f6f3ef"/>')
        sk_col = S.mix(coat_col, (32, 42, 68), 0.38) if not sil else coat_col
        doc.add(f'<path d="M{cx - r*1.12:.1f},{leg_top:.1f} L{cx - r*1.82:.1f},{fy - h*0.16:.1f} Q{cx:.1f},{fy - h*0.13:.1f} {cx + r*1.80:.1f},{fy - h*0.16:.1f} L{cx + r*1.12:.1f},{leg_top:.1f} Z" fill="{S.hx(sk_col)}"/>')
    else:
        doc.add(f'<path d="M{cx - r*1.0:.1f},{leg_top:.1f} L{cx - r*1.12 - stride:.1f},{fy - 4:.1f} L{cx - r*0.22 - stride:.1f},{fy - 4:.1f} L{cx:.1f},{leg_top + h*0.14:.1f} L{cx + r*0.22 + stride:.1f},{fy - 4:.1f} L{cx + r*1.12 + stride:.1f},{fy - 4:.1f} L{cx + r*1.0:.1f},{leg_top:.1f} Z" fill="{S.hx(pant_col)}"/>')
        doc.add(f'<ellipse cx="{cx - r*0.64 - stride:.1f}" cy="{fy:.1f}" rx="{r*0.60:.1f}" ry="{r*0.29:.1f}" fill="#f6f3ef"/>')
        doc.add(f'<ellipse cx="{cx + r*0.64 + stride:.1f}" cy="{fy:.1f}" rx="{r*0.60:.1f}" ry="{r*0.29:.1f}" fill="#f6f3ef"/>')

    # 3. Smoothly connected rounded shoulders + torso shirt + open jacket
    doc.add(
        f'<path d="M{head_cx - r*1.45:.1f},{torso_top + r*0.35:.1f} '
        f'C{head_cx - r*1.05:.1f},{torso_top + r*0.04:.1f} {head_cx - r*0.5:.1f},{torso_top:.1f} {head_cx:.1f},{torso_top:.1f} '
        f'C{head_cx + r*0.5:.1f},{torso_top:.1f} {head_cx + r*1.05:.1f},{torso_top + r*0.04:.1f} {head_cx + r*1.45:.1f},{torso_top + r*0.35:.1f} '
        f'L{cx + r*1.22:.1f},{leg_top + r*0.4:.1f} L{cx - r*1.22:.1f},{leg_top + r*0.4:.1f} Z" fill="{S.hx(top_col)}"/>'
    )
    doc.add(
        f'<path d="M{head_cx - r*0.50:.1f},{torso_top:.1f} C{head_cx - r*1.25:.1f},{torso_top + r*0.06:.1f} {head_cx - r*1.75:.1f},{torso_top + r*0.45:.1f} {head_cx - r*1.90:.1f},{torso_top + r*1.4:.1f} '
        f'C{cx - r*2.05:.1f},{leg_top:.1f} {cx - r*1.95:.1f},{leg_top + r*1.1:.1f} {cx - r*1.70:.1f},{leg_top + r*1.65:.1f} '
        f'L{cx - r*0.48:.1f},{leg_top + r*1.55:.1f} Z" fill="{coat_grad}"/>'
    )
    doc.add(
        f'<path d="M{head_cx + r*0.50:.1f},{torso_top:.1f} C{head_cx + r*1.25:.1f},{torso_top + r*0.06:.1f} {head_cx + r*1.75:.1f},{torso_top + r*0.45:.1f} {head_cx + r*1.90:.1f},{torso_top + r*1.4:.1f} '
        f'C{cx + r*2.05:.1f},{leg_top:.1f} {cx + r*1.95:.1f},{leg_top + r*1.1:.1f} {cx + r*1.70:.1f},{leg_top + r*1.65:.1f} '
        f'L{cx + r*0.48:.1f},{leg_top + r*1.55:.1f} Z" fill="{coat_grad}"/>'
    )
    if has_scarf:
        doc.add(f'<path d="M{head_cx - r*0.78:.1f},{torso_top - r*0.05:.1f} Q{head_cx:.1f},{torso_top + r*0.55:.1f} {head_cx + r*0.78:.1f},{torso_top - r*0.05:.1f} L{head_cx + r*0.72:.1f},{torso_top + r*0.58:.1f} Q{head_cx:.1f},{torso_top + r*1.05:.1f} {head_cx - r*0.72:.1f},{torso_top + r*0.58:.1f} Z" fill="{S.hx(scarf_col)}" opacity="0.92"/>')
        doc.add(f'<path d="M{head_cx + r*0.18:.1f},{torso_top + r*0.65:.1f} L{head_cx + r*0.56:.1f},{torso_top + r*2.15:.1f} L{head_cx + r*0.12:.1f},{torso_top + r*2.25:.1f} Z" fill="{S.hx(scarf_col)}" opacity="0.88"/>')
    if rim:
        doc.add(f'<path d="M{head_cx + r*0.64:.1f},{torso_top + r*0.06:.1f} Q{head_cx + r*1.62:.1f},{torso_top + r*0.42:.1f} {cx + r*1.84:.1f},{torso_top + r*2.8:.1f}" fill="none" stroke="{S.hx(rim)}" stroke-width="{max(1.8, r*0.12):.1f}" opacity="0.78" stroke-linecap="round"/>')

    # 4. Expressive arms & held props for EVERY pose (keeping face unobstructed on close shots)
    arm_w = max(8.0, r * 0.62)
    sh_l = (head_cx - r * 1.40, torso_top + r * 0.68)
    sh_r = (head_cx + r * 1.40, torso_top + r * 0.68)

    def _arm(sh, el, ha) -> None:
        doc.add(f'<path d="M{sh[0]:.1f},{sh[1]:.1f} Q{el[0]:.1f},{el[1]:.1f} {ha[0]:.1f},{ha[1]:.1f}" fill="none" stroke="{hx_coat}" stroke-width="{arm_w:.1f}" stroke-linecap="round"/>')
        doc.add(f'<circle cx="{ha[0]:.1f}" cy="{ha[1]:.1f}" r="{r*0.26:.1f}" fill="{S.hx(skin_top)}"/>')

    if prop in ("coffee", "tea") and not sil and not back:
        sgn = 1 if is_fem else -1
        hx_c = cx + sgn * r * 1.05
        hy_c = torso_top + r * 3.1
        _arm(sh_l if sgn < 0 else sh_r, (cx + sgn * r * 2.1, torso_top + r * 2.0), (hx_c + sgn * r * 0.15, hy_c + r * 0.45))
        other_sh, other_sgn = (sh_r, 1) if sgn < 0 else (sh_l, -1)
        _arm(other_sh, (cx + other_sgn * r * 1.75, torso_top + r * 2.0), (cx + other_sgn * r * 1.65, torso_top + r * 3.3))
        S.draw_held_coffee_cup(doc, hx_c, hy_c - r * 0.1)
    elif (pose == "umbrella" or prop == "umbrella") and not sil:
        uh = head_cx + r * 0.35
        uy_dome = head_cy - r * 3.1
        _arm(sh_r, (head_cx + r * 1.6, torso_top + r * 1.6), (uh + r * 0.15, torso_top + r * 2.1))
        _arm(sh_l, (cx - r * 1.85, torso_top + r * 2.0), (cx - r * 1.65, torso_top + r * 3.35))
        doc.add(f'<line x1="{uh:.1f}" y1="{torso_top + r*2.5:.1f}" x2="{uh:.1f}" y2="{uy_dome - r*0.5:.1f}" stroke="#2f3548" stroke-width="{max(2.5, r*0.14):.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{uh - r*4.6:.1f},{uy_dome:.1f} C{uh - r*3.2:.1f},{uy_dome - r*2.8:.1f} {uh + r*3.2:.1f},{uy_dome - r*2.8:.1f} {uh + r*4.6:.1f},{uy_dome:.1f} Q{uh:.1f},{uy_dome - r*0.45:.1f} {uh - r*4.6:.1f},{uy_dome:.1f} Z" fill="#cde3fa" fill-opacity="0.58" stroke="#f0f6ff" stroke-width="2.5"/>')
    elif pose in ("dance", "jump") and not is_close:
        _arm(sh_l, (head_cx - r * 2.4, torso_top - r * 0.2), (head_cx - r * 2.75, torso_top - r * 1.45))
        _arm(sh_r, (head_cx + r * 2.4, torso_top - r * 0.2), (head_cx + r * 2.75, torso_top - r * 1.45))
    elif pose == "wave" and not is_close:
        _arm(sh_l, (cx - r * 1.8, torso_top + r * 2.0), (cx - r * 1.65, torso_top + r * 3.35))
        _arm(sh_r, (head_cx + r * 2.45, torso_top - r * 0.2), (head_cx + r * 2.15, torso_top - r * 1.45))
    elif pose == "hug" and lean_dir != 0:
        in_sh = sh_r if lean_dir > 0 else sh_l
        out_sh = sh_l if lean_dir > 0 else sh_r
        _arm(in_sh, (cx + lean_dir * r * 2.2, torso_top + r * 1.4), (cx + lean_dir * r * 2.55, torso_top + r * 1.1))
        _arm(out_sh, (cx - lean_dir * r * 1.4, torso_top + r * 2.1), (cx + lean_dir * r * 1.1, torso_top + r * 2.4))
    elif pose == "hands" and lean_dir != 0:
        in_sh = sh_r if lean_dir > 0 else sh_l
        out_sh = sh_l if lean_dir > 0 else sh_r
        _arm(in_sh, (cx + lean_dir * r * 1.55, torso_top + r * 2.1), (cx + lean_dir * r * 1.62, torso_top + r * 3.15))
        _arm(out_sh, (cx - lean_dir * r * 1.85, torso_top + r * 2.0), (cx - lean_dir * r * 1.65, torso_top + r * 3.35))
    elif pose == "pray" and not is_close:
        _arm(sh_l, (cx - r * 1.6, torso_top + r * 1.9), (cx - r * 0.15, torso_top + r * 1.55))
        _arm(sh_r, (cx + r * 1.6, torso_top + r * 1.9), (cx + r * 0.15, torso_top + r * 1.55))
    elif pose == "think" and not is_close:
        _arm(sh_l, (cx - r * 1.85, torso_top + r * 2.0), (cx - r * 1.55, torso_top + r * 3.3))
        _arm(sh_r, (cx + r * 1.9, torso_top + r * 1.6), (head_cx + r * 0.55, head_cy + r * 0.95))
    elif pose == "give":
        _arm(sh_l, (cx - r * 1.8, torso_top + r * 2.0), (cx - r * 1.65, torso_top + r * 3.3))
        _arm(sh_r, (cx + r * 2.0, torso_top + r * 1.6), (cx + r * 2.45, torso_top + r * 1.95))
    elif pose == "sit":
        _arm(sh_l, (cx - r * 1.85, torso_top + r * 1.8), (cx - r * 1.15, leg_top + r * 0.15))
        _arm(sh_r, (cx + r * 1.85, torso_top + r * 1.8), (cx + r * 1.15, leg_top + r * 0.15))
    else:
        swing = r * 0.65 if pose == "walk" else 0.0
        _arm(sh_l, (cx - r * 1.85, torso_top + r * 2.0), (cx - r * 1.65 - swing, torso_top + r * 3.35))
        _arm(sh_r, (cx + r * 1.85, torso_top + r * 2.0), (cx + r * 1.65 + swing, torso_top + r * 3.35))

    # 5. Seamless neck overlapping head and collarbone (NO gap!)
    doc.add(f'<path d="M{head_cx - r*0.32:.1f},{head_cy + r*0.62:.1f} L{head_cx + r*0.32:.1f},{head_cy + r*0.62:.1f} L{head_cx + r*0.42:.1f},{torso_top + r*0.42:.1f} Q{head_cx:.1f},{torso_top + r*0.65:.1f} {head_cx - r*0.42:.1f},{torso_top + r*0.42:.1f} Z" fill="{S.hx(skin_bot)}"/>')
    doc.add(f'<path d="M{head_cx - r*0.46:.1f},{torso_top + r*0.18:.1f} Q{head_cx:.1f},{torso_top + r*0.48:.1f} {head_cx + r*0.46:.1f},{torso_top + r*0.18:.1f}" fill="none" stroke="{S.hx(S.mix(top_col, (160,155,150), 0.35))}" stroke-width="2.2"/>')

    # 6. Head & Hair
    if back or sil:
        doc.add(f'<circle cx="{head_cx:.1f}" cy="{head_cy:.1f}" r="{r*1.02:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, head_cx, head_cy, r, face, skin_top, skin_bot, style="modern", iris_col=(44, 52, 74), rim_col=rim)
        doc.add(
            f'<path d="M{head_cx - r*1.10:.1f},{head_cy - r*0.08:.1f} '
            f'C{head_cx - r*1.20:.1f},{head_cy - r*1.20:.1f} {head_cx - r*0.42:.1f},{head_cy - r*1.52:.1f} {head_cx + r*0.04:.1f},{head_cy - r*1.52:.1f} '
            f'C{head_cx + r*0.56:.1f},{head_cy - r*1.52:.1f} {head_cx + r*1.20:.1f},{head_cy - r*1.14:.1f} {head_cx + r*1.10:.1f},{head_cy - r*0.08:.1f} '
            f'C{head_cx + r*0.86:.1f},{head_cy - r*0.48:.1f} {head_cx + r*0.48:.1f},{head_cy - r*0.48:.1f} {head_cx + r*0.16:.1f},{head_cy - r*0.16:.1f} '
            f'C{head_cx - r*0.18:.1f},{head_cy - r*0.58:.1f} {head_cx - r*0.68:.1f},{head_cy - r*0.46:.1f} {head_cx - r*0.92:.1f},{head_cy - r*0.08:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        if rim:
            doc.add(f'<path d="M{head_cx + r*0.52:.1f},{head_cy - r*1.36:.1f} C{head_cx + r*0.98:.1f},{head_cy - r*1.10:.1f} {head_cx + r*1.18:.1f},{head_cy - r*0.54:.1f} {head_cx + r*1.08:.1f},{head_cy - r*0.06:.1f}" fill="none" stroke="{S.hx(rim)}" stroke-width="{max(1.6, r*0.09):.1f}" opacity="0.72" stroke-linecap="round"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("svg_mod", spec, seed, info["n"] + int(look or 0) * 13)
    light = info["light"] if info["light"] in MOD_PAL else "sunset"
    base_pal = MOD_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, h_seed)

    def t(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return S.shift(c, hue_deg, sat_mul)

    pal = {
        "sky": [(o, t(c)) for o, c in base_pal["sky"]],
        "glow": t(base_pal["glow"]),
        "far": t(base_pal["far"]),
        "mid": t(base_pal["mid"]),
        "near": t(base_pal["near"]),
        "acc": t(base_pal["acc"]),
        "water": t(base_pal["water"]),
        "cloud_top": base_pal["cloud_top"],
        "cloud_bot": t(base_pal["cloud_bot"]),
        "rim": base_pal["rim"],
    }

    r_sc = random.Random(h_seed)
    doc = S.SVGDoc(h_seed)
    doc.sky_rect(pal["sky"], 0.1, 0.0, 0.58, 1.0)

    family, sub = G.classify_scene(info, h_seed, look=look)
    frame = str(info["frame"] or "mid").lower()
    if frame == "window" and family == "indoor":
        frame = "mid"
    pos = info["pos"]
    ref_x = 960.0 if pos == "c" else (580.0 if pos == "l" else 1340.0)

    if frame == "hands":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.58"/>')
        S.draw_vector_hands_closeup(doc, "modern", (86, 118, 158), (222, 116, 102), pal["acc"], pal["glow"], (255, 228, 210), (238, 194, 170), info["prop"])
        return S.finish_svg_card(doc, info, "modern", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, 790.0, None, 0.0, h_seed)

    v = G.cycle_variant("svg_mod", spec, seed, info["n"], look, 3)
    if family == "world":
        ground, orb_xy, orb_r = SW.draw_world_svg(doc, "modern", sub, light, frame, pal, r_sc, v)
    else:
        ground, orb_xy, orb_r = _draw_modern_scene(doc, family, sub, light, frame, pal, r_sc, v)
        S.draw_vector_landmark(doc, info["landmark"], pos, info["view"], 585.0 if family == "water" else ground - 165.0,
                               pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "modern")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "modern", r_sc)
    S.draw_ambient_enrichment(doc, "modern", family, light, ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], r_sc, frame, info["front"])

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")
    has_water = (family == "water") or (family == "world" and sub in G.WATER_NEW_WORLDS)
    mirror_y = ground + 12.0 if (frame == "mirror" or has_water) else None

    if frame == "still":
        S.draw_still_life_stage(doc, "modern", ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], info["prop"])
    elif roles:
        fig_h = 260.0 if frame == "far" else (650.0 if frame == "close" else 390.0)
        foot_y = ground + (315.0 if frame == "close" else (140.0 if frame == "mid" else 35.0))
        if pose == "sit" and frame not in ("close", "far"):
            bench_w = 340.0 if len(roles) == 2 else 220.0
            S.draw_sitting_bench(doc, ref_x, foot_y + fig_h * 0.20, bench_w, "modern", pal["near"], pal["acc"], pal["glow"])
        if len(roles) == 2:
            gap = 98.0 if pose == "hug" else (240.0 if pose == "apart" else (112.0 if pose in ("hands", "lean") else 138.0))
            if pose == "hands" and not sil:
                doc.glow(ref_x, foot_y - fig_h * 0.44, 48, pal["glow"], 0.48)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                ld = (1 if idx == 0 else -1) if pose in ("hug", "hands", "lean") else 0
                _draw_modern_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"], mirror_y, lean_dir=ld, is_close=(frame == "close"))
        else:
            _draw_modern_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"], mirror_y, is_close=(frame == "close"))

    if frame == "over":
        S.draw_over_shoulder_foreground(doc, ref_x, pal["near"], pal["glow"])

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "modern", r_sc, has_people=bool(roles and frame != "still"))

    # Subtle foreground bokeh orbs
    doc.add('<g filter="url(#b_sm)">')
    for bx, by, br, op in ((210, 860, 24, 0.20), (1580, 880, 30, 0.18)):
        doc.add(f'<circle cx="{bx}" cy="{by}" r="{br}" fill="{S.hx(pal["glow"])}" opacity="{op}"/>')
    doc.add('</g>')

    return S.finish_svg_card(doc, info, "modern", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, h_seed, water_col=pal["water"])
