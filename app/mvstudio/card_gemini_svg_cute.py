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


def _draw_cute_scene(
    doc: S.SVGDoc,
    family: str,
    sub: str,
    light: str,
    frame: str,
    pal: Dict[str, Any],
    r: random.Random,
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
        ox, oy = 1480.0, 215.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 210, glow, 0.78)
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="58" fill="{S.hx(glow)}"/>')
        doc.add(f'<circle cx="{ox + 20:.1f}" cy="{oy - 12:.1f}" r="48" fill="{S.hx(pal["sky"][0][1])}"/>')
        for _ in range(32):
            sx, sy, sr = r.uniform(60, W - 60), r.uniform(40, 380), r.uniform(2, 5)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#fffbe2" opacity="0.88"/>')
    else:
        ox, oy = 1450.0, 225.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 240, glow, 0.85)
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="66" fill="{S.hx(glow)}"/>')

    if family == "indoor":
        wall = S.mix(pal["sky"][1][1], (255, 246, 236), 0.55)
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(wall)}"/>')
        doc.add(f'<rect x="300" y="95" width="1320" height="545" rx="34" fill="{doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])}" stroke="#fffaf4" stroke-width="16"/>')
        doc.add(f'<line x1="960" y1="95" x2="960" y2="640" stroke="#fffaf4" stroke-width="10"/>')
        doc.add(f'<rect x="0" y="{ground - 20:.1f}" width="{W}" height="{H - ground + 20:.1f}" fill="{S.hx(S.mix(mid, (238, 220, 198), 0.5))}"/>')
        return ground, orb_xy, orb_r

    for cx0, cy0, sc in ((320, 185, 1.15), (780, 130, 0.85), (1240, 210, 1.25), (1680, 160, 0.9)):
        _draw_cotton_cloud(doc, cx0, cy0, sc, (255, 252, 248) if light != "night" else far)

    if family == "water":
        wg = doc.lin_grad([(0.0, water, 1.0), (1.0, S.mix(water, near, 0.35), 1.0)])
        doc.add(f'<rect x="0" y="625" width="{W}" height="{ground - 625:.1f}" fill="{wg}"/>')
        for wy in range(648, int(ground) - 10, 28):
            wx = 260 + (wy * 37) % 1100
            doc.add(f'<path d="M{wx},{wy} Q{wx + 45},{wy - 8} {wx + 90},{wy}" fill="none" stroke="#fffdf8" stroke-width="3" opacity="0.48" stroke-linecap="round"/>')

    # Soft rolling pastel hills
    doc.add(f'<path d="M-20,{ground + 20} C340,560 660,565 960,635 C1280,555 1620,560 1940,630 L1940,{ground + 30} Z" fill="{S.hx(far)}" opacity="0.92"/>')
    doc.add(f'<path d="M-20,{ground + 25} C380,625 760,665 1140,635 C1480,605 1740,645 1940,675 L1940,{ground + 35} Z" fill="{S.hx(mid)}"/>')

    # Whimsical storybook cottage silhouette on far left hill if garden/urban
    if family in ("garden", "urban", "snow"):
        hx0, hy0 = 240.0, 650.0
        doc.add(f'<rect x="{hx0 - 42}" y="{hy0 - 52}" width="84" height="56" rx="8" fill="#fff7ee"/>')
        doc.add(f'<path d="M{hx0 - 54},{hy0 - 48} Q{hx0},{hy0 - 94} {hx0 + 54},{hy0 - 48} Z" fill="{S.hx(acc)}"/>')
        doc.glow(hx0, hy0 - 24, 24, glow, 0.72)
        doc.add(f'<circle cx="{hx0}" cy="{hy0 - 24}" r="11" fill="#ffe794"/>')

    fg_g = doc.lin_grad([(0.0, mid if family != "snow" else (246, 250, 255), 1.0), (1.0, near if family != "snow" else (216, 228, 246), 1.0)])
    doc.add(f'<path d="M-20,{ground + 12:.1f} Q480,{ground - 36:.1f} 960,{ground - 12:.1f} Q1440,{ground + 12:.1f} 1940,{ground - 22:.1f} L1940,{H} L-20,{H} Z" fill="{fg_g}"/>')
    # Tiny daisies dotted on meadow grass
    if family in ("garden", "mountain"):
        for _ in range(18):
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
) -> None:
    scale_role = {"child": 0.70, "father": 1.04, "mother": 0.96, "grandma": 0.90, "grandpa": 0.92}.get(role, 1.0)
    h *= scale_role
    # Chibi storybook proportions: large expressive head (1:3.6)!
    r = h * 0.125
    sit_shift = h * 0.16 if pose == "sit" else (-h * 0.08 if pose == "jump" else 0.0)
    fy = foot_y + sit_shift
    leg_top = fy - h * 0.34
    torso_top = fy - h * 0.62
    head_cy = torso_top - r * 1.18

    is_fem = role in ("girl", "mother", "grandma")
    prng = random.Random((seed & 0xFFFF) + (17 if is_fem else 31))
    hair_col = prng.choice(CUTE_HAIR) if role not in ("grandma", "grandpa") else (206, 208, 220)
    wear_col = prng.choice(CUTE_WEAR)
    skin_top, skin_bot = (255, 232, 218), (246, 208, 190)
    if sil:
        hair_col = wear_col = skin_top = skin_bot = pal["near"]

    doc.add("<g>")
    # Back hair / twin tails for cute persona
    if is_fem:
        doc.add(f'<ellipse cx="{cx:.1f}" cy="{head_cy + r*0.55:.1f}" rx="{r*1.25:.1f}" ry="{r*1.35:.1f}" fill="{S.hx(hair_col)}"/>')
        doc.add(f'<circle cx="{cx - r*1.12:.1f}" cy="{head_cy + r*0.75:.1f}" r="{r*0.42:.1f}" fill="{S.hx(hair_col)}"/>')
        doc.add(f'<circle cx="{cx + r*1.12:.1f}" cy="{head_cy + r*0.75:.1f}" r="{r*0.42:.1f}" fill="{S.hx(hair_col)}"/>')

    # Short boots & legs
    doc.add(f'<rect x="{cx - r*0.65:.1f}" y="{leg_top:.1f}" width="{r*0.42:.1f}" height="{fy - leg_top:.1f}" rx="6" fill="{S.hx(skin_bot if is_fem else (92, 98, 128))}"/>')
    doc.add(f'<rect x="{cx + r*0.23:.1f}" y="{leg_top:.1f}" width="{r*0.42:.1f}" height="{fy - leg_top:.1f}" rx="6" fill="{S.hx(skin_bot if is_fem else (92, 98, 128))}"/>')
    doc.add(f'<ellipse cx="{cx - r*0.46:.1f}" cy="{fy:.1f}" rx="{r*0.46:.1f}" ry="{r*0.24:.1f}" fill="#fff8f2"/>')
    doc.add(f'<ellipse cx="{cx + r*0.46:.1f}" cy="{fy:.1f}" rx="{r*0.46:.1f}" ry="{r*0.24:.1f}" fill="#fff8f2"/>')

    # Soft rounded storybook dress / cozy sweater tunic
    wg = doc.lin_grad([(0.0, wear_col, 1.0), (1.0, S.mix(wear_col, (90, 72, 110), 0.25), 1.0)])
    bot_w = r * (1.72 if is_fem else 1.25)
    doc.add(f'<path d="M{cx - r*1.12:.1f},{torso_top + r*0.18:.1f} C{cx - r*0.75:.1f},{torso_top - r*0.04:.1f} {cx + r*0.75:.1f},{torso_top - r*0.04:.1f} {cx + r*1.12:.1f},{torso_top + r*0.18:.1f} L{cx + bot_w:.1f},{leg_top + r*0.35:.1f} Q{cx:.1f},{leg_top + r*0.55:.1f} {cx - bot_w:.1f},{leg_top + r*0.35:.1f} Z" fill="{wg}"/>')
    # Cozy rounded Peter Pan collar
    if not sil:
        doc.add(f'<ellipse cx="{cx - r*0.32:.1f}" cy="{torso_top + r*0.22:.1f}" rx="{r*0.36:.1f}" ry="{r*0.18:.1f}" fill="#fffbf5"/>')
        doc.add(f'<ellipse cx="{cx + r*0.32:.1f}" cy="{torso_top + r*0.22:.1f}" rx="{r*0.36:.1f}" ry="{r*0.18:.1f}" fill="#fffbf5"/>')

    # Arms + held pastel umbrella / coffee
    if (pose == "umbrella" or prop == "umbrella") and not sil:
        uy = head_cy - r * 2.15
        doc.add(f'<line x1="{cx + r*0.3:.1f}" y1="{torso_top + r*1.2:.1f}" x2="{cx + r*0.3:.1f}" y2="{uy - r*0.8:.1f}" stroke="#9a7b6c" stroke-width="{max(2.5, r*0.11):.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{cx - r*3.3:.1f},{uy:.1f} C{cx - r*2.3:.1f},{uy - r*2.0:.1f} {cx + r*2.9:.1f},{uy - r*2.0:.1f} {cx + r*3.9:.1f},{uy:.1f} Q{cx + r*0.3:.1f},{uy - r*0.3:.1f} {cx - r*3.3:.1f},{uy:.1f} Z" fill="{S.hx(pal["acc"])}" opacity="0.92"/>')
    elif prop in ("coffee", "tea") and not sil and not back:
        S.draw_held_coffee_cup(doc, cx + (r * 0.9 if is_fem else -r * 0.9), torso_top + r * 1.45)

    # Seamless neck overlapping collarbone & head
    doc.add(f'<path d="M{cx - r*0.28:.1f},{head_cy + r*0.52:.1f} L{cx + r*0.28:.1f},{head_cy + r*0.52:.1f} L{cx + r*0.34:.1f},{torso_top + r*0.38:.1f} L{cx - r*0.34:.1f},{torso_top + r*0.38:.1f} Z" fill="{S.hx(skin_bot)}"/>')

    if back or sil:
        doc.add(f'<circle cx="{cx:.1f}" cy="{head_cy:.1f}" r="{r*1.02:.1f}" fill="{S.hx(hair_col)}"/>')
    else:
        S.draw_vector_face(doc, cx, head_cy, r, face, skin_top, skin_bot, style="cute", iris_col=(88, 60, 72))
        doc.add(
            f'<path d="M{cx - r*1.05:.1f},{head_cy - r*0.05:.1f} '
            f'C{cx - r*1.12:.1f},{head_cy - r*1.16:.1f} {cx - r*0.4:.1f},{head_cy - r*1.45:.1f} {cx:.1f},{head_cy - r*1.45:.1f} '
            f'C{cx + r*0.45:.1f},{head_cy - r*1.45:.1f} {cx + r*1.12:.1f},{head_cy - r*1.16:.1f} {cx + r*1.05:.1f},{head_cy - r*0.05:.1f} '
            f'C{cx + r*0.76:.1f},{head_cy - r*0.42:.1f} {cx + r*0.35:.1f},{head_cy - r*0.45:.1f} {cx:.1f},{head_cy - r*0.18:.1f} '
            f'C{cx - r*0.35:.1f},{head_cy - r*0.45:.1f} {cx - r*0.76:.1f},{head_cy - r*0.42:.1f} {cx - r*1.05:.1f},{head_cy - r*0.05:.1f} Z" '
            f'fill="{S.hx(hair_col)}"/>'
        )
        # Cute beret or hair ribbon accent
        if is_fem:
            doc.add(f'<circle cx="{cx + r*0.86:.1f}" cy="{head_cy - r*0.86:.1f}" r="{r*0.22:.1f}" fill="{S.hx(pal["acc"])}"/>')
        else:
            doc.add(f'<ellipse cx="{cx + r*0.1:.1f}" cy="{head_cy - r*1.18:.1f}" rx="{r*0.86:.1f}" ry="{r*0.32:.1f}" fill="{S.hx(wear_col)}"/>')
    doc.add("</g>")


def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0) -> Image.Image:
    info = G.parse_spec(spec)
    light = info["light"] if info["light"] in CUTE_PAL else "day"
    bp = CUTE_PAL[light]
    hue_deg, sat_mul = G.world_hue(world, seed)

    def t(c: Tuple[int, int, int]) -> Tuple[int, int, int]:
        return S.shift(c, hue_deg * 0.65, sat_mul)

    pal = {
        "sky": [(o, t(c)) for o, c in bp["sky"]],
        "glow": t(bp["glow"]), "far": t(bp["far"]), "mid": t(bp["mid"]),
        "near": t(bp["near"]), "acc": t(bp["acc"]), "water": t(bp["water"]),
    }

    r_sc = random.Random(G.make_seed("svg_cute", spec, seed, info["n"]))
    doc = S.SVGDoc(seed)
    doc.sky_rect(pal["sky"], 0.0, 0.0, 0.25, 1.0)

    family, sub = G.classify_scene(info, seed)
    frame = str(info["frame"] or "mid").lower()
    if frame == "window" and family == "indoor":
        frame = "mid"
    pos = info["pos"]
    ref_x = 960.0 if pos == "c" else (580.0 if pos == "l" else 1340.0)

    if frame == "hands":
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(pal["near"])}" opacity="0.56"/>')
        S.draw_vector_hands_closeup(doc, "cute", (248, 152, 174), (154, 212, 204), pal["acc"], pal["glow"], (255, 232, 218), (246, 208, 190), info["prop"])
        return S.finish_svg_card(doc, info, "cute", pal["near"], (255, 248, 240), pal["mid"], pal["glow"], pal["acc"], ref_x, 795.0, None, 0.0, seed)

    ground, orb_xy, orb_r = _draw_cute_scene(doc, family, sub, light, frame, pal, r_sc)
    S.draw_vector_landmark(doc, info["landmark"], pos, info["view"], 625.0 if family == "water" else ground - 165.0,
                           pal["far"], pal["mid"], pal["near"], pal["glow"], pal["acc"], "cute")
    S.draw_vector_foreground(doc, info["front"], ground, pal["near"], pal["acc"], pal["glow"], "cute", r_sc)

    roles = G.resolve_cast_roles(info["subject"], frame, info["who"], seed)
    cast_seed = G.song_cast_seed(world, seed)
    pose = G.resolve_pose(info["subject"], frame, info["weather"])
    back = G.is_back_view(info["subject"], frame)
    sil = frame in ("moon", "sil")

    if frame != "still" and roles:
        fig_h = 250.0 if frame == "far" else (610.0 if frame == "close" else 365.0)
        foot_y = ground + (295.0 if frame == "close" else (120.0 if frame == "mid" else 28.0))
        if len(roles) == 2:
            gap = 104.0 if pose == "hug" else (240.0 if pose == "apart" else 148.0)
            for idx, rl in enumerate(roles):
                px = ref_x + (-gap * 0.5 if idx == 0 else gap * 0.5)
                _draw_cute_person(doc, px, foot_y, fig_h, rl, pose, info["face"], back, pal, cast_seed + idx * 9, sil, info["prop"])
        else:
            _draw_cute_person(doc, ref_x, foot_y, fig_h, roles[0], pose, info["face"], back, pal, cast_seed, sil, info["prop"])

    S.draw_vector_weather(doc, info["weather"], family, pal["glow"], pal["sky"][0][1], r_sc)
    S.draw_vector_props(doc, info["prop"], info, ground, ref_x, orb_xy, orb_r, pal["acc"], pal["glow"], pal["near"], "cute", r_sc, has_people=bool(roles and frame != "still"))

    return S.finish_svg_card(doc, info, "cute", pal["near"], (255, 248, 240), pal["mid"], pal["glow"], pal["acc"], ref_x, ground, orb_xy, orb_r, seed)
