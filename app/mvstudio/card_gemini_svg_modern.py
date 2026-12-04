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


def _draw_modern_clouds(doc: S.SVGDoc, pal: Dict[str, Any], r: random.Random) -> None:
    ct, cb = pal["cloud_top"], pal["cloud_bot"]
    cgrad = doc.lin_grad([(0.0, ct, 0.94), (0.55, S.mix(ct, cb, 0.45), 0.88), (1.0, cb, 0.78)])
    # Sculpted cumulonimbus left
    doc.add('<g opacity="0.92">')
    doc.add(f'<path d="M95,388 C108,336 168,312 228,330 C262,274 352,262 408,308 C458,288 518,312 534,358 C574,362 602,388 590,412 C556,428 502,424 456,416 C404,430 338,428 286,416 C220,430 148,426 95,388 Z" fill="{cgrad}"/>')
    doc.add(f'<path d="M134,370 C162,338 208,330 252,344 C288,298 352,292 398,326 C442,310 492,324 514,360" fill="none" stroke="{S.hx(pal["rim"])}" stroke-width="5" opacity="0.68" filter="url(#b_xs)"/>')
    doc.add('</g>')
    # Sculpted towering cumulus right
    doc.add('<g opacity="0.94">')
    doc.add(f'<path d="M1040,408 C1068,364 1132,350 1180,368 C1218,314 1294,296 1350,332 C1392,264 1494,244 1570,292 C1628,262 1706,284 1736,338 C1788,336 1848,364 1862,414 C1800,432 1725,424 1655,416 C1575,432 1475,434 1395,418 C1310,432 1220,430 1150,416 C1105,424 1065,422 1040,408 Z" fill="{cgrad}"/>')
    doc.add(f'<path d="M1180,368 C1218,314 1294,296 1350,332 C1392,264 1494,244 1570,292 C1628,262 1706,284 1736,338" fill="none" stroke="{S.hx(pal["rim"])}" stroke-width="6" opacity="0.74" filter="url(#b_xs)"/>')
    doc.add('</g>')
    # High wispy streaks
    doc.add('<g opacity="0.52" filter="url(#b_xs)">')
    for cx0, cy0 in ((640, 195), (1290, 145)):
        doc.add(f'<path d="M{cx0},{cy0} Q{cx0 + 160},{cy0 - 18} {cx0 + 320},{cy0 - 2} Q{cx0 + 185},{cy0 + 12} {cx0},{cy0} Z" fill="{S.hx(ct)}"/>')
    doc.add('</g>')


def _draw_modern_scene(
    doc: S.SVGDoc,
    family: str,
    sub: str,
    light: str,
    frame: str,
    pal: Dict[str, Any],
    r: random.Random,
) -> Tuple[float, Optional[Tuple[float, float]], float]:
    hy = 585.0
    ground = 790.0
    sky_top = pal["sky"][0][1]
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
        ox = 1445.0 if r.random() < 0.7 else 480.0
        oy = 515.0 if light == "sunset" else 440.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 360, glow, 0.92, core=(255, 255, 255))
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="84" fill="#fff8d6"/>')
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="70" fill="#ffffff" opacity="0.92"/>')
        doc.add(f'<circle cx="{ox - 210:.1f}" cy="{oy - 110:.1f}" r="22" fill="{S.hx(glow)}" opacity="0.14"/>')
        doc.add(f'<circle cx="{ox - 315:.1f}" cy="{oy - 165:.1f}" r="13" fill="{S.hx(acc)}" opacity="0.18"/>')
    elif light == "night":
        ox, oy = 1480.0, 230.0
        orb_xy = (ox, oy)
        orb_r = 66.0
        for _ in range(36):
            doc.add(f'<circle cx="{r.uniform(30, W-30):.1f}" cy="{r.uniform(30, 360):.1f}" r="{r.uniform(1.0, 2.2):.1f}" fill="#fffbe8" opacity="{r.uniform(0.35, 0.9):.2f}"/>')
        doc.glow(ox, oy, 230, glow, 0.75)
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="62" fill="#fffbe6"/>')
    elif light == "day":
        ox, oy = 1420.0, 210.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 250, glow, 0.78)

    if family == "indoor":
        wall = S.mix(mid, near, 0.55)
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
        # Large window revealing scenic sky + clouds + sun/moon
        doc.add(f'<rect x="250" y="95" width="1420" height="585" rx="14" fill="{doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])}" stroke="{S.hx(near)}" stroke-width="14"/>')
        if orb_xy:
            doc.glow(min(1550, max(350, orb_xy[0])), min(520, max(180, orb_xy[1])), 165, glow, 0.75)
        doc.add(f'<line x1="960" y1="95" x2="960" y2="680" stroke="{S.hx(near)}" stroke-width="10"/>')
        doc.add(f'<line x1="250" y1="390" x2="1670" y2="390" stroke="{S.hx(near)}" stroke-width="6" opacity="0.8"/>')
        # Floor & warm indoor pendant lamp
        doc.add(f'<rect x="0" y="{ground - 20:.1f}" width="{W}" height="{H - ground + 20:.1f}" fill="{S.hx(near)}"/>')
        doc.add(f'<rect x="250" y="675" width="1420" height="22" fill="{S.hx(S.mix(mid, glow, 0.25))}"/>')
        if sub == "cafe":
            doc.glow(360, 195, 130, (255, 224, 156), 0.55)
            doc.add(f'<line x1="360" y1="0" x2="360" y2="170" stroke="{S.hx(near)}" stroke-width="4"/>')
            doc.add(f'<path d="M322,192 L398,192 L380,162 L340,162 Z" fill="{S.hx(acc)}"/>')
        return ground, orb_xy, orb_r

    if light != "night":
        _draw_modern_clouds(doc, pal, r)

    if family == "water":
        w_grad = doc.lin_grad([
            (0.0, S.mix(water, glow, 0.48), 1.0),
            (0.32, water, 1.0),
            (1.0, S.mix(near, water, 0.35), 1.0),
        ])
        doc.add(f'<rect x="0" y="{hy:.1f}" width="{W}" height="{ground - hy + 20:.1f}" fill="{w_grad}"/>')
        # Sun/moon glitter column on ocean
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
        # Distant skyline across bay if urban coastal feel, or soft islands
        city_g = doc.lin_grad([(0.0, far, 0.92), (1.0, S.mix(far, glow, 0.2), 0.62)])
        for bx, bw, by in ((0, 120, 465), (115, 95, 485), (205, 130, 435), (325, 90, 495), (410, 115, 425), (520, 135, 470), (650, 95, 505)):
            doc.add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{hy - by + 8}" fill="{city_g}"/>')
        # Midground promenade deck
        deck_g = doc.lin_grad([(0.0, near, 1.0), (1.0, S.mix(near, (10, 10, 18), 0.5), 1.0)])
        doc.add(f'<rect x="0" y="{ground:.1f}" width="{W}" height="{H - ground:.1f}" fill="{deck_g}"/>')
        if orb_xy:
            doc.add(f'<polygon points="820,{ground:.1f} 1920,{ground:.1f} 1920,{H} 540,{H}" fill="{S.hx(glow)}" opacity="0.08"/>')
        return ground, orb_xy, orb_r

    if family == "urban":
        # Atmospheric skyline towers
        far_g = doc.lin_grad([(0.0, far, 0.92), (1.0, S.mix(far, glow, 0.25), 0.7)])
        mid_g = doc.lin_grad([(0.0, mid, 1.0), (1.0, S.mix(mid, near, 0.5), 1.0)])
        x = 0
        while x < W:
            bw = r.randint(85, 155)
            bh = r.randint(155, 320)
            doc.add(f'<rect x="{x}" y="{ground - bh:.1f}" width="{bw}" height="{bh + 12:.1f}" fill="{far_g}"/>')
            x += bw - 12
        x = 20
        while x < W:
            bw = r.randint(90, 145)
            bh = r.randint(115, 275)
            by = ground - bh
            doc.add(f'<rect x="{x}" y="{by:.1f}" width="{bw}" height="{bh + 15:.1f}" fill="{mid_g}"/>')
            doc.add(f'<rect x="{x + bw - 5}" y="{by:.1f}" width="5" height="{bh + 15:.1f}" fill="{S.hx(glow)}" opacity="0.32"/>')
            for wy in range(int(by) + 18, int(ground) - 18, 22):
                for wx in range(x + 14, x + bw - 18, 20):
                    if r.random() < 0.34:
                        doc.add(f'<rect x="{wx}" y="{wy}" width="7" height="9" rx="1" fill="{S.hx(glow)}" opacity="0.72"/>')
            x += bw + r.randint(10, 32)
        doc.add(f'<rect x="0" y="{ground:.1f}" width="{W}" height="{H - ground:.1f}" fill="{S.hx(near)}"/>')
        return ground, orb_xy, orb_r

    if family == "snow":
        far_g = doc.lin_grad([(0.0, S.mix(far, (235, 242, 250), 0.45), 0.95), (1.0, (226, 236, 246), 0.85)])
        doc.add(f'<path d="M-20,{ground} C260,460 580,470 920,565 C1240,460 1580,450 1940,545 L1940,{ground} Z" fill="{far_g}"/>')
        snow_g = doc.lin_grad([(0.0, (236, 244, 252), 1.0), (1.0, S.mix(mid, (216, 226, 242), 0.6), 1.0)])
        doc.add(f'<path d="M-20,{ground + 18:.1f} Q480,{ground - 36:.1f} 960,{ground - 12:.1f} Q1440,{ground + 14:.1f} 1940,{ground - 24:.1f} L1940,{H} L-20,{H} Z" fill="{snow_g}"/>')
        return ground, orb_xy, orb_r

    # Mountain / Garden lush rolling hills
    far_g = doc.lin_grad([(0.0, far, 0.92), (1.0, S.mix(far, glow, 0.25), 0.55)])
    mid_g = doc.lin_grad([(0.0, mid, 0.98), (1.0, S.mix(mid, near, 0.4), 1.0)])
    doc.add(f'<path d="M-20,{ground} C240,510 540,490 880,585 C1220,480 1580,485 1940,580 L1940,{ground} Z" fill="{far_g}"/>')
    doc.add(f'<path d="M-20,{ground} C320,585 680,625 1040,585 C1400,545 1700,605 1940,635 L1940,{ground + 20} L-20,{ground + 20} Z" fill="{mid_g}"/>')
    near_g = doc.lin_grad([(0.0, near, 1.0), (1.0, S.mix(near, (12, 14, 24), 0.45), 1.0)])
    doc.add(f'<path d="M-20,{ground + 10:.1f} Q480,{ground - 28:.1f} 960,{ground - 8:.1f} Q1440,{ground + 12:.1f} 1940,{ground - 18:.1f} L1940,{H} L-20,{H} Z" fill="{near_g}"/>')
    if family == "garden" and sub == "blossom":
        for tx in (210, 1710):
            doc.add(f'<circle cx="{tx}" cy="{ground - 155:.1f}" r="115" fill="#f7b2c8" opacity="0.45" filter="url(#b_sm)"/>')
            doc.add(f'<circle cx="{tx}" cy="{ground - 165:.1f}" r="88" fill="#ffc4d6" opacity="0.82"/>')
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
) -> None:
    scale_role = {"child": 0.68, "father": 1.06, "mother": 0.96, "grandma": 0.90, "grandpa": 0.93}.get(role, 1.0)
    h *= scale_role
    r = h * 0.088
    sit_shift = h * 0.20 if pose == "sit" else (-h * 0.08 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift

    # Anchor coordinates relative to height h
    leg_top = fy - h * 0.44
    torso_top = fy - h * 0.72
    head_cy = torso_top - r * 1.48

    is_fem = role in ("girl", "mother", "grandma")
    prng = random.Random((seed & 0xFFFF) + (11 if is_fem else 23))
    hair_col = prng.choice(HAIR_BANK) if role not in ("grandma", "grandpa") else (196, 200, 212)
    coat_col = prng.choice(COAT_BANK)
    top_col = prng.choice(TOP_BANK)
    pant_col = (42, 46, 68)
    skin_top, skin_bot = (255, 230, 214), (240, 198, 174)
    if sil:
        coat_col = top_col = pant_col = hair_col = skin_top = skin_bot = pal["near"]

    rim = None if sil else pal["rim"]
    hx_coat = S.hx(coat_col)
    hx_coat2 = S.hx(S.mix(coat_col, (20, 22, 36), 0.32))
    coat_grad = doc.lin_grad([(0.0, coat_col, 1.0), (1.0, S.mix(coat_col, (20, 24, 38), 0.34), 1.0)], 0, 0, 0.3, 1)

    if mirror_plane is not None and not sil:
        # Soft blurred silhouette reflection beneath feet
        doc.add(f'<ellipse cx="{cx:.1f}" cy="{mirror_plane + 18:.1f}" rx="{h*0.11:.1f}" ry="{h*0.03:.1f}" fill="{hx_coat}" opacity="0.22" filter="url(#b_sm)"/>')

    doc.add("<g>")
    # 1. Back hair for girl/long cut
    if is_fem:
        doc.add(
            f'<path d="M{cx - r*1.08:.1f},{head_cy - r*0.28:.1f} '
            f'C{cx - r*1.58:.1f},{head_cy + r*0.92:.1f} {cx - r*1.75:.1f},{head_cy + r*2.65:.1f} {cx - r*1.45:.1f},{head_cy + r*4.0:.1f} '
            f'C{cx - r*0.6:.1f},{head_cy + r*4.2:.1f} {cx + r*0.7:.1f},{head_cy + r*4.0:.1f} {cx + r*1.25:.1f},{head_cy + r*3.3:.1f} '
            f'C{cx + r*1.32:.1f},{head_cy + r*1.8:.1f} {cx + r*1.25:.1f},{head_cy + r*0.6:.1f} {cx + r*1.05:.1f},{head_cy - r*0.28:.1f} Z" '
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
        f'<path d="M{cx - r*1.45:.1f},{torso_top + r*0.35:.1f} '
        f'C{cx - r*1.05:.1f},{torso_top + r*0.04:.1f} {cx - r*0.5:.1f},{torso_top:.1f} {cx:.1f},{torso_top:.1f} '
        f'C{cx + r*0.5:.1f},{torso_top:.1f} {cx + r*1.05:.1f},{torso_top + r*0.04:.1f} {cx + r*1.45:.1f},{torso_top + r*0.35:.1f} '
        f'L{cx + r*1.22:.1f},{leg_top + r*0.4:.1f} L{cx - r*1.22:.1f},{leg_top + r*0.4:.1f} Z" fill="{S.hx(top_col)}"/>'
    )
    doc.add(
        f'<path d="M{cx - r*0.50:.1f},{torso_top:.1f} C{cx - r*1.25:.1f},{torso_top + r*0.06:.1f} {cx - r*1.75:.1f},{torso_top + r*0.45:.1f} {cx - r*1.90:.1f},{torso_top + r*1.4:.1f} '
        f'C{cx - r*2.05:.1f},{leg_top:.1f} {cx - r*1.95:.1f},{leg_top + r*1.1:.1f} {cx - r*1.70:.1f},{leg_top + r*1.65:.1f} '
        f'L{cx - r*0.48:.1f},{leg_top + r*1.55:.1f} Z" fill="{coat_grad}"/>'
    )
    doc.add(
        f'<path d="M{cx + r*0.50:.1f},{torso_top:.1f} C{cx + r*1.25:.1f},{torso_top + r*0.06:.1f} {cx + r*1.75:.1f},{torso_top + r*0.45:.1f} {cx + r*1.90:.1f},{torso_top + r*1.4:.1f} '
        f'C{cx + r*2.05:.1f},{leg_top:.1f} {cx + r*1.95:.1f},{leg_top + r*1.1:.1f} {cx + r*1.70:.1f},{leg_top + r*1.65:.1f} '
        f'L{cx + r*0.48:.1f},{leg_top + r*1.55:.1f} Z" fill="{coat_grad}"/>'
    )
    if rim:
        doc.add(f'<path d="M{cx + r*0.64:.1f},{torso_top + r*0.06:.1f} Q{cx + r*1.62:.1f},{torso_top + r*0.42:.1f} {cx + r*1.84:.1f},{torso_top + r*2.8:.1f}" fill="none" stroke="{S.hx(rim)}" stroke-width="{max(1.8, r*0.12):.1f}" opacity="0.78" stroke-linecap="round"/>')

    # 4. Expressive arms & held prop (coffee / umbrella / wave / hug)
    arm_w = max(8.0, r * 0.62)
    if prop in ("coffee", "tea") and not sil and not back:
        sgn = 1 if is_fem else -1
        hx_c = cx + sgn * r * 1.05
        hy_c = torso_top + r * 3.1
        doc.add(f'<path d="M{cx + sgn*r*1.38:.1f},{torso_top + r*0.95:.1f} C{cx + sgn*r*2.15:.1f},{torso_top + r*1.9:.1f} {cx + sgn*r*2.0:.1f},{hy_c + r*0.5:.1f} {hx_c + sgn*r*0.15:.1f},{hy_c + r*0.45:.1f}" fill="none" stroke="{hx_coat}" stroke-width="{arm_w:.1f}" stroke-linecap="round"/>')
        doc.add(f'<circle cx="{hx_c:.1f}" cy="{hy_c + r*0.45:.1f}" r="{r*0.28:.1f}" fill="{S.hx(skin_top)}"/>')
        S.draw_held_coffee_cup(doc, hx_c, hy_c - r * 0.1)
    elif pose == "wave" and not sil:
        doc.add(f'<path d="M{cx + r*1.38:.1f},{torso_top + r*0.9:.1f} Q{cx + r*2.45:.1f},{torso_top - r*0.2:.1f} {cx + r*2.15:.1f},{torso_top - r*1.4:.1f}" fill="none" stroke="{hx_coat}" stroke-width="{arm_w:.1f}" stroke-linecap="round"/>')
        doc.add(f'<circle cx="{cx + r*2.15:.1f}" cy="{torso_top - r*1.45:.1f}" r="{r*0.28:.1f}" fill="{S.hx(skin_top)}"/>')
    elif pose == "umbrella" and not sil:
        uh = cx + r * 0.35
        uy_dome = head_cy - r * 3.1
        doc.add(f'<line x1="{uh:.1f}" y1="{torso_top + r*2.5:.1f}" x2="{uh:.1f}" y2="{uy_dome - r*0.5:.1f}" stroke="#2f3548" stroke-width="{max(2.5, r*0.14):.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{uh - r*4.6:.1f},{uy_dome:.1f} C{uh - r*3.2:.1f},{uy_dome - r*2.8:.1f} {uh + r*3.2:.1f},{uy_dome - r*2.8:.1f} {uh + r*4.6:.1f},{uy_dome:.1f} Q{uh:.1f},{uy_dome - r*0.45:.1f} {uh - r*4.6:.1f},{uy_dome:.1f} Z" fill="#cde3fa" fill-opacity="0.58" stroke="#f0f6ff" stroke-width="2.5"/>')

    # 5. Seamless neck overlapping head and collarbone (NO gap!)
    doc.add(f'<path d="M{cx - r*0.32:.1f},{head_cy + r*0.62:.1f} L{cx + r*0.32:.1f},{head_cy + r*0.62:.1f} L{cx + r*0.42:.1f},{torso_top + r*0.42:.1f} Q{cx:.1f},{torso_top + r*0.65:.1f} {cx - r*0.42:.1f},{torso_top + r*0.42:.1f} Z" fill="{S.hx(skin_bot)}"/>')
    doc.add(f'<path d="M{cx - r*0.46:.1f},{torso_top + r*0.18:.1f} Q{cx:.1f},{torso_top + r*0.48:.1f} {cx + r*0.46:.1f},{torso_top + r*0.18:.1f}" fill="none" stroke="{S.hx(S.mix(top_col, (160,155,150), 0.35))}" stroke-width="2.2"/>')

    # 6. Head & Hair
    if back or sil:
        doc.add(f'<circle cx="{cx:.1f}" cy="{head_cy:.1f}" r="{r*1.02:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, cx, head_cy, r, face, skin_top, skin_bot, style="modern", iris_col=(44, 52, 74), rim_col=rim)
        # Hair bangs + rim light
        doc.add(
            f'<path d="M{cx - r*1.10:.1f},{head_cy - r*0.08:.1f} '
            f'C{cx - r*1.20:.1f},{head_cy - r*1.20:.1f} {cx - r*0.42:.1f},{head_cy - r*1.52:.1f} {cx + r*0.04:.1f},{head_cy - r*1.52:.1f} '
            f'C{cx + r*0.56:.1f},{head_cy - r*1.52:.1f} {cx + r*1.20:.1f},{head_cy - r*1.14:.1f} {cx + r*1.10:.1f},{head_cy - r*0.08:.1f} '
            f'C{cx + r*0.86:.1f},{head_cy - r*0.48:.1f} {cx + r*0.48:.1f},{head_cy - r*0.48:.1f} {cx + r*0.16:.1f},{head_cy - r*0.16:.1f} '
            f'C{cx - r*0.18:.1f},{head_cy - r*0.58:.1f} {cx - r*0.68:.1f},{head_cy - r*0.46:.1f} {cx - r*0.92:.1f},{head_cy - r*0.08:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        if rim:
            doc.add(f'<path d="M{cx + r*0.52:.1f},{head_cy - r*1.36:.1f} C{cx + r*0.98:.1f},{head_cy - r*1.10:.1f} {cx + r*1.18:.1f},{head_cy - r*0.54:.1f} {cx + r*1.08:.1f},{head_cy - r*0.06:.1f}" fill="none" stroke="{S.hx(rim)}" stroke-width="{max(1.6, r*0.09):.1f}" opacity="0.72" stroke-linecap="round"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    light = info["light"] if info["light"] in MOD_PAL else "sunset"
    base_pal = MOD_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, seed)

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

    r_sc = random.Random(G.make_seed("svg_mod", spec, seed, info["n"]))
    doc = S.SVGDoc(seed)
    doc.sky_rect(pal["sky"], 0.1, 0.0, 0.58, 1.0)

    family, sub = G.classify_scene(info, seed)
    frame = str(info["frame"] or "mid").lower()
    if frame == "window" and family == "indoor":
        frame = "mid"
    pos = info["pos"]
    ref_x = 960.0 if pos == "c" else (580.0 if pos == "l" else 1340.0)

    if frame == "hands":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.58"/>')
        S.draw_vector_hands_closeup(doc, "modern", (86, 118, 158), (222, 116, 102), pal["acc"], pal["glow"], (255, 228, 210), (238, 194, 170), info["prop"])
        return S.finish_svg_card(doc, info, "modern", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, 790.0, None, 0.0, seed)

    ground, orb_xy, orb_r = _draw_modern_scene(doc, family, sub, light, frame, pal, r_sc)
    S.draw_vector_landmark(doc, info["landmark"], pos, info["view"], 585.0 if family == "water" else ground - 165.0,
                           pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "modern")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "modern", r_sc)

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")
    mirror_y = ground + 12.0 if (frame == "mirror" or family == "water") else None

    if frame != "still" and roles:
        fig_h = 260.0 if frame == "far" else (650.0 if frame == "close" else 390.0)
        foot_y = ground + (315.0 if frame == "close" else (140.0 if frame == "mid" else 35.0))
        if len(roles) == 2:
            gap = 105.0 if pose == "hug" else (240.0 if pose == "apart" else 138.0)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                _draw_modern_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"], mirror_y)
        else:
            _draw_modern_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"], mirror_y)

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "modern", r_sc, has_people=bool(roles and frame != "still"))

    # Subtle foreground bokeh orbs
    doc.add('<g filter="url(#b_sm)">')
    for bx, by, br, op in ((210, 860, 24, 0.20), (1580, 880, 30, 0.18)):
        doc.add(f'<circle cx="{bx}" cy="{by}" r="{br}" fill="{S.hx(pal["glow"])}" opacity="{op}"/>')
    doc.add('</g>')

    return S.finish_svg_card(doc, info, "modern", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, seed)
