"""16 brand-new full-canvas SVG world scenes shared and stylised across modern, ancient, cute, and scifi engines."""
from __future__ import annotations

import math
import random
from typing import Any, Dict, Optional, Tuple

from . import card_gemini_svg as S

W, H = S.W, S.H

NEW_WORLDS: Tuple[str, ...] = (
    "amusement",
    "observatory",
    "lighthouse_cliff",
    "shrine_torii",
    "conservatory",
    "sakura_crossing",
    "concert_stage",
    "aquarium",
    "hotair_sky",
    "alley_shops",
    "windmill_valley",
    "cathedral_hall",
    "camp_bonfire",
    "metro_platform",
    "autumn_gorge",
    "rooftop_skyline",
)

WATER_WORLDS = frozenset({"lighthouse_cliff", "aquarium", "autumn_gorge", "rooftop_skyline"})
ENCLOSED_WORLDS = frozenset({"conservatory", "concert_stage", "aquarium", "cathedral_hall", "metro_platform"})


def _draw_world_sky_orb(doc: S.SVGDoc, style: str, sub: str, light: str, frame: str,
                        pal: Dict[str, Any], r: random.Random, v: int) -> Tuple[Optional[Tuple[float, float]], float]:
    glow, acc, far = pal["glow"], pal["acc"], pal["far"]
    if sub in ENCLOSED_WORLDS:
        return None, 70.0
    if light in ("night", "dusk") or style == "scifi" or sub == "observatory":
        n_stars = 75 if sub == "observatory" else 42
        for _ in range(n_stars):
            sx, sy = r.uniform(25, W - 25), r.uniform(25, 470)
            sr = r.uniform(0.9, 2.6 if style == "cute" else 2.1)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#fffbe8" opacity="{r.uniform(0.35, 0.9):.2f}"/>')

    orb_xy: Optional[Tuple[float, float]] = None
    orb_r = 76.0
    if frame in ("moon", "sil"):
        orb_xy, orb_r = (960.0, 420.0), 245.0
        doc.glow(960, 420, 430, glow, 0.88)
        doc.add(f'<circle cx="960" cy="420" r="235" fill="{S.hx(S.mix(glow, (255, 255, 255), 0.55))}" opacity="0.94"/>')
    elif light in ("sunset", "golden", "dawn", "dusk", "night") or style in ("scifi", "cute"):
        ox = 440.0 if v == 1 else (1480.0 if v == 0 else 1340.0)
        oy = 230.0 if light == "night" or style in ("cute", "ancient") else 390.0
        orb_xy = (ox, oy)
        doc.glow(ox, oy, 260, glow, 0.80, core=(255, 255, 255) if style == "modern" else None)
        doc.add(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="66" fill="{S.hx(S.mix(glow, (255, 252, 236), 0.55))}" opacity="0.94"/>')
        if style == "scifi":
            doc.add(f'<ellipse cx="{ox:.1f}" cy="{oy + 8:.1f}" rx="124" ry="24" transform="rotate(-14 {ox:.1f} {oy:.1f})" fill="none" stroke="{S.hx(glow)}" stroke-width="4" opacity="0.82"/>')
    if sub not in ("camp_bonfire", "shrine_torii", "alley_shops") and light != "night" and style != "scifi":
        doc.add('<g opacity="0.45" filter="url(#b_xs)">')
        for cx0, cy0, cw in ((320 + v * 60, 210, 240), (1320 - v * 55, 170, 280)):
            doc.add(f'<ellipse cx="{cx0}" cy="{cy0}" rx="{cw * 0.5:.1f}" ry="28" fill="{S.hx(S.mix(glow, (255, 255, 255), 0.7))}"/>')
        doc.add('</g>')
    _ = far, acc
    return orb_xy, orb_r


def draw_world_svg(doc: S.SVGDoc, style: str, sub: str, light: str, frame: str,
                   pal: Dict[str, Any], r: random.Random, v: int = 0) -> Tuple[float, Optional[Tuple[float, float]], float]:
    """Render one of the 16 brand-new full-screen architectural worlds adapted to `style`."""
    ground = 795.0
    hy = 590.0
    far, mid, near, acc, glow, water = pal["far"], pal["mid"], pal["near"], pal["acc"], pal["glow"], pal["water"]
    ivory = pal.get("ivory", pal.get("rim", (255, 248, 240)))
    jade = pal.get("jade", acc)
    orb_xy, orb_r = _draw_world_sky_orb(doc, style, sub, light, frame, pal, r, v)
    flip = (v == 1)
    sky_g = doc.lin_grad([(o, c, 1.0) for o, c in pal["sky"]])

    if sub == "amusement":
        # 1. Giant glowing Ferris wheel + distant coaster arc + carnival tent + ticket booth + bunting lights
        wx = 590.0 if flip else 1310.0
        tx = 1380.0 if flip else 470.0
        wy, rad = 430.0, 255.0
        doc.add(f'<path d="M-20,660 Q480,580 960,645 T1940,625 L1940,{ground + 20} L-20,{ground + 20} Z" fill="{S.hx(far)}" opacity="0.72"/>')
        # Distant roller-coaster curve & supports
        cx_c = 1480.0 if flip else 420.0
        doc.add(f'<path d="M{cx_c - 420:.1f},{ground} Q{cx_c - 220:.1f},445 {cx_c:.1f},535 Q{cx_c + 210:.1f},615 {cx_c + 410:.1f},465" fill="none" stroke="{S.hx(mid)}" stroke-width="6" opacity="0.68"/>')
        for sx_c in range(-320, 360, 110):
            doc.add(f'<line x1="{cx_c + sx_c:.1f}" y1="535" x2="{cx_c + sx_c:.1f}" y2="{ground}" stroke="{S.hx(mid)}" stroke-width="3.2" opacity="0.52"/>')
        doc.add(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{wx - 125:.1f}" y2="{ground}" stroke="{S.hx(near)}" stroke-width="11"/>')
        doc.add(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{wx + 125:.1f}" y2="{ground}" stroke="{S.hx(near)}" stroke-width="11"/>')
        doc.add(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="{rad:.1f}" fill="none" stroke="{S.hx(mid if style != "scifi" else glow)}" stroke-width="12"/>')
        doc.add(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="{rad * 0.78:.1f}" fill="none" stroke="{S.hx(acc)}" stroke-width="4" opacity="0.8"/>')
        for i in range(12):
            ang = math.radians(i * 30 + v * 10)
            gx, gy = wx + rad * math.cos(ang), wy + rad * math.sin(ang)
            doc.add(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{gx:.1f}" y2="{gy:.1f}" stroke="{S.hx(mid)}" stroke-width="3.5" opacity="0.72"/>')
            doc.glow(gx, gy, 32, glow if i % 2 == 0 else acc, 0.55)
            doc.add(f'<rect x="{gx - 15:.1f}" y="{gy + 2:.1f}" width="30" height="26" rx="8" fill="{S.hx(acc if i % 2 == 0 else glow)}" stroke="{S.hx(near)}" stroke-width="2.5"/>')
        # Carnival striped circus tent + glowing ticket booth
        doc.add(f'<polygon points="{tx - 170:.1f},{ground} {tx - 150:.1f},640 {tx + 150:.1f},640 {tx + 170:.1f},{ground}" fill="{S.hx(mid)}"/>')
        doc.add(f'<path d="M{tx - 190:.1f},648 Q{tx - 80:.1f},580 {tx:.1f},505 Q{tx + 80:.1f},580 {tx + 190:.1f},648 Z" fill="{S.hx(acc)}" stroke="{S.hx(near)}" stroke-width="4"/>')
        doc.add(f'<path d="M{tx - 110:.1f},648 Q{tx - 45:.1f},580 {tx:.1f},505 Q{tx + 45:.1f},580 {tx + 110:.1f},648 Z" fill="{S.hx(ivory)}" opacity="0.75"/>')
        doc.add(f'<line x1="{tx:.1f}" y1="505" x2="{tx:.1f}" y2="472" stroke="{S.hx(near)}" stroke-width="4"/>')
        doc.add(f'<polygon points="{tx:.1f},472 {tx + 34:.1f},482 {tx:.1f},492" fill="{S.hx(glow)}"/>')
        bx_k = tx + (215.0 if tx < 960 else -215.0)
        doc.add(f'<rect x="{bx_k - 36:.1f}" y="695" width="72" height="100" rx="6" fill="{S.hx(mid)}" stroke="{S.hx(near)}" stroke-width="3"/>')
        doc.glow(bx_k, 735, 42, glow, 0.58)
        doc.add(f'<rect x="{bx_k - 22:.1f}" y="715" width="44" height="36" rx="4" fill="{S.hx(glow)}" opacity="0.88"/>')
        # Festive bunting pennant + string lights
        doc.add(f'<path d="M0,190 Q960,295 1920,190" fill="none" stroke="{S.hx(mid)}" stroke-width="3"/>')
        for idx_b, bx in enumerate(range(140, 1820, 165)):
            by = 190 + 105 * math.sin(math.pi * bx / 1920.0)
            doc.add(f'<polygon points="{bx - 16},{by:.1f} {bx + 16},{by:.1f} {bx},{by + 28:.1f}" fill="{S.hx(acc if idx_b % 2 == 0 else glow)}" opacity="0.82"/>')
            doc.glow(bx, by, 28, glow, 0.70)
            doc.add(f'<circle cx="{bx}" cy="{by:.1f}" r="8" fill="{S.hx(glow)}"/>')

    elif sub == "observatory":
        # 2. Hilltop astronomical observatory dome + Milky Way + constellation lines + cypresses + brass tripod telescope
        ox = 540.0 if flip else 1380.0
        doc.add(f'<path d="M-40,480 C380,330 820,250 1240,145 C1540,70 1760,40 1960,25 L1960,210 C1660,255 1340,320 960,420 C580,520 220,585 -40,620 Z" fill="{S.hx(acc if style == "scifi" else glow)}" opacity="0.22" filter="url(#b_lg)"/>')
        # Delicate constellation star map in upper sky
        pts_c = ((260, 185), (340, 140), (430, 175), (495, 120), (575, 165)) if not flip else ((1340, 165), (1420, 120), (1485, 175), (1575, 140), (1655, 185))
        c_d = "M" + " L".join(f"{px},{py}" for px, py in pts_c)
        doc.add(f'<path d="{c_d}" fill="none" stroke="{S.hx(glow)}" stroke-width="1.6" stroke-dasharray="5 6" opacity="0.52"/>')
        for px, py in pts_c:
            doc.glow(px, py, 16, glow, 0.65)
            doc.add(f'<circle cx="{px}" cy="{py}" r="3.5" fill="#fffef2"/>')
        doc.add(f'<path d="M-20,695 Q440,565 960,640 Q1480,555 1940,675 L1940,{ground + 20} L-20,{ground + 20} Z" fill="{S.hx(far)}"/>')
        for px_t in (140, 210, 280, 1640, 1720, 1800):
            doc.add(f'<polygon points="{px_t},685 {px_t - 22},775 {px_t + 22},775" fill="{S.hx(mid)}" opacity="0.88"/>')
        doc.add(f'<path d="M-20,{ground + 20} Q960,615 1940,{ground + 20} Z" fill="{S.hx(mid)}"/>')
        # Observatory building & open slit telescope
        doc.add(f'<rect x="{ox - 165:.1f}" y="535" width="330" height="225" rx="12" fill="{S.hx(near)}" stroke="{S.hx(mid if style != "scifi" else glow)}" stroke-width="4"/>')
        doc.add(f'<path d="M{ox - 180:.1f},545 A180,175 0 0,1 {ox + 180:.1f},545 Z" fill="{S.hx(mid if style != "scifi" else far)}" stroke="{S.hx(glow)}" stroke-width="4"/>')
        t_dir = 1 if flip else -1
        doc.add(f'<line x1="{ox:.1f}" y1="445" x2="{ox + t_dir * 165:.1f}" y2="310" stroke="{S.hx(ivory)}" stroke-width="26" stroke-linecap="round"/>')
        doc.add(f'<line x1="{ox + t_dir * 165:.1f}" y1="310" x2="{ox + t_dir * 420:.1f}" y2="115" stroke="{S.hx(glow)}" stroke-width="64" opacity="0.14" filter="url(#b_sm)"/>')
        doc.glow(ox, 610, 95, glow, 0.65)
        doc.add(f'<circle cx="{ox:.1f}" cy="610" r="28" fill="{S.hx(glow)}" opacity="0.88"/>')
        # Foreground deck railing & tripod telescope on opposite side
        doc.add(f'<line x1="0" y1="740" x2="{W}" y2="740" stroke="{S.hx(near)}" stroke-width="5" opacity="0.72"/>')
        tx_t = 1540.0 if flip else 380.0
        doc.add(f'<line x1="{tx_t:.1f}" y1="695" x2="{tx_t - 28:.1f}" y2="{ground}" stroke="{S.hx(near)}" stroke-width="5"/>')
        doc.add(f'<line x1="{tx_t:.1f}" y1="695" x2="{tx_t + 28:.1f}" y2="{ground}" stroke="{S.hx(near)}" stroke-width="5"/>')
        doc.add(f'<line x1="{tx_t - 34:.1f}" y1="710" x2="{tx_t + 46:.1f}" y2="665" stroke="{S.hx(ivory)}" stroke-width="11" stroke-linecap="round"/>')

    elif sub == "lighthouse_cliff":
        # 3. Dramatic cliff promontory, tall striped lighthouse, sweeping searchlight, distant sailboats, gulls & wave foam
        lx = 360.0 if flip else 1540.0
        sea_g = doc.lin_grad([(0.0, S.mix(water, glow, 0.35), 1.0), (1.0, near, 1.0)])
        doc.add(f'<rect x="0" y="{hy:.1f}" width="{W}" height="{ground - hy + 20:.1f}" fill="{sea_g}"/>')
        # Distant sailboats on horizon
        for sx_b, sc_b in ((1320 if flip else 520, 0.9), (1560 if flip else 340, 0.65)):
            doc.add(f'<polygon points="{sx_b - 28*sc_b:.1f},{hy:.1f} {sx_b + 28*sc_b:.1f},{hy:.1f} {sx_b + 18*sc_b:.1f},{hy + 10*sc_b:.1f} {sx_b - 18*sc_b:.1f},{hy + 10*sc_b:.1f}" fill="{S.hx(near)}"/>')
            doc.add(f'<polygon points="{sx_b:.1f},{hy - 2:.1f} {sx_b:.1f},{hy - 58*sc_b:.1f} {sx_b + 26*sc_b:.1f},{hy - 8*sc_b:.1f}" fill="{S.hx(ivory)}" opacity="0.88"/>')
        # Gliding coastal gulls
        for gx_g, gy_g, gs_g in ((840, 260, 0.9), (910, 235, 0.72), (1040, 278, 0.65)):
            doc.add(f'<path d="M{gx_g - 18*gs_g:.1f},{gy_g + 4*gs_g:.1f} Q{gx_g - 8*gs_g:.1f},{gy_g - 8*gs_g:.1f} {gx_g:.1f},{gy_g:.1f} Q{gx_g + 8*gs_g:.1f},{gy_g - 8*gs_g:.1f} {gx_g + 18*gs_g:.1f},{gy_g + 4*gs_g:.1f}" fill="none" stroke="{S.hx(near)}" stroke-width="2.4" opacity="0.78"/>')
        if flip:
            doc.add(f'<polygon points="-20,795 -20,445 480,475 740,690 660,810 -20,810" fill="{S.hx(near)}"/>')
            beam = f'<polygon points="{lx + 18:.1f},240 1940,120 1940,420 {lx + 18:.1f},268" fill="{S.hx(glow)}" opacity="0.24" filter="url(#b_sm)"/>'
        else:
            doc.add(f'<polygon points="1940,795 1940,445 1420,475 1160,690 1240,810 1940,810" fill="{S.hx(near)}"/>')
            beam = f'<polygon points="{lx - 18:.1f},240 -20,120 -20,420 {lx - 18:.1f},268" fill="{S.hx(glow)}" opacity="0.24" filter="url(#b_sm)"/>'
        doc.add(beam)
        doc.add(f'<polygon points="{lx - 42:.1f},480 {lx - 24:.1f},245 {lx + 24:.1f},245 {lx + 42:.1f},480" fill="{S.hx(ivory)}" stroke="{S.hx(near)}" stroke-width="4"/>')
        doc.add(f'<rect x="{lx - 34:.1f}" y="340" width="68" height="42" fill="{S.hx(acc)}"/>')
        doc.add(f'<rect x="{lx - 28:.1f}" y="220" width="56" height="32" rx="4" fill="{S.hx(glow)}"/>')
        doc.add(f'<path d="M{lx - 34:.1f},222 L{lx:.1f},188 L{lx + 34:.1f},222 Z" fill="{S.hx(acc)}"/>')
        doc.glow(lx, 236, 90, glow, 0.90)
        for i in range(10):
            wy = hy + 20 + i * 18
            doc.add(f'<line x1="680" y1="{wy}" x2="1240" y2="{wy}" stroke="{S.hx(glow)}" stroke-width="3" opacity="{0.55 - i * 0.04:.2f}"/>')
        # White surf foam & cliff-edge bollards
        doc.add(f'<path d="M630,785 Q730,765 820,785 M1100,785 Q1190,765 1290,785" fill="none" stroke="#ffffff" stroke-width="4" opacity="0.48" stroke-linecap="round"/>')
        for bx_p in ((520, 620) if flip else (1300, 1400)):
            doc.add(f'<rect x="{bx_p}" y="735" width="14" height="58" rx="3" fill="{S.hx(mid)}"/>')

    elif sub == "shrine_torii":
        # 4. Perspective tunnel of ascending torii gates, stone steps, shimenawa rope + shide, ema rack & lanterns
        doc.add(f'<polygon points="0,{ground + 20} 480,540 1440,540 1920,{ground + 20}" fill="{S.hx(mid)}"/>')
        for sy_s in (580, 620, 665, 715, 765):
            t_s = (sy_s - 540) / 260.0
            dx_s = 480 * (1 - t_s)
            doc.add(f'<line x1="{dx_s:.1f}" y1="{sy_s}" x2="{W - dx_s:.1f}" y2="{sy_s}" stroke="{S.hx(near)}" stroke-width="2.5" opacity="0.48"/>')
        doc.add(f'<path d="M-20,680 Q320,430 620,560 L620,820 L-20,820 Z" fill="{S.hx(far)}" opacity="0.88"/>')
        doc.add(f'<path d="M1940,680 Q1600,430 1300,560 L1300,820 L1940,820 Z" fill="{S.hx(far)}" opacity="0.88"/>')
        vx = 960.0 + (90.0 if v == 1 else (-90.0 if v == 2 else 0.0))
        vy = 520.0
        gate_col = jade if style == "scifi" else acc
        for idx, scale in enumerate((0.18, 0.28, 0.42, 0.62, 0.92, 1.32)):
            gw = 460 * scale
            gh = 410 * scale
            gy = vy + 185 * scale
            gx = vx + (960.0 - vx) * (scale * 0.6)
            pw = max(6.0, 26 * scale)
            doc.add(f'<rect x="{gx - gw * 0.5:.1f}" y="{gy - gh:.1f}" width="{pw:.1f}" height="{gh:.1f}" fill="{S.hx(gate_col)}" opacity="{0.55 + idx * 0.07:.2f}"/>')
            doc.add(f'<rect x="{gx + gw * 0.5 - pw:.1f}" y="{gy - gh:.1f}" width="{pw:.1f}" height="{gh:.1f}" fill="{S.hx(gate_col)}" opacity="{0.55 + idx * 0.07:.2f}"/>')
            doc.add(f'<path d="M{gx - gw * 0.62:.1f},{gy - gh:.1f} Q{gx:.1f},{gy - gh + 22 * scale:.1f} {gx + gw * 0.62:.1f},{gy - gh:.1f} L{gx + gw * 0.58:.1f},{gy - gh + pw:.1f} Q{gx:.1f},{gy - gh + pw + 18 * scale:.1f} {gx - gw * 0.58:.1f},{gy - gh + pw:.1f} Z" fill="{S.hx(near if style == "scifi" else gate_col)}"/>')
            doc.add(f'<rect x="{gx - gw * 0.52:.1f}" y="{gy - gh * 0.78:.1f}" width="{gw * 1.04:.1f}" height="{pw * 0.7:.1f}" fill="{S.hx(gate_col)}"/>')
            if idx == 5:
                # Shimenawa rope & paper shide zigzags on nearest torii
                ry_r = gy - gh * 0.72
                doc.add(f'<path d="M{gx - gw*0.44:.1f},{ry_r:.1f} Q{gx:.1f},{ry_r + 28:.1f} {gx + gw*0.44:.1f},{ry_r:.1f}" fill="none" stroke="#e4cfa0" stroke-width="10" stroke-linecap="round"/>')
                for sx_sh in (gx - 120, gx, gx + 120):
                    doc.add(f'<polygon points="{sx_sh - 7:.1f},{ry_r + 18:.1f} {sx_sh + 7:.1f},{ry_r + 18:.1f} {sx_sh + 11:.1f},{ry_r + 48:.1f} {sx_sh - 5:.1f},{ry_r + 48:.1f}" fill="#fffdf6"/>')
        # Wooden Ema wish plaque rack on left + stone lanterns
        doc.add(f'<rect x="135" y="655" width="110" height="125" fill="none" stroke="{S.hx(near)}" stroke-width="6"/>')
        for ex_m in (152, 180, 208):
            doc.add(f'<polygon points="{ex_m},690 {ex_m + 18},690 {ex_m + 18},722 {ex_m + 9},730 {ex_m},722" fill="#f2dcb8"/>')
        for lx in (290, 1630):
            doc.glow(lx, 620, 68, glow, 0.78)
            doc.add(f'<rect x="{lx - 18}" y="605" width="36" height="44" rx="4" fill="{S.hx(glow)}"/>')
            doc.add(f'<rect x="{lx - 12}" y="649" width="24" height="145" fill="{S.hx(near)}"/>')
        for _ in range(18):
            px_l, py_l = r.uniform(120, W - 120), r.uniform(180, ground - 20)
            doc.add(f'<ellipse cx="{px_l:.1f}" cy="{py_l:.1f}" rx="8" ry="4" transform="rotate({r.randint(0, 180)} {px_l:.1f} {py_l:.1f})" fill="{S.hx(acc)}" opacity="0.72"/>')

    elif sub == "conservatory":
        # 5. Vaulted glass botanical conservatory dome, hanging fern baskets, terracotta pots, butterflies & bench
        doc.add(f'<rect width="{W}" height="{H}" fill="{sky_g}"/>')
        doc.add(f'<path d="M120,{ground} L120,380 A840,340 0 0,1 1800,380 L1800,{ground} Z" fill="{S.hx(S.mix(glow, far, 0.65))}" opacity="0.28"/>')
        rib_c = glow if style == "scifi" else near
        for rx in (320, 640, 960, 1280, 1600):
            doc.add(f'<path d="M{rx},{ground} Q{960 + (rx - 960) * 0.35:.1f},90 960,40" fill="none" stroke="{S.hx(rib_c)}" stroke-width="6" opacity="0.65"/>')
        for ay in (260, 440, 610):
            doc.add(f'<path d="M120,{ay} Q960,{ay - 95} 1800,{ay}" fill="none" stroke="{S.hx(rib_c)}" stroke-width="5" opacity="0.55"/>')
        # Sunbeams & botanical canopies + terracotta pots
        doc.add(f'<polygon points="480,140 820,140 1240,{ground} 740,{ground}" fill="{S.hx(glow)}" opacity="0.16"/>')
        for px, py, rad in ((220, 650, 130), (390, 710, 105), (1530, 695, 118), (1710, 640, 135)):
            doc.add(f'<circle cx="{px}" cy="{py}" r="{rad}" fill="{S.hx(mid)}" opacity="0.90"/>')
            doc.add(f'<circle cx="{px - 22}" cy="{py - 28}" r="{rad * 0.55:.1f}" fill="{S.hx(jade if style != "scifi" else acc)}" opacity="0.65"/>')
        for px_pot in (290, 1620):
            doc.add(f'<polygon points="{px_pot - 26},{ground} {px_pot + 26},{ground} {px_pot + 34},{ground - 52} {px_pot - 34},{ground - 52}" fill="#c87856"/>')
            doc.add(f'<circle cx="{px_pot}" cy="{ground - 66}" r="22" fill="{S.hx(acc)}" opacity="0.88"/>')
        # Hanging fern baskets & butterflies
        for vx0 in (280, 560, 840, 1120, 1420, 1660):
            vh = 140 + (vx0 * 7) % 130
            doc.add(f'<path d="M{vx0},90 Q{vx0 + (18 if vx0 % 2 == 0 else -18)},{90 + vh * 0.5} {vx0},{90 + vh}" fill="none" stroke="{S.hx(acc)}" stroke-width="4" opacity="0.72"/>')
            doc.add(f'<ellipse cx="{vx0}" cy="{90 + vh}" rx="22" ry="14" fill="{S.hx(jade)}" opacity="0.85"/>')
        for bx_f, by_f in ((620, 420), (1290, 390)):
            doc.add(f'<ellipse cx="{bx_f - 8}" cy="{by_f}" rx="9" ry="6" fill="{S.hx(glow)}" opacity="0.82"/>')
            doc.add(f'<ellipse cx="{bx_f + 8}" cy="{by_f}" rx="9" ry="6" fill="{S.hx(acc)}" opacity="0.82"/>')

    elif sub == "sakura_crossing":
        # 6. Railway level crossing with ocean horizon, passing commuter train, X crossbuck sign, wires & sakura
        doc.add(f'<rect x="0" y="610" width="{W}" height="185" fill="{S.hx(water)}" opacity="0.82"/>')
        doc.add(f'<rect x="0" y="750" width="{W}" height="65" fill="{S.hx(mid)}"/>')
        # Distant passing commuter train along ocean track
        tx_tr = 280 if flip else 1240
        doc.add(f'<rect x="{tx_tr}" y="694" width="440" height="54" rx="10" fill="{S.hx(ivory)}" stroke="{S.hx(near)}" stroke-width="3" opacity="0.92"/>')
        doc.add(f'<rect x="{tx_tr}" y="724" width="440" height="10" fill="{S.hx(acc)}"/>')
        for wx_tr in range(tx_tr + 26, tx_tr + 410, 62):
            doc.add(f'<rect x="{wx_tr}" y="704" width="38" height="18" rx="3" fill="{S.hx(glow)}" opacity="0.85"/>')
        for ry in (742, 766):
            doc.add(f'<line x1="0" y1="{ry}" x2="{W}" y2="{ry}" stroke="{S.hx(near)}" stroke-width="7"/>')
        for py in (185, 225):
            doc.add(f'<line x1="0" y1="{py}" x2="{W}" y2="{py + 24}" stroke="{S.hx(near)}" stroke-width="3" opacity="0.7"/>')
        px = 1490.0 if flip else 430.0
        b_dir = -1 if flip else 1
        doc.add(f'<rect x="{px - 14:.1f}" y="275" width="28" height="520" fill="{S.hx(near)}"/>')
        # Railway crossbuck X sign
        doc.add(f'<line x1="{px - 42:.1f}" y1="305" x2="{px + 42:.1f}" y2="365" stroke="#fff6d4" stroke-width="14" stroke-linecap="round"/>')
        doc.add(f'<line x1="{px + 42:.1f}" y1="305" x2="{px - 42:.1f}" y2="365" stroke="#fff6d4" stroke-width="14" stroke-linecap="round"/>')
        bx1, by1 = px + b_dir * 420.0, 595.0
        doc.add(f'<line x1="{px:.1f}" y1="620" x2="{bx1:.1f}" y2="{by1:.1f}" stroke="#ffd447" stroke-width="18" stroke-linecap="round"/>')
        doc.add(f'<line x1="{px:.1f}" y1="620" x2="{bx1:.1f}" y2="{by1:.1f}" stroke="{S.hx(near)}" stroke-width="18" stroke-dasharray="26 26"/>')
        doc.glow(px - 18, 415, 42, (255, 76, 86), 0.90)
        doc.glow(px + 18, 415, 42, (255, 76, 86), 0.90)
        doc.add(f'<circle cx="{px - 18:.1f}" cy="415" r="13" fill="#ff4d58"/><circle cx="{px + 18:.1f}" cy="415" r="13" fill="#ff4d58"/>')
        blossom_c = (255, 194, 214) if style != "scifi" else acc
        doc.add(f'<circle cx="{190 if not flip else 1730}" cy="240" r="175" fill="{S.hx(blossom_c)}" opacity="0.88"/>')
        doc.add(f'<circle cx="{350 if not flip else 1560}" cy="195" r="145" fill="{S.hx(S.mix(blossom_c, ivory, 0.35))}" opacity="0.84"/>')
        for _ in range(34):
            px_p, py_p = r.uniform(80, W - 80), r.uniform(140, 790)
            doc.add(f'<ellipse cx="{px_p:.1f}" cy="{py_p:.1f}" rx="8.5" ry="4.5" transform="rotate({r.randint(0, 180)} {px_p:.1f} {py_p:.1f})" fill="{S.hx(blossom_c)}" opacity="0.74"/>')

    elif sub == "concert_stage":
        # 7. Concert stage with truss, 5 volumetric spotlights, equalizer backdrop, mic stand, amp & confetti
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(near)}"/>')
        # Subtle glowing rear equalizer bars
        for eq_i, ex in enumerate(range(420, 1520, 68)):
            eh = 80 + ((eq_i * 53 + v * 37) % 180)
            doc.add(f'<rect x="{ex}" y="{ground - 35 - eh:.1f}" width="34" height="{eh:.1f}" rx="5" fill="{S.hx(acc if eq_i % 2 else glow)}" opacity="0.18"/>')
        doc.add(f'<rect x="140" y="95" width="1640" height="36" rx="6" fill="{S.hx(mid)}" stroke="{S.hx(glow)}" stroke-width="3"/>')
        spot_cols = [glow, acc, ivory, acc, glow]
        for idx, lx in enumerate((260, 610, 960, 1310, 1660)):
            tx = 960 + (idx - 2) * 260 + (-90 if flip else 90)
            col = spot_cols[idx]
            doc.add(f'<polygon points="{lx - 22},130 {lx + 22},130 {tx + 220},{ground} {tx - 220},{ground}" fill="{S.hx(col)}" opacity="0.18"/>')
            doc.glow(lx, 132, 65, col, 0.88)
            doc.add(f'<circle cx="{lx}" cy="132" r="16" fill="{S.hx(col)}"/>')
        # Side guitar amp stack & stage monitor wedges
        doc.add(f'<rect x="210" y="610" width="115" height="160" rx="8" fill="{S.hx(mid)}" stroke="{S.hx(glow)}" stroke-width="2.5"/>')
        doc.add(f'<circle cx="268" cy="658" r="28" fill="{S.hx(near)}" stroke="{S.hx(acc)}" stroke-width="2"/>')
        doc.add(f'<circle cx="268" cy="726" r="28" fill="{S.hx(near)}" stroke="{S.hx(acc)}" stroke-width="2"/>')
        # Vintage mic stand on stage side
        mx_st = 1610.0 if not flip else 390.0
        doc.add(f'<line x1="{mx_st:.1f}" y1="560" x2="{mx_st:.1f}" y2="{ground - 25:.1f}" stroke="{S.hx(ivory)}" stroke-width="4.5"/>')
        doc.add(f'<ellipse cx="{mx_st:.1f}" cy="552" rx="11" ry="15" fill="{S.hx(glow)}"/>')
        doc.add(f'<rect x="0" y="{ground - 25:.1f}" width="{W}" height="{H - ground + 25:.1f}" fill="{S.hx(mid)}"/>')
        doc.add(f'<line x1="0" y1="{ground - 25:.1f}" x2="{W}" y2="{ground - 25:.1f}" stroke="{S.hx(glow)}" stroke-width="5" opacity="0.85"/>')
        for _ in range(24):
            cx_c, cy_c = r.uniform(220, W - 220), r.uniform(190, ground - 45)
            doc.add(f'<rect x="{cx_c:.1f}" y="{cy_c:.1f}" width="9" height="5" transform="rotate({r.randint(0,180)} {cx_c:.1f} {cy_c:.1f})" fill="{S.hx(glow if r.random() < 0.5 else acc)}" opacity="0.72"/>')
        for bx, by, br in ((240, 895, 22), (420, 930, 18), (740, 960, 26), (1180, 945, 24), (1540, 910, 20), (1740, 955, 26)):
            doc.glow(bx, by, br * 2.2, acc if bx % 3 == 0 else glow, 0.55)

    elif sub == "aquarium":
        # 8. Deep-blue underwater glass tunnel aquarium with caustic shafts, jellyfish, fish school, kelp & bubbles
        aq_g = doc.lin_grad([(0.0, S.mix(water, glow, 0.42), 1.0), (0.55, water, 1.0), (1.0, near, 1.0)])
        doc.add(f'<rect width="{W}" height="{H}" fill="{aq_g}"/>')
        for sx in (360, 780, 1180, 1520):
            doc.add(f'<polygon points="{sx},0 {sx + 160},0 {sx + 340},860 {sx + 60},860" fill="{S.hx(glow)}" opacity="0.14"/>')
        doc.add(f'<path d="M140,{ground} A820,620 0 0,1 1780,{ground}" fill="none" stroke="{S.hx(glow)}" stroke-width="10" opacity="0.58"/>')
        doc.add(f'<path d="M360,{ground} A600,450 0 0,1 1560,{ground}" fill="none" stroke="{S.hx(glow)}" stroke-width="5" opacity="0.38"/>')
        # School of swimming fish silhouettes
        for fx_s, fy_s, fs_s in ((510, 260, 1.0), (575, 290, 0.8), (640, 248, 0.9), (710, 282, 0.72), (1320, 320, 0.85), (1395, 345, 0.7)):
            doc.add(f'<ellipse cx="{fx_s:.1f}" cy="{fy_s:.1f}" rx="{16*fs_s:.1f}" ry="{7*fs_s:.1f}" fill="{S.hx(ivory)}" opacity="0.62"/>')
            doc.add(f'<polygon points="{fx_s - 14*fs_s:.1f},{fy_s:.1f} {fx_s - 25*fs_s:.1f},{fy_s - 7*fs_s:.1f} {fx_s - 25*fs_s:.1f},{fy_s + 7*fs_s:.1f}" fill="{S.hx(ivory)}" opacity="0.62"/>')
        # Swaying foreground kelp & coral + rising bubble streams
        for kx_k, kh_k in ((150, 270), (210, 220), (1710, 255), (1775, 290)):
            doc.add(f'<path d="M{kx_k},{ground} Q{kx_k + 22},{ground - kh_k*0.5:.1f} {kx_k - 10},{ground - kh_k:.1f}" fill="none" stroke="{S.hx(jade)}" stroke-width="12" stroke-linecap="round" opacity="0.72"/>')
        for bx_u in (240, 265, 1640, 1668):
            for step_b in range(5):
                doc.add(f'<circle cx="{bx_u + (step_b % 2)*10}" cy="{ground - 90 - step_b*85}" r="{4 + step_b%3*2}" fill="#ffffff" opacity="0.48"/>')
        for jx, jy, jr in ((390, 290, 46), (1490, 260, 56), (1230, 410, 34), (620, 430, 38)):
            doc.glow(jx, jy, jr * 2.1, acc if jx > 1000 else glow, 0.52)
            doc.add(f'<path d="M{jx - jr},{jy} A{jr},{jr * 0.8:.1f} 0 0,1 {jx + jr},{jy} Z" fill="{S.hx(ivory)}" opacity="0.72"/>')
            for tx in (-jr * 0.5, 0, jr * 0.5):
                doc.add(f'<path d="M{jx + tx:.1f},{jy} Q{jx + tx + 10:.1f},{jy + 45} {jx + tx - 8:.1f},{jy + 95}" fill="none" stroke="{S.hx(glow)}" stroke-width="2.5" opacity="0.65"/>')

    elif sub == "hotair_sky":
        # 9. Sea of fluffy golden clouds with multi-depth colorful hot-air balloons & distant birds
        for cx0, cy0, rx, ry in ((260, 740, 340, 130), (740, 770, 420, 145), (1260, 745, 380, 135), (1710, 765, 340, 130)):
            doc.add(f'<ellipse cx="{cx0}" cy="{cy0}" rx="{rx}" ry="{ry}" fill="{S.hx(S.mix(glow, ivory, 0.65))}" opacity="0.88"/>')
            doc.add(f'<path d="M{cx0 - rx*0.75:.1f},{cy0 - ry*0.55:.1f} Q{cx0:.1f},{cy0 - ry*1.02:.1f} {cx0 + rx*0.75:.1f},{cy0 - ry*0.55:.1f}" fill="none" stroke="#ffffff" stroke-width="4" opacity="0.52"/>')
        balloons = ((310, 280, 62, acc), (640, 415, 42, jade), (1240, 220, 74, acc), (1540, 360, 52, mid), (1730, 240, 38, glow), (880, 310, 26, acc), (1050, 465, 22, jade))
        if flip:
            balloons = tuple((W - bx, by, br, col) for bx, by, br, col in balloons)
        for bx, by, br, col in balloons:
            doc.glow(bx, by, br * 1.4, glow, 0.32)
            doc.add(f'<ellipse cx="{bx}" cy="{by}" rx="{br:.1f}" ry="{br * 1.18:.1f}" fill="{S.hx(col)}" stroke="{S.hx(near)}" stroke-width="2.2"/>')
            doc.add(f'<path d="M{bx - br * 0.4:.1f},{by - br * 1.1:.1f} Q{bx},{by} {bx - br * 0.25:.1f},{by + br * 1.15:.1f} M{bx + br * 0.4:.1f},{by - br * 1.1:.1f} Q{bx},{by} {bx + br * 0.25:.1f},{by + br * 1.15:.1f}" fill="none" stroke="{S.hx(ivory)}" stroke-width="2.2" opacity="0.72"/>')
            doc.add(f'<rect x="{bx - br * 0.22:.1f}" y="{by + br * 1.32:.1f}" width="{br * 0.44:.1f}" height="{br * 0.28:.1f}" rx="3" fill="{S.hx(near)}"/>')
        for gx_b, gy_b in ((490, 210), (540, 192), (1390, 290)):
            doc.add(f'<path d="M{gx_b - 14},{gy_b + 3} Q{gx_b - 6},{gy_b - 7} {gx_b},{gy_b} Q{gx_b + 6},{gy_b - 7} {gx_b + 14},{gy_b + 3}" fill="none" stroke="{S.hx(near)}" stroke-width="2.2" opacity="0.62"/>')

    elif sub == "alley_shops":
        # 10. One-point perspective narrow atmospheric shopping/cafe alley with lanterns, signboards, potted plants & reflections
        vx = 960.0 + (-110.0 if flip else 110.0)
        doc.add(f'<polygon points="0,120 {vx:.1f},490 {vx:.1f},640 0,{ground + 40}" fill="{S.hx(mid)}"/>')
        doc.add(f'<polygon points="1920,120 {vx:.1f},490 {vx:.1f},640 1920,{ground + 40}" fill="{S.hx(S.mix(mid, near, 0.35))}"/>')
        doc.add(f'<polygon points="0,{ground + 40} {vx:.1f},640 1920,{ground + 40}" fill="{S.hx(near)}"/>')
        # Warm wet-cobblestone light reflections down the alley floor
        for ry_a in (695, 745, 810, 885):
            doc.add(f'<ellipse cx="{vx:.1f}" cy="{ry_a}" rx="{45 + (ry_a - 680)*0.35:.1f}" ry="6" fill="{S.hx(glow)}" opacity="0.22"/>')
        for side in (-1, 1):
            for step in (0.28, 0.52, 0.78):
                wx = 960 + side * (165 + step * 590)
                wy = 550 - step * 110
                ww, wh = 90 + step * 115, 110 + step * 110
                doc.glow(wx, wy + wh * 0.4, ww * 0.9, glow, 0.55)
                doc.add(f'<rect x="{wx - ww * 0.5:.1f}" y="{wy:.1f}" width="{ww:.1f}" height="{wh:.1f}" rx="8" fill="{S.hx(glow if step < 0.7 else acc)}" opacity="0.82"/>')
                doc.add(f'<polygon points="{wx - ww * 0.56:.1f},{wy:.1f} {wx + ww * 0.56:.1f},{wy:.1f} {wx + ww * 0.65:.1f},{wy + 28:.1f} {wx - ww * 0.65:.1f},{wy + 28:.1f}" fill="{S.hx(acc)}"/>')
                # Vertical hanging neon/wooden shop signboard
                sx_b = wx - side * (ww * 0.48)
                doc.add(f'<rect x="{sx_b - 14:.1f}" y="{wy - 68:.1f}" width="28" height="62" rx="5" fill="{S.hx(ivory if step < 0.6 else acc)}" stroke="{S.hx(near)}" stroke-width="2"/>')
        # Hanging alley lanterns & potted shop plant
        for lx_a, ly_a in ((420, 290), (650, 360), (1270, 360), (1500, 290)):
            doc.glow(lx_a, ly_a, 45, acc, 0.65)
            doc.add(f'<ellipse cx="{lx_a}" cy="{ly_a}" rx="15" ry="20" fill="{S.hx(acc)}" stroke="{S.hx(near)}" stroke-width="1.8"/>')
        doc.add(f'<rect x="245" y="745" width="38" height="44" rx="4" fill="#b46a4a"/><circle cx="264" cy="730" r="24" fill="{S.hx(jade)}"/>')

    elif sub == "windmill_valley":
        # 11. Sweeping green S-curve valley & giant 4-blade windmill + winding footpath + picket fence + cottage
        wx = 510.0 if flip else 1410.0
        cx_cot = 1520.0 if flip else 400.0
        doc.add(f'<path d="M-20,660 Q480,530 960,645 Q1440,545 1940,635 L1940,{ground + 30} L-20,{ground + 30} Z" fill="{S.hx(far)}"/>')
        doc.add(f'<path d="M-20,745 Q540,635 1040,725 Q1500,625 1940,715 L1940,{ground + 40} L-20,{ground + 40} Z" fill="{S.hx(mid)}"/>')
        # Winding dirt footpath & cozy distant cottage
        doc.add(f'<path d="M{wx:.1f},690 Q960,725 890,{ground + 10} L1060,{ground + 10} Q1020,725 {wx + 32:.1f},690 Z" fill="{S.hx(S.mix(ivory, glow, 0.35))}" opacity="0.45"/>')
        doc.add(f'<rect x="{cx_cot - 44:.1f}" y="618" width="88" height="62" rx="4" fill="{S.hx(ivory)}"/>')
        doc.add(f'<polygon points="{cx_cot - 54:.1f},620 {cx_cot:.1f},574 {cx_cot + 54:.1f},620" fill="{S.hx(acc)}"/>')
        doc.glow(cx_cot, 646, 28, glow, 0.65)
        doc.add(f'<rect x="{cx_cot - 12:.1f}" y="636" width="24" height="22" rx="2" fill="{S.hx(glow)}"/>')
        # Wooden picket fence along slope
        doc.add(f'<line x1="80" y1="762" x2="620" y2="762" stroke="{S.hx(ivory)}" stroke-width="4" opacity="0.65"/>')
        for fx_w in range(110, 610, 56):
            doc.add(f'<rect x="{fx_w - 5}" y="746" width="10" height="44" rx="2" fill="{S.hx(ivory)}" opacity="0.72"/>')
        # Windmill tower
        doc.add(f'<polygon points="{wx - 68:.1f},690 {wx - 36:.1f},405 {wx + 36:.1f},405 {wx + 68:.1f},690" fill="{S.hx(ivory)}" stroke="{S.hx(near)}" stroke-width="5"/>')
        doc.add(f'<path d="M{wx - 44:.1f},410 Q{wx:.1f},345 {wx + 44:.1f},410 Z" fill="{S.hx(acc)}" stroke="{S.hx(near)}" stroke-width="4"/>')
        hub_x, hub_y = wx, 428.0
        for a in (28, 118, 208, 298):
            rad = math.radians(a + v * 15)
            bx, by = hub_x + 175 * math.cos(rad), hub_y + 175 * math.sin(rad)
            doc.add(f'<line x1="{hub_x:.1f}" y1="{hub_y:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="{S.hx(near)}" stroke-width="7"/>')
            px_o, py_o = -24 * math.sin(rad), 24 * math.cos(rad)
            doc.add(f'<polygon points="{hub_x + 36 * math.cos(rad):.1f},{hub_y + 36 * math.sin(rad):.1f} {bx:.1f},{by:.1f} {bx + px_o:.1f},{by + py_o:.1f} {hub_x + 36 * math.cos(rad) + px_o:.1f},{hub_y + 36 * math.sin(rad) + py_o:.1f}" fill="{S.hx(glow if style == "scifi" else ivory)}" stroke="{S.hx(near)}" stroke-width="2" opacity="0.88"/>')
        doc.add(f'<circle cx="{hub_x:.1f}" cy="{hub_y:.1f}" r="14" fill="{S.hx(acc)}"/>')

    elif sub == "cathedral_hall":
        # 12. Towering arched stained-glass hall with rose-window tracery, stone columns, golden motes & candelabra
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(S.mix(near, mid, 0.35))}"/>')
        glass_cols = [glow, acc, jade, glow]
        for px_c in (155, 545, 960, 1375, 1765):
            doc.add(f'<rect x="{px_c - 22}" y="70" width="44" height="{ground - 70:.1f}" fill="{S.hx(near)}" opacity="0.72"/>')
        for idx, ax in enumerate((340, 750, 1170, 1580)):
            doc.add(f'<path d="M{ax - 125},695 L{ax - 125},315 Q{ax},145 {ax + 125},315 L{ax + 125},695 Z" fill="{sky_g}" stroke="{S.hx(near)}" stroke-width="10"/>')
            doc.add(f'<circle cx="{ax}" cy="315" r="72" fill="{S.hx(glass_cols[idx])}" opacity="0.58" stroke="{S.hx(near)}" stroke-width="5"/>')
            for sp_i in range(6):
                ra = math.radians(sp_i * 30)
                doc.add(f'<line x1="{ax - 70*math.cos(ra):.1f}" y1="{315 - 70*math.sin(ra):.1f}" x2="{ax + 70*math.cos(ra):.1f}" y2="{315 + 70*math.sin(ra):.1f}" stroke="{S.hx(near)}" stroke-width="2.5" opacity="0.65"/>')
            doc.add(f'<polygon points="{ax - 95},695 {ax + 95},695 {ax + 240},{ground + 160} {ax + 20},{ground + 160}" fill="{S.hx(glass_cols[idx])}" opacity="0.16"/>')
        # Glowing candelabra stands & floating golden dust motes
        for cx_l in (155, 1765):
            doc.glow(cx_l, 595, 58, glow, 0.68)
            doc.add(f'<rect x="{cx_l - 8}" y="610" width="16" height="175" fill="{S.hx(mid)}"/>')
            doc.add(f'<circle cx="{cx_l}" cy="596" r="9" fill="#ffe794"/>')
        for _ in range(18):
            doc.add(f'<circle cx="{r.uniform(220, W - 220):.1f}" cy="{r.uniform(220, ground - 40):.1f}" r="{r.uniform(2.0, 4.2):.1f}" fill="{S.hx(glow)}" opacity="0.55"/>')

    elif sub == "camp_bonfire":
        # 13. Woodland night clearing with pines, string lights, tent, crackling campfire, log seats & mug
        doc.add(f'<path d="M-20,665 L120,390 L240,640 L370,350 L520,670 L1380,660 L1520,340 L1680,645 L1810,385 L1940,665 L1940,{ground + 20} L-20,{ground + 20} Z" fill="{S.hx(near)}"/>')
        # Cozy string lights strung between pine silhouettes
        doc.add(f'<path d="M120,410 Q520,475 960,440 Q1400,475 1800,400" fill="none" stroke="{S.hx(mid)}" stroke-width="2.5" opacity="0.68"/>')
        for lx_s in range(240, 1720, 210):
            ly_s = 435 + 30 * math.sin(lx_s / 320.0)
            doc.glow(lx_s, ly_s, 24, glow, 0.72)
            doc.add(f'<circle cx="{lx_s}" cy="{ly_s:.1f}" r="5.5" fill="#fff6cc"/>')
        tx = 460.0 if not flip else 1460.0
        fx = 1360.0 if not flip else 560.0
        doc.add(f'<polygon points="{tx - 150:.1f},{ground} {tx:.1f},540 {tx + 150:.1f},{ground}" fill="{S.hx(acc)}" stroke="{S.hx(near)}" stroke-width="6"/>')
        doc.glow(tx, 705, 110, glow, 0.72)
        doc.add(f'<polygon points="{tx - 62:.1f},{ground} {tx:.1f},620 {tx + 62:.1f},{ground}" fill="{S.hx(glow)}" opacity="0.88"/>')
        # Log seat & steaming camp mug next to fire
        lx_log = fx + (-195.0 if fx > 960 else 195.0)
        doc.add(f'<rect x="{lx_log - 62:.1f}" y="{ground - 28:.1f}" width="124" height="30" rx="12" fill="#5e3e2d" stroke="{S.hx(near)}" stroke-width="3"/>')
        doc.add(f'<rect x="{lx_log - 10:.1f}" y="{ground - 52:.1f}" width="20" height="24" rx="3" fill="#fff4e4"/>')
        doc.glow(fx, 760, 195, (255, 168, 72), 0.82)
        doc.add(f'<path d="M{fx - 46:.1f},{ground} Q{fx - 54:.1f},690 {fx:.1f},645 Q{fx + 54:.1f},690 {fx + 46:.1f},{ground} Z" fill="#ff7d3b"/>')
        doc.add(f'<path d="M{fx - 26:.1f},{ground} Q{fx - 24:.1f},720 {fx:.1f},685 Q{fx + 24:.1f},720 {fx + 26:.1f},{ground} Z" fill="#ffe68a"/>')
        for ex_o, ey_o in ((-30, -170), (22, -210), (-8, -260), (42, -155), (-45, -230), (14, -305)):
            doc.add(f'<circle cx="{fx + ex_o:.1f}" cy="{ground + ey_o:.1f}" r="4.5" fill="#ffd970" opacity="0.86"/>')

    elif sub == "metro_platform":
        # 14. Underground metro platform with vanishing ceiling, station clock, route map, bench & arriving train
        doc.add(f'<rect width="{W}" height="{H}" fill="{S.hx(S.mix(near, mid, 0.40))}"/>')
        doc.add(f'<polygon points="0,105 1920,105 1380,450 540,450" fill="{S.hx(mid)}"/>')
        doc.add(f'<polygon points="540,450 1380,450 1920,{ground + 60} 0,{ground + 60}" fill="{S.hx(near)}"/>')
        for px_m in (490, 1430):
            doc.add(f'<rect x="{px_m - 16}" y="445" width="32" height="310" fill="{S.hx(mid)}" stroke="{S.hx(near)}" stroke-width="3"/>')
        for lx in (420, 960, 1500):
            doc.glow(lx, 210, 95, glow, 0.62)
            doc.add(f'<rect x="{lx - 90}" y="195" width="180" height="22" rx="6" fill="{S.hx(glow)}"/>')
        doc.add(f'<rect x="640" y="295" width="640" height="64" rx="8" fill="{S.hx(near)}" stroke="{S.hx(acc)}" stroke-width="4"/>')
        doc.add(f'<line x1="690" y1="327" x2="1230" y2="327" stroke="{S.hx(glow)}" stroke-width="6"/>')
        # Hanging round station clock & glowing route map
        doc.add(f'<circle cx="960" cy="405" r="28" fill="#fffaf0" stroke="{S.hx(near)}" stroke-width="4"/>')
        doc.add(f'<path d="M960,386 V405 L974,412" fill="none" stroke="{S.hx(near)}" stroke-width="3" stroke-linecap="round"/>')
        mx_r = 1480.0 if not flip else 440.0
        doc.add(f'<rect x="{mx_r - 95:.1f}" y="520" width="190" height="115" rx="6" fill="{S.hx(ivory)}" stroke="{S.hx(near)}" stroke-width="4"/>')
        doc.add(f'<line x1="{mx_r - 75:.1f}" y1="578" x2="{mx_r + 75:.1f}" y2="578" stroke="{S.hx(acc)}" stroke-width="6"/>')
        for dx_st in (-55, 0, 55):
            doc.add(f'<circle cx="{mx_r + dx_st:.1f}" cy="578" r="7" fill="{S.hx(glow)}" stroke="{S.hx(near)}" stroke-width="2"/>')
        tx = 460.0 if not flip else 1460.0
        doc.add(f'<rect x="{tx - 150:.1f}" y="470" width="300" height="245" rx="26" fill="{S.hx(ivory if style != "scifi" else mid)}" stroke="{S.hx(near)}" stroke-width="6"/>')
        doc.glow(tx - 80, 620, 85, glow, 0.88)
        doc.glow(tx + 80, 620, 85, glow, 0.88)
        doc.add(f'<circle cx="{tx - 80:.1f}" cy="620" r="18" fill="#ffffff"/><circle cx="{tx + 80:.1f}" cy="620" r="18" fill="#ffffff"/>')
        doc.add(f'<polygon points="0,785 580,695 1340,695 1920,785 1920,805 0,805" fill="#f8c842" opacity="0.88"/>')

    elif sub == "autumn_gorge":
        # 15. Crimson autumn canyon gorge with turquoise river, vermilion arch bridge, lantern posts & drifting maple leaves
        wg = doc.lin_grad([(0.0, S.mix(water, glow, 0.35), 1.0), (1.0, near, 1.0)])
        doc.add(f'<rect x="0" y="{hy:.1f}" width="{W}" height="{ground - hy + 30:.1f}" fill="{wg}"/>')
        doc.add(f'<ellipse cx="960" cy="655" rx="680" ry="36" fill="#fffaf4" opacity="0.22" filter="url(#b_sm)"/>')
        doc.add(f'<polygon points="-20,795 -20,240 420,410 620,640 -20,795" fill="{S.hx(near)}"/>')
        doc.add(f'<polygon points="1940,795 1940,220 1500,400 1280,640 1940,795" fill="{S.hx(near)}"/>')
        doc.add(f'<path d="M460,655 Q960,515 1460,655 L1460,695 Q960,565 460,695 Z" fill="{S.hx(acc)}" stroke="{S.hx(near)}" stroke-width="4"/>')
        for lx_b, ly_b in ((540, 620), (960, 522), (1380, 620)):
            doc.glow(lx_b, ly_b - 20, 36, glow, 0.72)
            doc.add(f'<circle cx="{lx_b}" cy="{ly_b - 20}" r="7" fill="#fff4c4"/>')
        leaf_c = (232, 96, 68) if style != "scifi" else acc
        for mx, my, mr in ((180, 290, 145), (370, 360, 115), (1560, 345, 125), (1750, 275, 155)):
            doc.add(f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="{S.hx(leaf_c)}" opacity="0.90"/>')
            doc.add(f'<circle cx="{mx + 28}" cy="{my + 18}" r="{mr * 0.65:.1f}" fill="{S.hx(glow)}" opacity="0.55"/>')
        for _ in range(24):
            lx_m, ly_m = r.uniform(160, W - 160), r.uniform(220, ground - 20)
            doc.add(f'<ellipse cx="{lx_m:.1f}" cy="{ly_m:.1f}" rx="8.5" ry="4.5" transform="rotate({r.randint(0,180)} {lx_m:.1f} {ly_m:.1f})" fill="{S.hx(leaf_c)}" opacity="0.82"/>')

    else:  # "rooftop_skyline"
        # 16. Rooftop glass skydeck overlooking illuminated skyline + water tower + radio mast + string lights + pool reflections
        doc.add(f'<rect x="0" y="640" width="{W}" height="155" fill="{S.hx(S.mix(water, near, 0.4))}" opacity="0.88"/>')
        # Distant water tower & glowing radio mast
        doc.add(f'<rect x="145" y="425" width="76" height="62" rx="8" fill="{S.hx(mid)}" stroke="{S.hx(near)}" stroke-width="3"/>')
        doc.add(f'<polygon points="138,425 183,392 228,425" fill="{S.hx(near)}"/>')
        doc.add(f'<line x1="162" y1="487" x2="152" y2="545" stroke="{S.hx(near)}" stroke-width="5"/><line x1="204" y1="487" x2="214" y2="545" stroke="{S.hx(near)}" stroke-width="5"/>')
        x = -10.0
        for idx in range(20):
            bw = r.uniform(65, 125)
            bh = r.uniform(135, 365) if idx % 3 != 0 else r.uniform(260, 415)
            by = 640.0 - bh
            doc.add(f'<rect x="{x:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh + 15:.1f}" fill="{S.hx(mid)}" stroke="{S.hx(glow if style == "scifi" else near)}" stroke-width="1.8"/>')
            if idx % 2 == 0:
                doc.glow(x + bw * 0.5, by, 26, acc, 0.72)
                doc.add(f'<circle cx="{x + bw * 0.5:.1f}" cy="{by:.1f}" r="5" fill="{S.hx(acc)}"/>')
            for wy in range(int(by + 24), 625, 28):
                for wx in range(int(x + 14), int(x + bw - 14), 22):
                    if r.random() < 0.42:
                        doc.add(f'<rect x="{wx}" y="{wy}" width="10" height="14" fill="{S.hx(glow)}" opacity="{r.uniform(0.45, 0.85):.2f}"/>')
            x += bw + r.uniform(4, 18)
        # Rooftop pool reflection bands & parapet warm string lights
        for rx_p in (320, 680, 1140, 1520):
            doc.add(f'<rect x="{rx_p}" y="656" width="52" height="28" fill="{S.hx(glow)}" opacity="0.22"/>')
        doc.add(f'<rect x="0" y="695" width="{W}" height="95" fill="{S.hx(glow)}" opacity="0.14"/>')
        doc.add(f'<line x1="0" y1="695" x2="{W}" y2="695" stroke="{S.hx(ivory if style != "scifi" else glow)}" stroke-width="6" opacity="0.85"/>')
        for lx_r in range(120, W, 220):
            doc.glow(lx_r, 695, 20, glow, 0.60)
            doc.add(f'<circle cx="{lx_r}" cy="695" r="4.5" fill="#fff7d6"/>')

    # Solid foreground ground terrace below horizon where not already painted
    if sub not in ("concert_stage", "camp_bonfire", "alley_shops", "metro_platform"):
        doc.add(f'<rect x="0" y="{ground - 8:.1f}" width="{W}" height="{H - ground + 8:.1f}" fill="{S.hx(near)}"/>')
    return ground, orb_xy, orb_r
