"""16 brand-new full-canvas Pillow world scenes shared and stylised across modern, ancient, cute, and scifi engines."""
from __future__ import annotations

import math
import random
from typing import Any, Dict, Optional, Tuple

from . import card_gemini as G

W, H = G.W, G.H

WATER_WORLDS = frozenset({"lighthouse_cliff", "aquarium", "autumn_gorge", "rooftop_skyline"})
ENCLOSED_WORLDS = frozenset({"conservatory", "concert_stage", "aquarium", "cathedral_hall", "metro_platform"})


def _norm_pal(style: str, pal: Dict[str, Tuple[int, int, int]]) -> Dict[str, Tuple[int, int, int]]:
    if style == "ancient":
        return {
            "far": pal["ink_far"], "mid": pal["ink_mid"], "near": pal["ink_near"],
            "acc": pal["vermilion"], "glow": pal["gold"], "water": pal["ink_far"],
            "ivory": pal["paper2"], "jade": pal["mineral"],
        }
    if style == "cute":
        return {
            "far": pal["hill0"], "mid": pal["hill1"], "near": pal["cocoa"],
            "acc": pal["accent"], "glow": pal["glow"], "water": pal["sky0"],
            "ivory": (255, 248, 240), "jade": pal["hill2"],
        }
    if style == "scifi":
        return {
            "far": pal["far"], "mid": pal["mid"], "near": pal["near"],
            "acc": pal["neon2"], "glow": pal["neon1"], "water": pal["sky2"],
            "ivory": (230, 246, 255), "jade": pal["planet"],
        }
    return {
        "far": pal["far"], "mid": pal["mid"], "near": pal["near"],
        "acc": pal["accent"], "glow": pal["glow"], "water": pal["water"],
        "ivory": (255, 248, 240), "jade": pal["mid"],
    }


def draw_world_pillow(
    c: G.Canvas,
    style: str,
    sub: str,
    info: Dict[str, Any],
    pal: Dict[str, Tuple[int, int, int]],
    orb_xy: Optional[Tuple[float, float]],
    orb_r: float,
    v: int = 0,
) -> Tuple[float, Optional[int]]:
    """Render one of the 16 brand-new full-screen architectural worlds onto a Pillow `Canvas`."""
    p = _norm_pal(style, pal)
    r = c.r
    far, mid, near = G.rgba(p["far"], 235), G.rgba(p["mid"], 246), G.rgba(p["near"], 255)
    acc, glow = G.rgba(p["acc"], 240), G.rgba(p["glow"], 245)
    ivory, jade = G.rgba(p["ivory"], 240), G.rgba(p["jade"], 232)
    flip = (v == 1)
    ground = 905.0
    water_y: Optional[int] = None

    if sub not in ENCLOSED_WORLDS:
        if info["light"] in ("night", "dusk") or style == "scifi" or sub == "observatory":
            for _ in range(95 if sub == "observatory" else 55):
                c.glow_dot(r.uniform(30, W - 30), r.uniform(25, 480), r.uniform(1.5, 3.2), p["ivory"], 200)
        if orb_xy is not None and info["weather"] != "rain":
            c.ell(orb_xy[0], orb_xy[1], orb_r, orb_r, fill=G.rgba(p["glow"], 242))
            if style == "scifi":
                c.arc(orb_xy[0], orb_xy[1] + 10, orb_r * 1.75, orb_r * 0.34, -18, 198, G.rgba(p["glow"], 200), 4.0)

    if sub == "amusement":
        wx = 590.0 if flip else 1310.0
        tx = 1380.0 if flip else 470.0
        wy, rad = 430.0, 245.0
        c.poly([(-40, 860), (-40, 680), (480, 610), (960, 665), (1460, 600), (W + 40, 660), (W + 40, 860)], fill=far)
        c.line([(wx, wy), (wx - 125, 860)], p["near"], 10.0)
        c.line([(wx, wy), (wx + 125, 860)], p["near"], 10.0)
        c.ell(wx, wy, rad, rad, fill=None, outline=mid if style != "scifi" else glow, w=10.0)
        c.ell(wx, wy, rad * 0.78, rad * 0.78, fill=None, outline=acc, w=3.5)
        for i in range(12):
            ang = math.radians(i * 30 + v * 10)
            gx, gy = wx + rad * math.cos(ang), wy + rad * math.sin(ang)
            c.line([(wx, wy), (gx, gy)], mid, 3.0)
            c.glow_dot(gx, gy, 18, p["glow"] if i % 2 == 0 else p["acc"], 175)
            c.rect(gx - 14, gy + 2, gx + 14, gy + 28, fill=acc if i % 2 == 0 else glow, outline=near, w=2.0, r=6.0)
        c.poly([(tx - 165, 860), (tx - 145, 650), (tx + 145, 650), (tx + 165, 860)], fill=mid)
        c.poly([(tx - 185, 655), (tx, 520), (tx + 185, 655)], fill=acc, outline=near, w=3.5)
        c.poly([(tx - 95, 655), (tx, 520), (tx + 95, 655)], fill=ivory)
        for bx in range(140, 1820, 165):
            by = 195 + 100 * math.sin(math.pi * bx / 1920.0)
            c.glow_dot(bx, by, 14, p["glow"], 195)

    elif sub == "observatory":
        ox = 540.0 if flip else 1380.0
        for sy in range(0, 16):
            t = sy / 15.0
            c.glow_dot(80 + t * 1760, 520 - t * 440, 85, p["acc"] if style == "scifi" else p["glow"], 34)
        c.poly([(-40, 860), (-40, 695), (440, 565), (960, 645), (1480, 560), (W + 40, 675), (W + 40, 860)], fill=far)
        c.poly([(-40, 865), (960, 645), (W + 40, 865)], fill=mid)
        c.rect(ox - 160, 540, ox + 160, 770, fill=near, outline=mid, w=4.0, r=12.0)
        c.pieslice(ox, 550, 175, 175, 180, 360, fill=mid if style != "scifi" else far, outline=glow, w=4.0)
        t_dir = 1 if flip else -1
        c.line([(ox, 450), (ox + t_dir * 165, 315)], p["ivory"], 22.0)
        c.line([(ox + t_dir * 165, 315), (ox + t_dir * 410, 115)], G.rgba(p["glow"], 55), 52.0)
        c.glow_dot(ox, 625, 36, p["glow"], 200)

    elif sub == "lighthouse_cliff":
        lx = 360.0 if flip else 1540.0
        water_y = 635
        c.rect(0, 635, W, H, fill=G.rgba(p["water"], 225))
        if flip:
            c.poly([(-40, 865), (-40, 445), (480, 475), (735, 705), (650, 865)], fill=near)
            c.poly([(lx + 16, 240), (W + 40, 110), (W + 40, 430), (lx + 16, 272)], fill=G.rgba(p["glow"], 56))
        else:
            c.poly([(W + 40, 865), (W + 40, 445), (1420, 475), (1165, 705), (1250, 865)], fill=near)
            c.poly([(lx - 16, 240), (-40, 110), (-40, 430), (lx - 16, 272)], fill=G.rgba(p["glow"], 56))
        c.poly([(lx - 42, 480), (lx - 24, 245), (lx + 24, 245), (lx + 42, 480)], fill=ivory, outline=near, w=4.0)
        c.rect(lx - 34, 340, lx + 34, 382, fill=acc)
        c.rect(lx - 28, 220, lx + 28, 250, fill=glow, r=4.0)
        c.poly([(lx - 34, 222), (lx, 186), (lx + 34, 222)], fill=acc)
        c.glow_dot(lx, 236, 46, p["glow"], 225)

    elif sub == "shrine_torii":
        c.poly([(0, 865), (480, 540), (1440, 540), (W, 865)], fill=mid)
        c.poly([(-40, 680), (320, 430), (620, 560), (620, 865), (-40, 865)], fill=far)
        c.poly([(W + 40, 680), (1600, 430), (1300, 560), (1300, 865), (W + 40, 865)], fill=far)
        vx = 960.0 + (85.0 if flip else (-85.0 if v == 2 else 0.0))
        vy = 525.0
        gate_col = jade if style == "scifi" else acc
        for sc_f in (0.18, 0.28, 0.42, 0.62, 0.92, 1.32):
            gw, gh = 450 * sc_f, 400 * sc_f
            gy = vy + 185 * sc_f
            gx = vx + (960.0 - vx) * (sc_f * 0.6)
            pw = max(6.0, 26 * sc_f)
            c.rect(gx - gw * 0.5, gy - gh, gx - gw * 0.5 + pw, gy, fill=gate_col)
            c.rect(gx + gw * 0.5 - pw, gy - gh, gx + gw * 0.5, gy, fill=gate_col)
            c.rect(gx - gw * 0.60, gy - gh, gx + gw * 0.60, gy - gh + pw, fill=near if style == "scifi" else gate_col, r=4.0)
            c.rect(gx - gw * 0.50, gy - gh * 0.78, gx + gw * 0.50, gy - gh * 0.78 + pw * 0.7, fill=gate_col)
        for lx in (290, 1630):
            c.glow_dot(lx, 625, 36, p["glow"], 200)
            c.rect(lx - 18, 605, lx + 18, 648, fill=glow, r=4.0)
            c.rect(lx - 12, 648, lx + 12, 840, fill=near)

    elif sub == "conservatory":
        c.rect(120, 80, 1800, 855, fill=G.rgba(p["far"], 65))
        rib = glow if style == "scifi" else near
        for rx in (320, 640, 960, 1280, 1600):
            c.line([(rx, 855), (960 + (rx - 960) * 0.45, 110), (960, 45)], rib, 5.5)
        for ay in (260, 440, 610):
            c.line([(120, ay), (960, ay - 60), (1800, ay)], rib, 4.5)
        c.poly([(480, 140), (820, 140), (1240, 855), (740, 855)], fill=G.rgba(p["glow"], 44))
        for px, py, rad in ((220, 670, 120), (390, 720, 98), (1530, 710, 112), (1710, 660, 126)):
            c.ell(px, py, rad, rad, fill=mid)
            c.ell(px - 22, py - 24, rad * 0.55, rad * 0.55, fill=jade if style != "scifi" else acc)
        for vx0 in (300, 620, 960, 1300, 1620):
            vh = 140 + (vx0 * 7) % 125
            c.line([(vx0, 85), (vx0 + 12, 85 + vh * 0.5), (vx0, 85 + vh)], acc, 4.0)
            c.ell(vx0, 85 + vh, 14, 14, fill=glow)

    elif sub == "sakura_crossing":
        water_y = 635
        c.rect(0, 615, W, 815, fill=G.rgba(p["water"], 205))
        c.rect(0, 765, W, 850, fill=mid)
        for ry in (760, 784):
            c.line([(0, ry), (W, ry)], p["near"], 6.5)
        px = 1490.0 if flip else 430.0
        b_dir = -1 if flip else 1
        c.rect(px - 14, 285, px + 14, 855, fill=near)
        bx1, by1 = px + b_dir * 420.0, 600.0
        c.line([(px, 625), (bx1, by1)], (255, 212, 71, 245), 16.0)
        c.glow_dot(px - 18, 420, 22, (255, 76, 86), 235)
        c.glow_dot(px + 18, 420, 22, (255, 76, 86), 235)
        blossom_rgb = (255, 194, 214) if style != "scifi" else p["acc"]
        blossom = G.rgba(blossom_rgb, 228)
        cx_b = 190 if not flip else 1730
        c.ell(cx_b, 245, 170, 150, fill=blossom)
        c.ell(cx_b + (140 if not flip else -140), 205, 135, 115, fill=G.rgba(G.lerp_rgb(blossom_rgb, p["ivory"], 0.35), 220))
        for _ in range(28):
            c.ell(r.uniform(80, W - 80), r.uniform(140, 820), 7, 4, fill=blossom)

    elif sub == "concert_stage":
        c.rect(0, 0, W, H, fill=near)
        c.rect(140, 95, 1780, 132, fill=mid, outline=glow, w=3.0, r=6.0)
        for idx, lx in enumerate((260, 610, 960, 1310, 1660)):
            tx = 960 + (idx - 2) * 260 + (-90 if flip else 90)
            col_rgb = p["glow"] if idx % 2 == 0 else p["acc"]
            c.poly([(lx - 22, 130), (lx + 22, 130), (tx + 210, 845), (tx - 210, 845)], fill=G.rgba(col_rgb, 48))
            c.glow_dot(lx, 132, 32, col_rgb, 225)
        c.rect(0, 835, W, H, fill=mid)
        c.line([(0, 835), (W, 835)], p["glow"], 4.5)
        for bx, by in ((260, 920), (540, 965), (960, 945), (1380, 960), (1680, 915)):
            c.glow_dot(bx, by, 34, p["acc"] if bx % 3 == 0 else p["glow"], 155)
        return 910.0, None

    elif sub == "aquarium":
        water_y = 650
        c.rect(0, 0, W, H, fill=G.rgba(p["water"], 232))
        for sx in (360, 780, 1180, 1520):
            c.poly([(sx, 0), (sx + 160, 0), (sx + 340, 860), (sx + 60, 860)], fill=G.rgba(p["glow"], 38))
        c.arc(960, 860, 820, 620, 180, 360, G.rgba(p["glow"], 145), 9.0)
        c.arc(960, 860, 600, 450, 180, 360, G.rgba(p["glow"], 95), 4.5)
        for jx, jy, jr in ((390, 290, 46), (1490, 260, 56), (1230, 410, 34), (620, 430, 38)):
            c.glow_dot(jx, jy, jr * 1.4, p["acc"] if jx > 1000 else p["glow"], 140)
            c.pieslice(jx, jy, jr, jr * 0.8, 180, 360, fill=G.rgba(p["ivory"], 185))
            for tx in (-jr * 0.45, 0, jr * 0.45):
                c.line([(jx + tx, jy), (jx + tx + 8, jy + 48), (jx + tx - 8, jy + 96)], G.rgba(p["glow"], 165), 2.5)

    elif sub == "hotair_sky":
        for cx0, cy0, rx, ry in ((260, 750, 340, 130), (740, 780, 420, 145), (1260, 755, 380, 135), (1710, 775, 340, 130)):
            c.ell(cx0, cy0, rx, ry, fill=G.rgba(G.lerp_rgb(p["glow"], p["ivory"], 0.65), 220))
        balloons = ((310, 280, 62, p["acc"]), (640, 415, 42, p["jade"]), (1240, 220, 74, p["acc"]), (1540, 360, 52, p["mid"]), (1730, 240, 38, p["glow"]))
        if flip:
            balloons = tuple((W - bx, by, br, col) for bx, by, br, col in balloons)
        for bx, by, br, col in balloons:
            c.glow_dot(bx, by, br * 0.9, p["glow"], 85)
            c.ell(bx, by, br, br * 1.18, fill=G.rgba(col, 240), outline=near, w=2.5)
            c.rect(bx - br * 0.22, by + br * 1.28, bx + br * 0.22, by + br * 1.56, fill=near, r=3.0)

    elif sub == "alley_shops":
        vx = 960.0 + (-110.0 if flip else 110.0)
        c.poly([(0, 120), (vx, 490), (vx, 640), (0, 880)], fill=mid)
        c.poly([(W, 120), (vx, 490), (vx, 640), (W, 880)], fill=G.rgba(G.lerp_rgb(p["mid"], p["near"], 0.35), 245))
        c.poly([(0, 880), (vx, 640), (W, 880)], fill=near)
        for side in (-1, 1):
            for step in (0.28, 0.52, 0.78):
                wx = 960 + side * (165 + step * 590)
                wy = 550 - step * 110
                ww, wh = 90 + step * 115, 110 + step * 110
                c.glow_dot(wx, wy + wh * 0.4, ww * 0.55, p["glow"], 145)
                c.rect(wx - ww * 0.5, wy, wx + ww * 0.5, wy + wh, fill=glow if step < 0.7 else acc, r=8.0)
                c.poly([(wx - ww * 0.56, wy), (wx + ww * 0.56, wy), (wx + ww * 0.65, wy + 28), (wx - ww * 0.65, wy + 28)], fill=acc)
        return 910.0, None

    elif sub == "windmill_valley":
        wx = 510.0 if flip else 1410.0
        c.poly([(-40, 865), (-40, 660), (480, 565), (960, 645), (1440, 560), (W + 40, 645), (W + 40, 865)], fill=far)
        c.poly([(-40, 865), (-40, 745), (540, 660), (1040, 725), (1500, 650), (W + 40, 725), (W + 40, 865)], fill=mid)
        c.poly([(wx - 68, 720), (wx - 36, 405), (wx + 36, 405), (wx + 68, 720)], fill=ivory, outline=near, w=4.5)
        c.poly([(wx - 44, 410), (wx, 345), (wx + 44, 410)], fill=acc, outline=near, w=3.5)
        hub_x, hub_y = wx, 428.0
        for a in (28, 118, 208, 298):
            rad = math.radians(a + v * 15)
            bx, by = hub_x + 175 * math.cos(rad), hub_y + 175 * math.sin(rad)
            c.line([(hub_x, hub_y), (bx, by)], p["near"], 7.0)
            px_o, py_o = -24 * math.sin(rad), 24 * math.cos(rad)
            c.poly([(hub_x + 36 * math.cos(rad), hub_y + 36 * math.sin(rad)), (bx, by), (bx + px_o, by + py_o),
                    (hub_x + 36 * math.cos(rad) + px_o, hub_y + 36 * math.sin(rad) + py_o)],
                   fill=glow if style == "scifi" else ivory, outline=near, w=2.0)
        c.ell(hub_x, hub_y, 14, 14, fill=acc)

    elif sub == "cathedral_hall":
        c.rect(0, 0, W, H, fill=G.rgba(G.lerp_rgb(p["near"], p["mid"], 0.35), 248))
        glass_cols = (p["glow"], p["acc"], p["jade"], p["glow"])
        for idx, ax in enumerate((340, 750, 1170, 1580)):
            c.rect(ax - 125, 290, ax + 125, 700, fill=G.rgba(p["water"], 160), outline=near, w=9.0, r=18.0)
            c.ell(ax, 320, 72, 72, fill=G.rgba(glass_cols[idx], 165), outline=near, w=4.5)
            c.poly([(ax - 95, 700), (ax + 95, 700), (ax + 240, H), (ax + 20, H)], fill=G.rgba(glass_cols[idx], 42))

    elif sub == "camp_bonfire":
        c.poly([(-40, 680), (120, 390), (240, 650), (370, 350), (520, 690), (1380, 680), (1520, 340), (1680, 655), (1810, 385), (W + 40, 680), (W + 40, 865), (-40, 865)], fill=near)
        tx = 460.0 if not flip else 1460.0
        fx = 1360.0 if not flip else 560.0
        c.poly([(tx - 150, 835), (tx, 540), (tx + 150, 835)], fill=acc, outline=near, w=5.0)
        c.glow_dot(tx, 720, 58, p["glow"], 195)
        c.poly([(tx - 62, 835), (tx, 620), (tx + 62, 835)], fill=glow)
        c.glow_dot(fx, 785, 95, (255, 168, 72), 215)
        c.poly([(fx - 46, 845), (fx - 18, 695), (fx, 655), (fx + 18, 695), (fx + 46, 845)], fill=(255, 125, 59, 240))
        c.poly([(fx - 24, 845), (fx, 700), (fx + 24, 845)], fill=(255, 230, 138, 245))
        return 910.0, None

    elif sub == "metro_platform":
        c.rect(0, 0, W, H, fill=G.rgba(G.lerp_rgb(p["near"], p["mid"], 0.40), 250))
        c.poly([(0, 105), (W, 105), (1380, 450), (540, 450)], fill=mid)
        c.poly([(540, 450), (1380, 450), (W, 880), (0, 880)], fill=near)
        for lx in (420, 960, 1500):
            c.glow_dot(lx, 210, 50, p["glow"], 175)
            c.rect(lx - 90, 195, lx + 90, 217, fill=glow, r=6.0)
        c.rect(640, 295, 1280, 359, fill=near, outline=acc, w=4.0, r=8.0)
        c.line([(690, 327), (1230, 327)], p["glow"], 6.0)
        tx = 460.0 if not flip else 1460.0
        c.rect(tx - 150, 470, tx + 150, 715, fill=ivory if style != "scifi" else mid, outline=near, w=5.0, r=26.0)
        c.glow_dot(tx - 80, 620, 42, p["glow"], 235)
        c.glow_dot(tx + 80, 620, 42, p["glow"], 235)
        c.poly([(0, 795), (580, 705), (1340, 705), (W, 795), (W, 818), (0, 818)], fill=(248, 200, 66, 225))
        return 910.0, None

    elif sub == "autumn_gorge":
        water_y = 635
        c.rect(0, 615, W, H, fill=G.rgba(p["water"], 220))
        c.poly([(-40, 855), (-40, 240), (420, 410), (620, 660)], fill=near)
        c.poly([(W + 40, 855), (W + 40, 220), (1500, 400), (1280, 660)], fill=near)
        c.poly([(460, 665), (960, 565), (1460, 665), (1460, 705), (960, 610), (460, 705)], fill=acc, outline=near, w=3.5)
        leaf_c = G.rgba((232, 96, 68) if style != "scifi" else p["acc"], 232)
        for mx, my, mr in ((180, 290, 140), (370, 360, 110), (1560, 345, 120), (1750, 275, 145)):
            c.ell(mx, my, mr, mr, fill=leaf_c)
            c.ell(mx + 26, my + 16, mr * 0.62, mr * 0.62, fill=G.rgba(p["glow"], 145))

    else:  # "rooftop_skyline"
        water_y = 650
        c.rect(0, 645, W, 860, fill=G.rgba(p["water"], 200))
        x = -10.0
        for idx in range(20):
            bw = r.uniform(65, 125)
            bh = r.uniform(135, 365) if idx % 3 != 0 else r.uniform(260, 415)
            by = 645.0 - bh
            c.rect(x, by, x + bw, 655, fill=mid, outline=glow if style == "scifi" else near, w=1.8)
            if idx % 2 == 0:
                c.glow_dot(x + bw * 0.5, by, 14, p["acc"], 190)
            for wy in range(int(by + 24), 630, 28):
                for wx in range(int(x + 14), int(x + bw - 14), 22):
                    if r.random() < 0.42:
                        c.rect(wx, wy, wx + 10, wy + 14, fill=G.rgba(p["glow"], r.randint(120, 220)))
            x += bw + r.uniform(4, 18)
        c.rect(0, 700, W, 795, fill=G.rgba(p["glow"], 38))
        c.line([(0, 700), (W, 700)], p["ivory"] if style != "scifi" else p["glow"], 5.5)

    c.rect(0, 835, W, H, fill=near)
    return ground, water_y
