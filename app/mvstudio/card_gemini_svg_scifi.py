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
) -> Tuple[float, Optional[Tuple[float, float]], float]:
    ground = 785.0
    hy = 595.0
    far, mid, near, acc, glow, water = pal["far"], pal["mid"], pal["near"], pal["acc"], pal["glow"], pal["water"]

    # Crisp cosmic starfield & flowing aurora ribbon
    for _ in range(52):
        sx, sy = r.uniform(25, W - 25), r.uniform(25, 480)
        sr = r.uniform(0.9, 2.2)
        doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#eaf8ff" opacity="{r.uniform(0.35, 0.9):.2f}"/>')

    aur_g = doc.lin_grad([(0.0, glow, 0.0), (0.5, acc, 0.28), (1.0, glow, 0.0)], 0.0, 0.0, 1.0, 0.3)
    doc.add(f'<path d="M-40,260 C340,140 680,310 1040,185 C1360,80 1680,225 1960,150 L1960,265 C1660,340 1340,210 1020,295 C660,395 320,245 -40,350 Z" fill="{aur_g}" filter="url(#b_md)"/>')

    orb_xy: Optional[Tuple[float, float]] = None
    orb_r = 95.0
    if frame in ("moon", "sil"):
        orb_xy = (960.0, 420.0)
        orb_r = 250.0
        doc.glow(960, 420, 440, glow, 0.85)
        doc.add(f'<circle cx="960" cy="420" r="240" fill="{S.hx(glow)}" opacity="0.92"/>')
        doc.add(f'<circle cx="960" cy="420" r="275" fill="none" stroke="{S.hx(acc)}" stroke-width="3" stroke-dasharray="18 12" opacity="0.72"/>')
    else:
        ox, oy = 1460.0, 235.0
        orb_xy = (ox, oy)
        _draw_ringed_planet(doc, ox, oy, 92.0, pal)

    if family == "indoor":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(near)}"/>')
        doc.add(f'<rect x="210" y="92" width="1500" height="580" rx="28" fill="{doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])}" stroke="{S.hx(glow)}" stroke-width="5"/>')
        if orb_xy:
            _draw_ringed_planet(doc, 1380.0, 260.0, 78.0, pal)
        doc.add(f'<rect x="0" y="{ground - 15:.1f}" width="{W}" height="{H - ground + 15:.1f}" fill="{S.hx(S.mix(near, mid, 0.35))}"/>')
        return ground, orb_xy, orb_r

    if family == "water":
        wg = doc.lin_grad([(0.0, S.mix(water, glow, 0.25), 1.0), (1.0, near, 1.0)])
        doc.add(f'<rect x="0" y="{hy:.1f}" width="{W}" height="{ground - hy + 20:.1f}" fill="{wg}"/>')
        # Neon water light streaks
        for i in range(14):
            wy = hy + 14 + i * 12
            ww = 80 + (i * 20)
            doc.add(f'<rect x="{1460 - ww*0.5:.1f}" y="{wy}" width="{ww:.1f}" height="3" rx="1.5" fill="{S.hx(glow)}" opacity="{max(0.15, 0.68 - i*0.035):.2f}"/>')
    elif family == "urban":
        x = 0
        while x < W:
            bw = r.randint(75, 135)
            bh = r.randint(155, 345)
            by = ground - bh
            doc.add(f'<rect x="{x}" y="{by:.1f}" width="{bw}" height="{bh + 15:.1f}" fill="{S.hx(mid)}"/>')
            doc.add(f'<line x1="{x + bw - 3}" y1="{by:.1f}" x2="{x + bw - 3}" y2="{ground:.1f}" stroke="{S.hx(glow)}" stroke-width="2.5" opacity="0.65"/>')
            for wy in range(int(by) + 22, int(ground) - 20, 26):
                if r.random() < 0.55:
                    doc.add(f'<line x1="{x + 12}" y1="{wy}" x2="{x + bw - 14}" y2="{wy}" stroke="{S.hx(acc if wy % 52 == 0 else glow)}" stroke-width="2.2" opacity="0.72"/>')
            x += bw + r.randint(12, 34)
    else:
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
) -> None:
    scale_role = {"child": 0.68, "father": 1.06, "mother": 0.96, "grandma": 0.90, "grandpa": 0.93}.get(role, 1.0)
    h *= scale_role
    r = h * 0.086
    sit_shift = h * 0.18 if pose == "sit" else (-h * 0.08 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift
    leg_top = fy - h * 0.44
    torso_top = fy - h * 0.72
    head_cy = torso_top - r * 1.48

    is_fem = role in ("girl", "mother", "grandma")
    hair_col = (28, 34, 56) if not is_fem else (52, 46, 82)
    suit_col = (34, 42, 72) if not is_fem else (46, 38, 76)
    neon = pal["glow"] if is_fem else pal["acc"]
    skin_top, skin_bot = (252, 228, 218), (232, 194, 182)
    if sil:
        hair_col = suit_col = skin_top = skin_bot = pal["near"]

    doc.add("<g>")
    # Energy umbrella
    if (pose == "umbrella" or prop == "umbrella") and not sil:
        uy = head_cy - r * 2.85
        doc.glow(cx, uy - r * 0.4, r * 4.2, neon, 0.35)
        doc.add(f'<line x1="{cx + r*0.3:.1f}" y1="{torso_top + r*2:.1f}" x2="{cx + r*0.3:.1f}" y2="{uy:.1f}" stroke="{S.hx(neon)}" stroke-width="3.2"/>')
        doc.add(f'<path d="M{cx - r*4.3:.1f},{uy:.1f} C{cx - r*3.0:.1f},{uy - r*2.4:.1f} {cx + r*3.4:.1f},{uy - r*2.4:.1f} {cx + r*4.7:.1f},{uy:.1f} Z" fill="{S.hx(neon)}" fill-opacity="0.28" stroke="{S.hx(neon)}" stroke-width="2.5"/>')

    if is_fem:
        doc.add(f'<path d="M{cx - r*1.05:.1f},{head_cy - r*0.2:.1f} C{cx - r*1.35:.1f},{head_cy + r*1.4:.1f} {cx - r*1.45:.1f},{head_cy + r*3.2:.1f} {cx - r*1.15:.1f},{head_cy + r*4.0:.1f} L{cx + r*1.15:.1f},{head_cy + r*4.0:.1f} C{cx + r*1.45:.1f},{head_cy + r*3.2:.1f} {cx + r*1.35:.1f},{head_cy + r*1.4:.1f} {cx + r*1.05:.1f},{head_cy - r*0.2:.1f} Z" fill="{S.hx(hair_col)}"/>')

    # Tech trousers/boots
    doc.add(f'<path d="M{cx - r*1.0:.1f},{leg_top:.1f} L{cx - r*1.08:.1f},{fy - 4:.1f} L{cx - r*0.22:.1f},{fy - 4:.1f} L{cx:.1f},{leg_top + h*0.14:.1f} L{cx + r*0.22:.1f},{fy - 4:.1f} L{cx + r*1.08:.1f},{fy - 4:.1f} L{cx + r*1.0:.1f},{leg_top:.1f} Z" fill="{S.hx(suit_col)}"/>')
    if not sil:
        doc.add(f'<line x1="{cx - r*0.64:.1f}" y1="{fy - 10:.1f}" x2="{cx - r*0.64:.1f}" y2="{fy - 4:.1f}" stroke="{S.hx(neon)}" stroke-width="4"/>')
        doc.add(f'<line x1="{cx + r*0.64:.1f}" y1="{fy - 10:.1f}" x2="{cx + r*0.64:.1f}" y2="{fy - 4:.1f}" stroke="{S.hx(neon)}" stroke-width="4"/>')

    # High-collar techwear jacket
    sg = doc.lin_grad([(0.0, S.mix(suit_col, neon, 0.16), 1.0), (1.0, pal["near"], 1.0)])
    doc.add(f'<path d="M{cx - r*1.55:.1f},{torso_top + r*0.32:.1f} C{cx - r*1.15:.1f},{torso_top:.1f} {cx + r*1.15:.1f},{torso_top:.1f} {cx + r*1.55:.1f},{torso_top + r*0.32:.1f} L{cx + r*1.45:.1f},{leg_top + r*0.8:.1f} L{cx - r*1.45:.1f},{leg_top + r*0.8:.1f} Z" fill="{sg}"/>')
    if not sil:
        doc.add(f'<path d="M{cx - r*0.95:.1f},{torso_top + r*0.28:.1f} L{cx:.1f},{torso_top + r*1.5:.1f} L{cx + r*0.95:.1f},{torso_top + r*0.28:.1f}" fill="none" stroke="{S.hx(neon)}" stroke-width="2.6"/>')

    if prop in ("coffee", "tea") and not sil and not back:
        S.draw_held_coffee_cup(doc, cx + (r * 0.95 if is_fem else -r * 0.95), torso_top + r * 2.2)

    # Seamless neck
    doc.add(f'<path d="M{cx - r*0.30:.1f},{head_cy + r*0.58:.1f} L{cx + r*0.30:.1f},{head_cy + r*0.58:.1f} L{cx + r*0.38:.1f},{torso_top + r*0.42:.1f} L{cx - r*0.38:.1f},{torso_top + r*0.42:.1f} Z" fill="{S.hx(skin_bot)}"/>')

    if back or sil:
        doc.add(f'<circle cx="{cx:.1f}" cy="{head_cy:.1f}" r="{r*1.02:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, cx, head_cy, r, face, skin_top, skin_bot, style="scifi", iris_col=neon, rim_col=pal["glow"])
        doc.add(
            f'<path d="M{cx - r*1.08:.1f},{head_cy - r*0.08:.1f} '
            f'C{cx - r*1.18:.1f},{head_cy - r*1.18:.1f} {cx - r*0.4:.1f},{head_cy - r*1.50:.1f} {cx:.1f},{head_cy - r*1.50:.1f} '
            f'C{cx + r*0.5:.1f},{head_cy - r*1.50:.1f} {cx + r*1.18:.1f},{head_cy - r*1.14:.1f} {cx + r*1.08:.1f},{head_cy - r*0.08:.1f} '
            f'C{cx + r*0.82:.1f},{head_cy - r*0.46:.1f} {cx + r*0.45:.1f},{head_cy - r*0.46:.1f} {cx + r*0.14:.1f},{head_cy - r*0.14:.1f} '
            f'C{cx - r*0.18:.1f},{head_cy - r*0.54:.1f} {cx - r*0.65:.1f},{head_cy - r*0.42:.1f} {cx - r*0.90:.1f},{head_cy - r*0.08:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        doc.add(f'<path d="M{cx + r*0.50:.1f},{head_cy - r*1.36:.1f} C{cx + r*0.96:.1f},{head_cy - r*1.10:.1f} {cx + r*1.16:.1f},{head_cy - r*0.52:.1f} {cx + r*1.06:.1f},{head_cy - r*0.06:.1f}" fill="none" stroke="{S.hx(neon)}" stroke-width="{max(1.5, r*0.08):.1f}" opacity="0.72" stroke-linecap="round"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    light = info["light"] if info["light"] in SCIFI_PAL else "night"
    bp = SCIFI_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, seed)

    def t(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return S.shift(c, hue_deg * 0.75, sat_mul)

    pal = {
        "sky": [(o, t(c)) for o, c in bp["sky"]],
        "glow": t(bp["glow"]), "far": t(bp["far"]), "mid": t(bp["mid"]),
        "near": t(bp["near"]), "acc": t(bp["acc"]), "water": t(bp["water"]),
    }

    r_sc = random.Random(G.make_seed("svg_scifi", spec, seed, info["n"]))
    doc = S.SVGDoc(seed)
    doc.sky_rect(pal["sky"], 0.0, 0.0, 0.25, 1.0)

    family, sub = G.classify_scene(info, seed)
    frame = str(info["frame"] or "mid").lower()
    if frame == "window" and family == "indoor":
        frame = "mid"
    pos = info["pos"]
    ref_x = 960.0 if pos == "c" else (580.0 if pos == "l" else 1340.0)

    if frame == "hands":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.68"/>')
        S.draw_vector_hands_closeup(doc, "scifi", (48, 62, 108), (74, 52, 114), pal["acc"], pal["glow"], (252, 228, 218), (232, 194, 182), info["prop"])
        return S.finish_svg_card(doc, info, "scifi", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, 785.0, None, 0.0, seed)

    ground, orb_xy, orb_r = _draw_scifi_scene(doc, family, sub, light, frame, pal, r_sc)
    S.draw_vector_landmark(doc, info["landmark"], pos, info["view"], 595.0 if family == "water" else ground - 165.0,
                           pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "scifi")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "scifi", r_sc)

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")

    if frame != "still" and roles:
        fig_h = 260.0 if frame == "far" else (650.0 if frame == "close" else 390.0)
        foot_y = ground + (315.0 if frame == "close" else (140.0 if frame == "mid" else 35.0))
        if len(roles) == 2:
            gap = 105.0 if pose == "hug" else (240.0 if pose == "apart" else 142.0)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                _draw_scifi_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"])
        else:
            _draw_scifi_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"])

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "scifi", r_sc, has_people=bool(roles and frame != "still"))

    return S.finish_svg_card(doc, info, "scifi", pal["near"], pal["glow"], pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, seed)
