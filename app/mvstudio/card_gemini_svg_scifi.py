"""SVG Vector Style 4: Sci-Fi Cosmic Synthwave & Neon Illustration (極簡_SVG・科幻).

Features aurora nebula sky gradients, giant ringed orbital planets, glowing
perspective horizon grids, neon-trimmed futuristic skyscrapers, bioluminescent
crystals, and sleek techwear characters with cyber-iris eyes & holo umbrellas.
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

SCIFI_PAL: Dict[str, Dict[str, Any]] = {
    "dawn": {
        "sky": [(0.0, (18, 22, 58)), (0.45, (74, 48, 122)), (0.80, (188, 92, 146)), (1.0, (252, 178, 168))],
        "glow": (118, 242, 255), "far": (58, 52, 114), "mid": (32, 34, 78), "near": (14, 16, 40),
        "acc": (255, 112, 186), "water": (38, 44, 96),
    },
    "day": {
        "sky": [(0.0, (14, 48, 102)), (0.48, (32, 106, 172)), (1.0, (142, 226, 242))],
        "glow": (124, 248, 255), "far": (48, 96, 146), "mid": (26, 56, 98), "near": (12, 26, 54),
        "acc": (246, 116, 172), "water": (28, 78, 134),
    },
    "golden": {
        "sky": [(0.0, (28, 22, 68)), (0.46, (108, 52, 118)), (1.0, (242, 152, 126))],
        "glow": (255, 214, 136), "far": (78, 50, 102), "mid": (42, 28, 68), "near": (18, 14, 38),
        "acc": (96, 236, 255), "water": (64, 42, 88),
    },
    "sunset": {
        "sky": [(0.0, (18, 14, 48)), (0.38, (88, 30, 108)), (0.74, (206, 62, 126)), (1.0, (255, 146, 116))],
        "glow": (255, 176, 128), "far": (76, 36, 98), "mid": (40, 20, 62), "near": (16, 10, 34),
        "acc": (86, 244, 255), "water": (58, 28, 78),
    },
    "dusk": {
        "sky": [(0.0, (12, 14, 42)), (0.45, (48, 34, 98)), (0.80, (124, 58, 146)), (1.0, (206, 118, 186))],
        "glow": (118, 238, 255), "far": (48, 42, 98), "mid": (26, 24, 66), "near": (12, 12, 36),
        "acc": (255, 98, 178), "water": (32, 30, 76),
    },
    "night": {
        "sky": [(0.0, (6, 10, 28)), (0.48, (16, 26, 64)), (1.0, (38, 54, 108))],
        "glow": (108, 248, 255), "far": (24, 38, 78), "mid": (14, 24, 54), "near": (7, 12, 30),
        "acc": (255, 86, 168), "water": (16, 30, 66),
    },
    "overcast": {
        "sky": [(0.0, (32, 46, 72)), (0.50, (68, 92, 122)), (1.0, (132, 162, 186))],
        "glow": (146, 242, 246), "far": (54, 72, 98), "mid": (32, 44, 68), "near": (16, 24, 40),
        "acc": (242, 118, 164), "water": (42, 62, 88),
    },
}


def _draw_ringed_planet(doc: S.SVGDoc, px: float, py: float, pr: float, pal: Dict[str, Any]) -> None:
    pg = doc.rad_grad([(0.0, S.mix(pal["glow"], (255, 255, 255), 0.45), 0.95), (0.65, pal["far"], 0.92), (1.0, pal["near"], 0.98)], 0.35, 0.32, 0.72)
    doc.glow(px, py, pr * 2.1, pal["glow"], 0.42)
    doc.add(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{pr*2.2:.1f}" ry="{pr*0.42:.1f}" transform="rotate(-14 {px:.1f} {py:.1f})" fill="none" stroke="{S.hx(pal["acc"])}" stroke-width="5" opacity="0.55"/>')
    doc.add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" fill="{pg}"/>')
    doc.add(f'<path d="M{px - pr*2.2:.1f},{py + pr*0.52:.1f} Q{px:.1f},{py + pr*0.85:.1f} {px + pr*2.2:.1f},{py - pr*0.48:.1f}" fill="none" stroke="{S.hx(pal["glow"])}" stroke-width="4" opacity="0.82"/>')


def _draw_scifi_scene(
    doc: S.SVGDoc,
    family: str,
    sub: str,
    light: str,
    frame: str,
    pal: Dict[str, Any],
    r: random.Random,
    v: int = 0,
) -> Tuple[float, Optional[Tuple[float, float]], float]:
    ground = 785.0
    hy = 595.0
    far, mid, near, acc, glow, water = pal["far"], pal["mid"], pal["near"], pal["acc"], pal["glow"], pal["water"]

    # Crisp cosmic starfield & flowing aurora ribbon
    for _ in range(52):
        sx, sy = r.uniform(25, W - 25), r.uniform(25, 480)
        sr = r.uniform(0.9, 2.2)
        doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#eaf8ff" opacity="{r.uniform(0.35, 0.9):.2f}"/>')

    aur_g = doc.lin_grad([(0.0, glow, 0.0), (0.5, acc, 0.30 if sub == "aurora" else 0.26), (1.0, glow, 0.0)], 0.0, 0.0, 1.0, 0.3)
    doc.add(f'<path d="M-40,{240 + v * 15} C340,140 680,310 1040,185 C1360,80 1680,225 1960,150 L1960,265 C1660,340 1340,210 1020,295 C660,395 320,245 -40,350 Z" fill="{aur_g}" filter="url(#b_md)"/>')

    orb_xy: Optional[Tuple[float, float]] = None
    orb_r = 95.0
    if frame in ("moon", "sil"):
        orb_xy = (960.0, 420.0)
        orb_r = 250.0
        doc.glow(960, 420, 440, glow, 0.85)
        doc.add(f'<circle cx="960" cy="420" r="240" fill="{S.hx(glow)}" opacity="0.92"/>')
        doc.add(f'<circle cx="960" cy="420" r="275" fill="none" stroke="{S.hx(acc)}" stroke-width="3" stroke-dasharray="18 12" opacity="0.72"/>')
    elif v == 1 and family not in ("indoor",):
        # Twin cyber moons!
        ox, oy = 470.0, 225.0
        orb_xy = (ox, oy)
        _draw_ringed_planet(doc, ox, oy, 74.0, pal)
        doc.glow(1530, 190, 88, acc, 0.55)
        doc.add(f'<circle cx="1530" cy="190" r="34" fill="{S.hx(acc)}" opacity="0.86"/>')
    elif v == 2 and family in ("mountain", "water", "urban"):
        # Giant synthwave sliced laser sun on horizon!
        ox, oy = 960.0, 465.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 320, acc, 0.72)
        sg = doc.lin_grad([(0.0, glow, 0.96), (0.6, acc, 0.92), (1.0, (255, 118, 128), 0.92)])
        doc.add(f'<circle cx="{ox}" cy="{oy}" r="158" fill="{sg}"/>')
        for sy in range(470, 620, 22):
            doc.add(f'<rect x="{ox - 165}" y="{sy}" width="330" height="7" fill="{S.hx(pal["sky"][-1][1])}" opacity="0.82"/>')
    else:
        ox, oy = (1460.0 if v != 1 else 460.0), 235.0
        orb_xy = (ox, oy)
        _draw_ringed_planet(doc, ox, oy, 92.0, pal)

    if family == "indoor":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(near)}"/>')
        sky_g = doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])
        if sub == "train":
            # Hyper-maglev cyber train interior with neon warp streaks
            for wx0 in (160, 720, 1280):
                doc.add(f'<rect x="{wx0}" y="135" width="460" height="410" rx="26" fill="{sky_g}" stroke="{S.hx(glow)}" stroke-width="5"/>')
                for sy in (225, 310, 415):
                    doc.add(f'<line x1="{wx0 + 24}" y1="{sy}" x2="{wx0 + 436}" y2="{sy - 14}" stroke="{S.hx(acc if sy == 310 else glow)}" stroke-width="3" opacity="0.65"/>')
            doc.add(f'<line x1="80" y1="88" x2="1840" y2="88" stroke="{S.hx(glow)}" stroke-width="5" opacity="0.82"/>')
        elif sub == "library":
            # Holographic data monolith columns flanking central dome viewport
            doc.add(f'<path d="M560,670 L560,260 A400,175 0 0,1 1360,260 L1360,670 Z" fill="{sky_g}" stroke="{S.hx(glow)}" stroke-width="5"/>')
            for bx0 in (115, 1485):
                doc.add(f'<rect x="{bx0}" y="110" width="320" height="635" rx="14" fill="{S.hx(mid)}" stroke="{S.hx(acc)}" stroke-width="3.5"/>')
                for dy in range(180, 700, 62):
                    doc.add(f'<line x1="{bx0 + 28}" y1="{dy}" x2="{bx0 + 292}" y2="{dy}" stroke="{S.hx(glow)}" stroke-width="4" opacity="0.72"/>')
        else:
            if v == 1:
                # Hexagonal orbital command-deck viewport + left console
                doc.add(f'<polygon points="620,120 1560,120 1740,380 1560,655 620,655 440,380" fill="{sky_g}" stroke="{S.hx(glow)}" stroke-width="5"/>')
                _draw_ringed_planet(doc, 1340.0, 290.0, 74.0, pal)
                doc.add(f'<rect x="95" y="195" width="245" height="440" rx="12" fill="{S.hx(mid)}" stroke="{S.hx(acc)}" stroke-width="3.5"/>')
                doc.add(f'<circle cx="218" cy="340" r="68" fill="none" stroke="{S.hx(glow)}" stroke-width="4" stroke-dasharray="14 8"/>')
            elif v == 2:
                # Twin oval starship observation portholes + central holo-globe
                for px in (460, 1460):
                    doc.add(f'<ellipse cx="{px}" cy="380" rx="285" ry="265" fill="{sky_g}" stroke="{S.hx(glow)}" stroke-width="5"/>')
                    _draw_ringed_planet(doc, float(px + (65 if px < 960 else -65)), 280.0, 56.0, pal)
                doc.glow(960, 380, 135, acc, 0.58)
                doc.add(f'<circle cx="960" cy="380" r="95" fill="none" stroke="{S.hx(acc)}" stroke-width="3.5"/>')
            else:
                doc.add(f'<rect x="210" y="92" width="1500" height="580" rx="28" fill="{sky_g}" stroke="{S.hx(glow)}" stroke-width="5"/>')
                if orb_xy:
                    _draw_ringed_planet(doc, 1380.0, 260.0, 78.0, pal)
            if sub == "cafe":
                doc.glow(960, 190, 95, acc, 0.68)
                doc.add(f'<ellipse cx="960" cy="190" rx="85" ry="18" fill="none" stroke="{S.hx(acc)}" stroke-width="5"/>')
            # Subtle HUD corner brackets in viewport
            doc.add(f'<circle cx="1520" cy="210" r="46" fill="none" stroke="{S.hx(glow)}" stroke-width="2" stroke-dasharray="10 8" opacity="0.55"/>')
            doc.add(f'<rect x="130" y="615" width="95" height="65" rx="6" fill="{S.hx(mid)}" stroke="{S.hx(glow)}" stroke-width="2" opacity="0.78"/>')
        doc.add(f'<rect x="0" y="{ground - 15:.1f}" width="{W}" height="{H - ground + 15:.1f}" fill="{S.hx(S.mix(near, mid, 0.35))}"/>')
        doc.add(f'<line x1="0" y1="{ground - 15:.1f}" x2="{W}" y2="{ground - 15:.1f}" stroke="{S.hx(glow)}" stroke-width="3" opacity="0.75"/>')
        return ground, orb_xy, orb_r

    if family == "water":
        wg = doc.lin_grad([(0.0, S.mix(water, glow, 0.25), 1.0), (1.0, near, 1.0)])
        doc.add(f'<rect x="0" y="{hy:.1f}" width="{W}" height="{ground - hy + 20:.1f}" fill="{wg}"/>')
        for i in range(14):
            wy = hy + 14 + i * 12
            ww = 80 + (i * 20)
            doc.add(f'<rect x="{(orb_xy[0] if orb_xy else 1460) - ww * 0.5:.1f}" y="{wy}" width="{ww:.1f}" height="3" rx="1.5" fill="{S.hx(glow)}" opacity="{max(0.15, 0.68 - i * 0.035):.2f}"/>')
        if sub == "bridge":
            doc.add(f'<rect x="0" y="520" width="{W}" height="14" fill="{S.hx(near)}" stroke="{S.hx(glow)}" stroke-width="2"/>')
            for tx in (430, 1490):
                doc.add(f'<line x1="{tx}" y1="305" x2="{tx}" y2="{hy}" stroke="{S.hx(glow)}" stroke-width="8"/>')
                for cx_off in (-260, -130, 130, 260):
                    doc.add(f'<line x1="{tx}" y1="318" x2="{tx + cx_off}" y2="520" stroke="{S.hx(acc)}" stroke-width="2.2" opacity="0.75"/>')
        elif sub == "boardwalk":
            for hx0 in (320, 680, 1240, 1600):
                doc.add(f'<circle cx="{hx0}" cy="500" r="68" fill="none" stroke="{S.hx(acc if hx0 % 3 == 0 else glow)}" stroke-width="3.5" opacity="0.65"/>')
        elif sub == "waterfall":
            wf_g = doc.lin_grad([(0.0, glow, 0.92), (1.0, acc, 0.55)])
            doc.add(f'<rect x="820" y="340" width="210" height="{hy - 320:.1f}" rx="18" fill="{wf_g}" opacity="0.78"/>')
        # Distant cyber-buoy beacons & horizon flyer light-trails
        for bx_c in (340, 1580):
            doc.glow(bx_c, hy + 38, 36, acc, 0.65)
            doc.add(f'<polygon points="{bx_c - 10},{hy + 48:.1f} {bx_c},{hy + 20:.1f} {bx_c + 10},{hy + 48:.1f}" fill="{S.hx(acc)}"/>')
    elif family == "urban":
        if sub == "station":
            doc.add(f'<rect x="0" y="455" width="{W}" height="28" fill="{S.hx(near)}" stroke="{S.hx(glow)}" stroke-width="2.5"/>')
            for px in (240, 640, 1280, 1680):
                doc.add(f'<rect x="{px - 10}" y="483" width="20" height="{ground - 483:.1f}" fill="{S.hx(mid)}"/>')
            doc.add(f'<rect x="520" y="405" width="880" height="52" rx="18" fill="{S.hx(acc)}" opacity="0.88"/>')
            doc.add(f'<line x1="560" y1="430" x2="1360" y2="430" stroke="#ffffff" stroke-width="5"/>')
        elif sub == "highway":
            doc.add(f'<path d="M-20,695 Q660,550 1940,665 L1940,730 L-20,740 Z" fill="{S.hx(mid)}" stroke="{S.hx(glow)}" stroke-width="3"/>')
            for lx in range(180, W, 320):
                doc.add(f'<line x1="{lx}" y1="680" x2="{lx}" y2="495" stroke="{S.hx(acc)}" stroke-width="4"/>')
                doc.glow(lx, 492, 55, glow, 0.72)
        elif sub in ("rooftop", "plaza", "lantern_street"):
            x = -10.0
            for _ in range(18):
                bw, bh = r.uniform(55, 115), r.uniform(120, 290)
                doc.add(f'<rect x="{x:.1f}" y="{ground - bh:.1f}" width="{bw:.1f}" height="{bh + 15:.1f}" fill="{S.hx(mid)}" stroke="{S.hx(acc if r.random() < 0.4 else glow)}" stroke-width="1.6"/>')
                x += bw + r.uniform(12, 34)
            if sub == "lantern_street":
                for lx in range(280, 1700, 220):
                    doc.add(f'<rect x="{lx - 18}" y="290" width="36" height="52" rx="10" fill="{S.hx(acc)}" stroke="{S.hx(glow)}" stroke-width="2.5"/>')
                    doc.glow(lx, 316, 48, acc, 0.7)
            else:
                doc.add(f'<line x1="0" y1="715" x2="{W}" y2="715" stroke="{S.hx(glow)}" stroke-width="3" opacity="0.72"/>')
        else:
            x = 0
            while x < W:
                bw, bh = r.randint(75, 135), r.randint(155, 345)
                by = ground - bh
                doc.add(f'<rect x="{x}" y="{by:.1f}" width="{bw}" height="{bh + 15:.1f}" fill="{S.hx(mid)}"/>')
                doc.add(f'<line x1="{x + bw - 3}" y1="{by:.1f}" x2="{x + bw - 3}" y2="{ground:.1f}" stroke="{S.hx(glow)}" stroke-width="2.5" opacity="0.65"/>')
                for wy in range(int(by) + 22, int(ground) - 20, 26):
                    if r.random() < 0.55:
                        doc.add(f'<line x1="{x + 12}" y1="{wy}" x2="{x + bw - 14}" y2="{wy}" stroke="{S.hx(acc if wy % 52 == 0 else glow)}" stroke-width="2.2" opacity="0.72"/>')
                x += bw + r.randint(12, 34)
            # Holo billboards & flying shuttle light trails
            doc.glow(310, 440, 62, acc, 0.45)
            doc.add(f'<rect x="260" y="405" width="100" height="62" rx="6" fill="{S.hx(acc)}" fill-opacity="0.32" stroke="{S.hx(acc)}" stroke-width="2.5"/>')
            doc.add(f'<line x1="120" y1="295" x2="540" y2="275" stroke="{S.hx(glow)}" stroke-width="2.6" opacity="0.68"/>')
            doc.add(f'<line x1="1380" y1="245" x2="1780" y2="262" stroke="{S.hx(acc)}" stroke-width="2.6" opacity="0.68"/>')
    elif family == "snow":
        # Cryo-crystal peaks & futuristic lunar dome outpost
        doc.add(f'<path d="M-20,{ground} L320,515 L640,625 L980,475 L1340,605 L1680,485 L1940,625 L1940,{ground} Z" fill="{S.hx(far)}" opacity="0.88"/>')
        if sub == "town":
            doc.add(f'<path d="M220,{ground} A165,120 0 0,1 550,{ground} Z" fill="{S.hx(glow)}" opacity="0.22" stroke="{S.hx(glow)}" stroke-width="3"/>')
            doc.add(f'<path d="M1410,{ground} A135,98 0 0,1 1680,{ground} Z" fill="{S.hx(acc)}" opacity="0.22" stroke="{S.hx(acc)}" stroke-width="3"/>')
        else:
            for cx_p in (260, 420, 1520, 1690):
                doc.add(f'<polygon points="{cx_p - 42},{ground} {cx_p},{ground - 245} {cx_p + 42},{ground}" fill="{S.hx(glow)}" opacity="0.32" stroke="{S.hx(glow)}" stroke-width="2.5"/>')
    elif family == "garden":
        # Bio-dome arches & luminous cyber flora
        for rx in (420, 740, 1180, 1500):
            doc.add(f'<path d="M{960 - rx * 0.5:.1f},{ground} A{rx * 0.5:.1f},420 0 0,1 {960 + rx * 0.5:.1f},{ground}" fill="none" stroke="{S.hx(glow)}" stroke-width="2.2" opacity="0.32"/>')
        col_f = (118, 255, 198) if sub == "bamboo" else (acc if sub in ("blossom", "autumn") else glow)
        for tx in (210, 390, 1530, 1710):
            doc.add(f'<line x1="{tx}" y1="{ground}" x2="{tx}" y2="{ground - 220}" stroke="{S.hx(col_f)}" stroke-width="6" opacity="0.72"/>')
            doc.glow(tx, ground - 245, 78, col_f, 0.55)
            doc.add(f'<circle cx="{tx}" cy="{ground - 245}" r="52" fill="{S.hx(col_f)}" opacity="0.38" stroke="{S.hx(col_f)}" stroke-width="2.5"/>')
    elif sub == "desert":
        doc.add(f'<path d="M-20,{ground} Q480,535 980,640 T1940,545 L1940,{ground} Z" fill="{S.hx(far)}" opacity="0.88"/>')
        doc.add(f'<rect x="315" y="425" width="46" height="260" fill="{S.hx(near)}" stroke="{S.hx(glow)}" stroke-width="2.5"/>')
        doc.add(f'<rect x="1555" y="465" width="38" height="220" fill="{S.hx(near)}" stroke="{S.hx(acc)}" stroke-width="2.5"/>')
    else:
        # Mountain cloudsea / canyon crystal peaks
        doc.add(f'<path d="M-20,{ground} L280,520 L560,615 L920,485 L1260,605 L1620,495 L1940,625 L1940,{ground} Z" fill="{S.hx(far)}" opacity="0.88"/>')
        doc.add(f'<path d="M-20,{ground} L280,520 L560,615 L920,485 L1260,605 L1620,495 L1940,625" fill="none" stroke="{S.hx(glow)}" stroke-width="2.2" opacity="0.48"/>')

    # Synthwave neon perspective ground grid
    dg = doc.lin_grad([(0.0, mid, 1.0), (1.0, near, 1.0)])
    doc.add(f'<rect x="0" y="{ground:.1f}" width="{W}" height="{H - ground:.1f}" fill="{dg}"/>')
    doc.add(f'<line x1="0" y1="{ground:.1f}" x2="{W}" y2="{ground:.1f}" stroke="{S.hx(glow)}" stroke-width="3" opacity="0.82"/>')
    for gx in range(-600, W + 620, 160):
        doc.add(f'<line x1="{960 + (gx - 960)*0.45:.1f}" y1="{ground:.1f}" x2="{gx:.1f}" y2="{H}" stroke="{S.hx(acc)}" stroke-width="1.4" opacity="0.32"/>')
    for gy in (ground + 34, ground + 82, ground + 148, ground + 230):
        doc.add(f'<line x1="0" y1="{gy:.1f}" x2="{W}" y2="{gy:.1f}" stroke="{S.hx(glow)}" stroke-width="1.2" opacity="0.28"/>')
    return ground, orb_xy, orb_r


def _draw_scifi_person(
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
    sit_shift = h * 0.18 if pose == "sit" else (-h * 0.08 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift
    lean_x = lean_dir * (r * (0.44 if pose == "hug" else (0.28 if pose == "lean" else 0.0)))
    leg_top = fy - h * 0.44
    torso_top = fy - h * 0.72
    head_cx = cx + lean_x
    head_cy = torso_top - r * 1.48

    is_fem = role in ("girl", "mother", "grandma")
    prng = random.Random((seed & 0xFFFF) + (13 if is_fem else 29))
    hair_pool = ((52, 46, 82), (28, 34, 56), (92, 54, 96), (62, 78, 114), (176, 198, 224)) if is_fem else ((28, 34, 56), (48, 52, 78), (74, 58, 86), (112, 134, 168))
    suit_pool = ((46, 38, 76), (34, 42, 72), (56, 32, 68), (28, 52, 78), (44, 46, 62))
    hair_col = prng.choice(hair_pool) if role not in ("grandma", "grandpa") else (198, 210, 228)
    suit_col = prng.choice(suit_pool)
    hair_style = prng.choice(("long", "ponytail", "bob")) if is_fem else "short"
    neon = pal["glow"] if is_fem else pal["acc"]
    skin_top, skin_bot = (252, 228, 218), (232, 194, 182)
    if sil:
        hair_col = suit_col = skin_top = skin_bot = pal["near"]

    doc.add("<g>")
    # Energy umbrella
    if (pose == "umbrella" or prop == "umbrella") and not sil:
        uy = head_cy - r * 2.85
        doc.glow(head_cx, uy - r * 0.4, r * 4.2, neon, 0.35)
        doc.add(f'<line x1="{head_cx + r*0.3:.1f}" y1="{torso_top + r*2:.1f}" x2="{head_cx + r*0.3:.1f}" y2="{uy:.1f}" stroke="{S.hx(neon)}" stroke-width="3.2"/>')
        doc.add(f'<path d="M{head_cx - r*4.3:.1f},{uy:.1f} C{head_cx - r*3.0:.1f},{uy - r*2.4:.1f} {head_cx + r*3.4:.1f},{uy - r*2.4:.1f} {head_cx + r*4.7:.1f},{uy:.1f} Z" fill="{S.hx(neon)}" fill-opacity="0.28" stroke="{S.hx(neon)}" stroke-width="2.5"/>')

    if is_fem:
        if hair_style == "bob":
            doc.add(f'<path d="M{head_cx - r*1.05:.1f},{head_cy - r*0.2:.1f} C{head_cx - r*1.35:.1f},{head_cy + r*0.7:.1f} {head_cx - r*1.32:.1f},{head_cy + r*1.5:.1f} {head_cx - r*1.0:.1f},{head_cy + r*1.8:.1f} L{head_cx + r*1.0:.1f},{head_cy + r*1.8:.1f} C{head_cx + r*1.32:.1f},{head_cy + r*1.5:.1f} {head_cx + r*1.35:.1f},{head_cy + r*0.7:.1f} {head_cx + r*1.05:.1f},{head_cy - r*0.2:.1f} Z" fill="{S.hx(hair_col)}"/>')
        elif hair_style == "ponytail":
            doc.add(f'<path d="M{head_cx + r*0.6:.1f},{head_cy - r*0.1:.1f} C{head_cx + r*1.6:.1f},{head_cy + r*0.4:.1f} {head_cx + r*1.75:.1f},{head_cy + r*2.2:.1f} {head_cx + r*1.2:.1f},{head_cy + r*3.2:.1f} C{head_cx + r*0.95:.1f},{head_cy + r*1.9:.1f} {head_cx + r*0.9:.1f},{head_cy + r*0.7:.1f} {head_cx + r*0.45:.1f},{head_cy + r*0.1:.1f} Z" fill="{S.hx(hair_col)}"/>')
        else:
            doc.add(f'<path d="M{head_cx - r*1.05:.1f},{head_cy - r*0.2:.1f} C{head_cx - r*1.35:.1f},{head_cy + r*1.4:.1f} {head_cx - r*1.45:.1f},{head_cy + r*3.2:.1f} {head_cx - r*1.15:.1f},{head_cy + r*4.0:.1f} L{head_cx + r*1.15:.1f},{head_cy + r*4.0:.1f} C{head_cx + r*1.45:.1f},{head_cy + r*3.2:.1f} {head_cx + r*1.35:.1f},{head_cy + r*1.4:.1f} {head_cx + r*1.05:.1f},{head_cy - r*0.2:.1f} Z" fill="{S.hx(hair_col)}"/>')

    # Tech trousers/boots
    stride = h * 0.055 if pose == "walk" else 0.0
    doc.add(f'<path d="M{cx - r*1.0:.1f},{leg_top:.1f} L{cx - r*1.08 - stride:.1f},{fy - 4:.1f} L{cx - r*0.22 - stride:.1f},{fy - 4:.1f} L{cx:.1f},{leg_top + h*0.14:.1f} L{cx + r*0.22 + stride:.1f},{fy - 4:.1f} L{cx + r*1.08 + stride:.1f},{fy - 4:.1f} L{cx + r*1.0:.1f},{leg_top:.1f} Z" fill="{S.hx(suit_col)}"/>')
    if not sil:
        doc.add(f'<line x1="{cx - r*0.64 - stride:.1f}" y1="{fy - 10:.1f}" x2="{cx - r*0.64 - stride:.1f}" y2="{fy - 4:.1f}" stroke="{S.hx(neon)}" stroke-width="4"/>')
        doc.add(f'<line x1="{cx + r*0.64 + stride:.1f}" y1="{fy - 10:.1f}" x2="{cx + r*0.64 + stride:.1f}" y2="{fy - 4:.1f}" stroke="{S.hx(neon)}" stroke-width="4"/>')

    # High-collar techwear jacket
    sg = doc.lin_grad([(0.0, S.mix(suit_col, neon, 0.16), 1.0), (1.0, pal["near"], 1.0)])
    doc.add(f'<path d="M{head_cx - r*1.55:.1f},{torso_top + r*0.32:.1f} C{head_cx - r*1.15:.1f},{torso_top:.1f} {head_cx + r*1.15:.1f},{torso_top:.1f} {head_cx + r*1.55:.1f},{torso_top + r*0.32:.1f} L{cx + r*1.45:.1f},{leg_top + r*0.8:.1f} L{cx - r*1.45:.1f},{leg_top + r*0.8:.1f} Z" fill="{sg}"/>')
    if not sil:
        doc.add(f'<path d="M{head_cx - r*0.95:.1f},{torso_top + r*0.28:.1f} L{cx:.1f},{torso_top + r*1.5:.1f} L{head_cx + r*0.95:.1f},{torso_top + r*0.28:.1f}" fill="none" stroke="{S.hx(neon)}" stroke-width="2.6"/>')

    # Expressive techwear arms & hands for all poses
    arm_w = max(8.0, r * 0.58)
    hx_suit = S.hx(suit_col)
    sh_l = (head_cx - r * 1.40, torso_top + r * 0.65)
    sh_r = (head_cx + r * 1.40, torso_top + r * 0.65)
    def _sarm(sh, el, ha):
        doc.add(f'<path d="M{sh[0]:.1f},{sh[1]:.1f} Q{el[0]:.1f},{el[1]:.1f} {ha[0]:.1f},{ha[1]:.1f}" fill="none" stroke="{hx_suit}" stroke-width="{arm_w:.1f}" stroke-linecap="round"/>')
        if not sil:
            doc.add(f'<circle cx="{ha[0]:.1f}" cy="{ha[1]:.1f}" r="{r*0.25:.1f}" fill="{S.hx(skin_top)}" stroke="{S.hx(neon)}" stroke-width="1.4"/>')
        else:
            doc.add(f'<circle cx="{ha[0]:.1f}" cy="{ha[1]:.1f}" r="{r*0.25:.1f}" fill="{S.hx(skin_top)}"/>')

    if prop in ("coffee", "tea") and not sil and not back:
        _sarm(sh_r, (cx + r * 1.9, torso_top + r * 1.8), (cx + r * 1.05, torso_top + r * 2.2))
        _sarm(sh_l, (cx - r * 1.85, torso_top + r * 1.95), (cx - r * 1.65, torso_top + r * 3.3))
        S.draw_held_coffee_cup(doc, head_cx + (r * 0.95 if is_fem else -r * 0.95), torso_top + r * 2.2)
    elif pose in ("dance", "jump") and not is_close:
        _sarm(sh_l, (head_cx - r * 2.4, torso_top - r * 0.2), (head_cx - r * 2.7, torso_top - r * 1.4))
        _sarm(sh_r, (head_cx + r * 2.4, torso_top - r * 0.2), (head_cx + r * 2.7, torso_top - r * 1.4))
    elif pose == "wave" and not is_close:
        _sarm(sh_l, (cx - r * 1.85, torso_top + r * 1.95), (cx - r * 1.65, torso_top + r * 3.3))
        _sarm(sh_r, (head_cx + r * 2.45, torso_top - r * 0.2), (head_cx + r * 2.15, torso_top - r * 1.45))
    elif pose == "hug" and lean_dir != 0:
        _sarm(sh_r if lean_dir > 0 else sh_l, (cx + lean_dir * r * 2.2, torso_top + r * 1.4), (cx + lean_dir * r * 2.5, torso_top + r * 1.1))
        _sarm(sh_l if lean_dir > 0 else sh_r, (cx - lean_dir * r * 1.4, torso_top + r * 2.1), (cx + lean_dir * r * 1.1, torso_top + r * 2.4))
    elif pose == "hands" and lean_dir != 0:
        _sarm(sh_r if lean_dir > 0 else sh_l, (cx + lean_dir * r * 1.55, torso_top + r * 2.1), (cx + lean_dir * r * 1.62, torso_top + r * 3.15))
        _sarm(sh_l if lean_dir > 0 else sh_r, (cx - lean_dir * r * 1.85, torso_top + r * 1.95), (cx - lean_dir * r * 1.65, torso_top + r * 3.3))
    elif pose == "pray" and not is_close:
        _sarm(sh_l, (cx - r * 1.6, torso_top + r * 1.9), (cx - r * 0.15, torso_top + r * 1.55))
        _sarm(sh_r, (cx + r * 1.6, torso_top + r * 1.9), (cx + r * 0.15, torso_top + r * 1.55))
    elif pose == "think" and not is_close:
        _sarm(sh_l, (cx - r * 1.85, torso_top + r * 1.95), (cx - r * 1.65, torso_top + r * 3.3))
        _sarm(sh_r, (cx + r * 1.9, torso_top + r * 1.5), (head_cx + r * 0.55, head_cy + r * 0.95))
    elif pose == "give":
        _sarm(sh_l, (cx - r * 1.85, torso_top + r * 1.95), (cx - r * 1.65, torso_top + r * 3.3))
        _sarm(sh_r, (cx + r * 2.0, torso_top + r * 1.55), (cx + r * 2.45, torso_top + r * 1.95))
    elif pose == "sit":
        _sarm(sh_l, (cx - r * 1.85, torso_top + r * 1.75), (cx - r * 1.15, leg_top + r * 0.15))
        _sarm(sh_r, (cx + r * 1.85, torso_top + r * 1.75), (cx + r * 1.15, leg_top + r * 0.15))
    else:
        swing = r * 0.65 if pose == "walk" else 0.0
        _sarm(sh_l, (cx - r * 1.85, torso_top + r * 1.95), (cx - r * 1.65 - swing, torso_top + r * 3.3))
        _sarm(sh_r, (cx + r * 1.85, torso_top + r * 1.95), (cx + r * 1.65 + swing, torso_top + r * 3.3))

    # Seamless neck
    doc.add(f'<path d="M{head_cx - r*0.30:.1f},{head_cy + r*0.58:.1f} L{head_cx + r*0.30:.1f},{head_cy + r*0.58:.1f} L{head_cx + r*0.38:.1f},{torso_top + r*0.42:.1f} L{head_cx - r*0.38:.1f},{torso_top + r*0.42:.1f} Z" fill="{S.hx(skin_bot)}"/>')

    if back or sil:
        doc.add(f'<circle cx="{head_cx:.1f}" cy="{head_cy:.1f}" r="{r*1.02:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, head_cx, head_cy, r, face, skin_top, skin_bot, style="scifi", iris_col=neon, rim_col=pal["glow"])
        doc.add(
            f'<path d="M{head_cx - r*1.08:.1f},{head_cy - r*0.08:.1f} '
            f'C{head_cx - r*1.18:.1f},{head_cy - r*1.18:.1f} {head_cx - r*0.4:.1f},{head_cy - r*1.50:.1f} {head_cx:.1f},{head_cy - r*1.50:.1f} '
            f'C{head_cx + r*0.5:.1f},{head_cy - r*1.50:.1f} {head_cx + r*1.18:.1f},{head_cy - r*1.14:.1f} {head_cx + r*1.08:.1f},{head_cy - r*0.08:.1f} '
            f'C{head_cx + r*0.82:.1f},{head_cy - r*0.46:.1f} {head_cx + r*0.45:.1f},{head_cy - r*0.46:.1f} {head_cx + r*0.14:.1f},{head_cy - r*0.14:.1f} '
            f'C{head_cx - r*0.18:.1f},{head_cy - r*0.54:.1f} {head_cx - r*0.65:.1f},{head_cy - r*0.42:.1f} {head_cx - r*0.90:.1f},{head_cy - r*0.08:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        doc.add(f'<path d="M{head_cx + r*0.50:.1f},{head_cy - r*1.36:.1f} C{head_cx + r*0.96:.1f},{head_cy - r*1.10:.1f} {head_cx + r*1.16:.1f},{head_cy - r*0.52:.1f} {head_cx + r*1.06:.1f},{head_cy - r*0.06:.1f}" fill="none" stroke="{S.hx(neon)}" stroke-width="{max(1.5, r*0.08):.1f}" opacity="0.72" stroke-linecap="round"/>')
        if seed % 2 == 1:
            doc.add(f'<rect x="{head_cx - r*1.02:.1f}" y="{head_cy - r*0.45:.1f}" width="{r*0.24:.1f}" height="{r*0.45:.1f}" rx="3" fill="{S.hx(neon)}" opacity="0.88"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, look: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    h_seed = G.make_seed("svg_scifi", spec, seed, info["n"] + int(look or 0) * 13)
    light = info["light"] if info["light"] in SCIFI_PAL else "night"
    bp = SCIFI_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, h_seed)

    def t(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return S.shift(c, hue_deg * 0.75, sat_mul)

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
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.68"/>')
        S.draw_vector_hands_closeup(doc, "scifi", (48, 62, 108), (74, 52, 114), pal["acc"], pal["glow"], (252, 228, 218), (232, 194, 182), info["prop"])
        return S.finish_svg_card(doc, info, "scifi", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, 785.0, None, 0.0, h_seed)

    v = G.cycle_variant("svg_scifi", spec, seed, info["n"], look, 3)
    if family == "world":
        ground, orb_xy, orb_r = SW.draw_world_svg(doc, "scifi", sub, light, frame, pal, r_sc, v)
    else:
        ground, orb_xy, orb_r = _draw_scifi_scene(doc, family, sub, light, frame, pal, r_sc, v)
        S.draw_vector_landmark(doc, info["landmark"], pos, info["view"], 595.0 if family == "water" else ground - 165.0,
                               pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "scifi")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "scifi", r_sc)
    S.draw_ambient_enrichment(doc, "scifi", family, light, ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], r_sc, frame, info["front"])

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")

    if frame == "still":
        S.draw_still_life_stage(doc, "scifi", ground, pal["near"], pal["mid"], pal["acc"], pal["glow"], info["prop"])
    elif roles:
        fig_h = 260.0 if frame == "far" else (650.0 if frame == "close" else 390.0)
        foot_y = ground + (315.0 if frame == "close" else (140.0 if frame == "mid" else 35.0))
        if pose == "sit" and frame not in ("close", "far"):
            bench_w = 340.0 if len(roles) == 2 else 220.0
            S.draw_sitting_bench(doc, ref_x, foot_y + fig_h * 0.18, bench_w, "scifi", pal["near"], pal["acc"], pal["glow"])
        if len(roles) == 2:
            gap = 98.0 if pose == "hug" else (240.0 if pose == "apart" else (112.0 if pose in ("hands", "lean") else 142.0))
            if pose == "hands" and not sil:
                doc.glow(ref_x, foot_y - fig_h * 0.44, 48, pal["glow"], 0.48)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                ld = (1 if idx == 0 else -1) if pose in ("hug", "hands", "lean") else 0
                _draw_scifi_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"], lean_dir=ld, is_close=(frame == "close"))
        else:
            _draw_scifi_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"], is_close=(frame == "close"))

    if frame == "over":
        S.draw_over_shoulder_foreground(doc, ref_x, pal["near"], pal["glow"])

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "scifi", r_sc, has_people=bool(roles and frame != "still"))

    return S.finish_svg_card(doc, info, "scifi", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, h_seed, water_col=pal["water"])
