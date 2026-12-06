"""Shared vector SVG engine core for SIGN2MV's four SVG card styles (極簡_SVG).

Provides:
- Fast SVG document assembly + rasterization via `resvg_py` (no external Chromium/GTK deps)
- Expressive 16-emotion anime vector facial features across all 4 styles
- Vector weather, landmarks (13 bespoke hero landmarks + all 105 card_parts), foregrounds,
  high-frequency vector props, hands close-up, and seamless PIL icon/emoji fallback
- Router dispatching `svg_modern`, `svg_ancient`, `svg_cute`, and `svg_scifi`
"""
from __future__ import annotations

import io
import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    import resvg_py
except ImportError:
    resvg_py = None  # type: ignore[assignment]

from PIL import Image

from . import card_gemini as G

W, H = G.W, G.H
SVG_VARIANTS = ("svg_modern", "svg_ancient", "svg_cute", "svg_scifi")
SVG_MISSING_REASON = "缺少 resvg-py 元件，請重新執行一次 install.bat 以啟用極簡_SVG 畫風"


def svg_available() -> bool:
    """Whether resvg_py is installed and importable in this runtime environment."""
    return resvg_py is not None

NATIVE_SVG_PROPS = frozenset({
    "none", "umbrella", "coffee", "tea",
    "birds", "stars", "shooting", "bigmoon", "hearts", "petals", "leaves",
    "fireflies", "lantern", "rainbow", "raincloud", "butterfly", "butterflies",
    "balloons", "letter", "guitar", "ring", "rose", "flower", "crown",
    "camera", "clock", "candle", "wings", "thread", "paperboat", "cranes",
    "fireworks", "bubbles", "bike", "dandelion", "tears", "broken",
})


def hx(col: Sequence[int]) -> str:
    return f"#{int(col[0]) & 255:02x}{int(col[1]) & 255:02x}{int(col[2]) & 255:02x}"


def mix(a: Tuple[int, int, int], b: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    return G.lerp_rgb(a, b, t)


def shift(col: Tuple[int, int, int], hue_deg: float, sat_mul: float = 1.0, lum_add: float = 0.0) -> Tuple[int, int, int]:
    return G.shift_rgb(col, hue_deg, sat_mul, lum_add)


# ---------------------------------------------------------------------------
# SVG Document Builder + resvg_py Rasterizer
# ---------------------------------------------------------------------------
class SVGDoc:
    """Lightweight SVG builder with cached gradients, soft blur filters, and resvg_py export."""

    def __init__(self, seed: int = 0) -> None:
        self.r = random.Random(seed)
        self._uid = 0
        self.defs: List[str] = [
            '<filter id="b_xs" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4"/></filter>',
            '<filter id="b_sm" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="6.5"/></filter>',
            '<filter id="b_md" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="14"/></filter>',
            '<filter id="b_lg" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="28"/></filter>',
        ]
        self.body: List[str] = []

    def uid(self, prefix: str = "id") -> str:
        self._uid += 1
        return f"{prefix}_{self._uid}"

    def add(self, s: str) -> None:
        self.body.append(s)

    def add_def(self, s: str) -> None:
        self.defs.append(s)

    def lin_grad(self, stops: Sequence[Tuple[float, Tuple[int, int, int], float]],
                 x1: float = 0.0, y1: float = 0.0, x2: float = 0.0, y2: float = 1.0) -> str:
        gid = self.uid("lg")
        parts = [f'<linearGradient id="{gid}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}">']
        for off, col, op in stops:
            parts.append(f'<stop offset="{off * 100:.1f}%" stop-color="{hx(col)}" stop-opacity="{op:.3f}"/>')
        parts.append("</linearGradient>")
        self.defs.append("".join(parts))
        return f"url(#{gid})"

    def rad_grad(self, stops: Sequence[Tuple[float, Tuple[int, int, int], float]],
                 cx: float = 0.5, cy: float = 0.5, r: float = 0.5) -> str:
        gid = self.uid("rg")
        parts = [f'<radialGradient id="{gid}" cx="{cx * 100:.1f}%" cy="{cy * 100:.1f}%" r="{r * 100:.1f}%">']
        for off, col, op in stops:
            parts.append(f'<stop offset="{off * 100:.1f}%" stop-color="{hx(col)}" stop-opacity="{op:.3f}"/>')
        parts.append("</radialGradient>")
        self.defs.append("".join(parts))
        return f"url(#{gid})"

    def sky_rect(self, stops: Sequence[Tuple[float, Tuple[int, int, int]]],
                 x1: float = 0.05, y1: float = 0.0, x2: float = 0.35, y2: float = 1.0) -> None:
        fill = self.lin_grad([(off, col, 1.0) for off, col in stops], x1=x1, y1=y1, x2=x2, y2=y2)
        self.body.append(f'<rect width="{W}" height="{H}" fill="{fill}"/>')

    def glow(self, cx: float, cy: float, r: float, col: Tuple[int, int, int],
             alpha: float = 0.85, core: Optional[Tuple[int, int, int]] = None) -> None:
        c0 = core or mix(col, (255, 255, 255), 0.72)
        grad = self.rad_grad([
            (0.0, c0, alpha),
            (0.24, mix(c0, col, 0.45), alpha * 0.62),
            (0.58, col, alpha * 0.22),
            (1.0, col, 0.0),
        ])
        self.body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{grad}"/>')

    def to_svg(self) -> str:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{"".join(self.defs)}</defs>'
            f'{"".join(self.body)}'
            f'</svg>'
        )

    def render_rgb(self) -> Image.Image:
        if resvg_py is None:
            raise RuntimeError(SVG_MISSING_REASON)
        png_bytes = resvg_py.svg_to_bytes(svg_string=self.to_svg(), width=W, height=H)
        return Image.open(io.BytesIO(png_bytes)).convert("RGB")


# ---------------------------------------------------------------------------
# Expressive 16-Emotion Vector Face Renderer
# ---------------------------------------------------------------------------
def draw_vector_face(
    doc: SVGDoc,
    cx: float,
    cy: float,
    r: float,
    face: str,
    skin_top: Tuple[int, int, int],
    skin_bot: Tuple[int, int, int],
    style: str = "modern",
    iris_col: Tuple[int, int, int] = (46, 52, 74),
    rim_col: Optional[Tuple[int, int, int]] = None,
) -> None:
    """Render clean tapered jaw contour + 16 distinct anime vector facial expressions."""
    skin_grad = doc.lin_grad([(0.0, skin_top, 1.0), (1.0, skin_bot, 1.0)], 0.0, 0.0, 0.0, 1.0)
    # Tapered anime face contour
    doc.add(
        f'<path d="M{cx - r*0.92:.1f},{cy - r*0.26:.1f} '
        f'C{cx - r*0.95:.1f},{cy + r*0.56:.1f} {cx - r*0.48:.1f},{cy + r*1.04:.1f} {cx:.1f},{cy + r*1.08:.1f} '
        f'C{cx + r*0.48:.1f},{cy + r*1.04:.1f} {cx + r*0.95:.1f},{cy + r*0.56:.1f} {cx + r*0.92:.1f},{cy - r*0.26:.1f} '
        f'C{cx + r*0.90:.1f},{cy - r*1.04:.1f} {cx - r*0.90:.1f},{cy - r*1.04:.1f} {cx - r*0.92:.1f},{cy - r*0.26:.1f} Z" '
        f'fill="{skin_grad}"/>'
    )
    if rim_col:
        doc.add(
            f'<path d="M{cx + r*0.64:.1f},{cy - r*0.52:.1f} C{cx + r*0.88:.1f},{cy - r*0.1:.1f} '
            f'{cx + r*0.78:.1f},{cy + r*0.52:.1f} {cx + r*0.36:.1f},{cy + r*0.90:.1f}" '
            f'fill="none" stroke="{hx(rim_col)}" stroke-width="{max(1.4, r*0.07):.1f}" opacity="0.58" stroke-linecap="round"/>'
        )

    ink = "#1e2230" if style != "cute" else "#5c3d3b"
    brow_col = "#362c38" if style != "cute" else "#734e49"
    lip_col = "#b55b58" if style != "cute" else "#d9757e"
    tear_col = "#a8e0ff"
    sw = max(1.4, r * 0.068)
    eye_y = cy + r * 0.08
    ex = r * 0.37

    # Blush
    blush_op = 0.52 if face in ("shy", "love") else (0.34 if face in ("smile", "laugh", "cute", "tear", "cry") else 0.22)
    doc.add(f'<ellipse cx="{cx - r*0.49:.1f}" cy="{cy + r*0.35:.1f}" rx="{r*0.22:.1f}" ry="{r*0.11:.1f}" fill="#f58a90" opacity="{blush_op:.2f}"/>')
    doc.add(f'<ellipse cx="{cx + r*0.49:.1f}" cy="{cy + r*0.35:.1f}" rx="{r*0.22:.1f}" ry="{r*0.11:.1f}" fill="#f58a90" opacity="{blush_op:.2f}"/>')
    if face == "shy":
        for bx_s in (cx - r * 0.49, cx + r * 0.49):
            doc.add(f'<path d="M{bx_s - r*0.08:.1f},{cy + r*0.39:.1f} l{r*0.05:.1f},{-r*0.09:.1f} M{bx_s + r*0.02:.1f},{cy + r*0.39:.1f} l{r*0.05:.1f},{-r*0.09:.1f}" stroke="#e05c6a" stroke-width="{max(1.1, sw*0.7):.1f}" stroke-linecap="round"/>')

    # Delicate nose tick
    doc.add(f'<path d="M{cx:.1f},{cy + r*0.29:.1f} Q{cx + r*0.05:.1f},{cy + r*0.38:.1f} {cx - r*0.02:.1f},{cy + r*0.41:.1f}" fill="none" stroke="#c98e77" stroke-width="{max(1.1, sw*0.65):.1f}" stroke-linecap="round"/>')

    # Eyebrows
    by = eye_y - r * 0.30
    if face in ("angry", "firm"):
        dip = r * (0.12 if face == "angry" else 0.07)
        doc.add(f'<path d="M{cx - ex - r*0.17:.1f},{by - dip:.1f} L{cx - ex + r*0.15:.1f},{by + dip*0.7:.1f}" stroke="{ink}" stroke-width="{sw*1.15:.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{cx + ex - r*0.15:.1f},{by + dip*0.7:.1f} L{cx + ex + r*0.17:.1f},{by - dip:.1f}" stroke="{ink}" stroke-width="{sw*1.15:.1f}" stroke-linecap="round"/>')
    elif face in ("sad", "tear", "cry", "worry", "lonely", "miss"):
        doc.add(f'<path d="M{cx - ex - r*0.17:.1f},{by + r*0.08:.1f} Q{cx - ex:.1f},{by - r*0.06:.1f} {cx - ex + r*0.14:.1f},{by - r*0.04:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{cx + ex - r*0.14:.1f},{by - r*0.04:.1f} Q{cx + ex:.1f},{by - r*0.06:.1f} {cx + ex + r*0.17:.1f},{by + r*0.08:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
    elif face == "wow":
        doc.add(f'<path d="M{cx - ex - r*0.16:.1f},{by - r*0.04:.1f} Q{cx - ex:.1f},{by - r*0.20:.1f} {cx - ex + r*0.16:.1f},{by - r*0.04:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{cx + ex - r*0.16:.1f},{by - r*0.04:.1f} Q{cx + ex:.1f},{by - r*0.20:.1f} {cx + ex + r*0.16:.1f},{by - r*0.04:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
    elif face == "wry":
        doc.add(f'<path d="M{cx - ex - r*0.15:.1f},{by + r*0.04:.1f} Q{cx - ex:.1f},{by - r*0.04:.1f} {cx - ex + r*0.15:.1f},{by:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{cx + ex - r*0.15:.1f},{by - r*0.08:.1f} Q{cx + ex:.1f},{by - r*0.14:.1f} {cx + ex + r*0.15:.1f},{by + r*0.04:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
    else:
        doc.add(f'<path d="M{cx - ex - r*0.16:.1f},{by + r*0.02:.1f} Q{cx - ex:.1f},{by - r*0.10:.1f} {cx - ex + r*0.15:.1f},{by + r*0.01:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw*0.92:.1f}" stroke-linecap="round"/>')
        doc.add(f'<path d="M{cx + ex - r*0.15:.1f},{by + r*0.01:.1f} Q{cx + ex:.1f},{by - r*0.10:.1f} {cx + ex + r*0.16:.1f},{by + r*0.02:.1f}" fill="none" stroke="{brow_col}" stroke-width="{sw*0.92:.1f}" stroke-linecap="round"/>')

    # Eyes
    eye_scale = 1.16 if style == "cute" else 1.0
    if face in ("laugh", "shy"):
        for sgn, ec in ((-1, cx - ex), (1, cx + ex)):
            doc.add(f'<path d="M{ec - r*0.16:.1f},{eye_y + r*0.04:.1f} Q{ec:.1f},{eye_y - r*0.14:.1f} {ec + r*0.16:.1f},{eye_y + r*0.04:.1f}" fill="none" stroke="{ink}" stroke-width="{sw*1.25:.1f}" stroke-linecap="round"/>')
    elif face in ("closed", "sleepy", "cry"):
        for sgn, ec in ((-1, cx - ex), (1, cx + ex)):
            doc.add(f'<path d="M{ec - r*0.16:.1f},{eye_y - r*0.02:.1f} Q{ec:.1f},{eye_y + r*0.13:.1f} {ec + r*0.16:.1f},{eye_y - r*0.02:.1f}" fill="none" stroke="{ink}" stroke-width="{sw*1.15:.1f}" stroke-linecap="round"/>')
            if face == "sleepy":
                doc.add(f'<line x1="{ec - r*0.18:.1f}" y1="{eye_y - r*0.08:.1f}" x2="{ec + r*0.18:.1f}" y2="{eye_y - r*0.08:.1f}" stroke="{ink}" stroke-width="{sw*0.75:.1f}" opacity="0.65" stroke-linecap="round"/>')
    elif face == "love":
        for ec in (cx - ex, cx + ex):
            hr = r * 0.14
            doc.add(
                f'<path d="M{ec:.1f},{eye_y + hr*0.95:.1f} '
                f'C{ec - hr*1.2:.1f},{eye_y + hr*0.2:.1f} {ec - hr*1.1:.1f},{eye_y - hr*0.85:.1f} {ec:.1f},{eye_y - hr*0.25:.1f} '
                f'C{ec + hr*1.1:.1f},{eye_y - hr*0.85:.1f} {ec + hr*1.2:.1f},{eye_y + hr*0.2:.1f} {ec:.1f},{eye_y + hr*0.95:.1f} Z" fill="#e65378"/>'
            )
            doc.add(f'<circle cx="{ec - hr*0.35:.1f}" cy="{eye_y - hr*0.28:.1f}" r="{hr*0.24:.1f}" fill="#ffffff" opacity="0.9"/>')
    else:
        irx = r * (0.145 if face == "wow" else 0.132) * eye_scale
        iry = r * (0.18 if face == "wow" else (0.14 if face == "angry" else 0.16)) * eye_scale
        iris_hex = hx(iris_col)
        glow_pupil = "#6be8ff" if style == "scifi" else hx(mix(iris_col, (255, 255, 255), 0.55))
        for sgn, ec in ((-1, cx - ex), (1, cx + ex)):
            doc.add(f'<path d="M{ec - irx*1.35:.1f},{eye_y - iry*1.25:.1f} Q{ec:.1f},{eye_y - iry*1.65:.1f} {ec + irx*1.35:.1f},{eye_y - iry*1.25:.1f}" fill="none" stroke="#c89078" stroke-width="{max(0.9, sw*0.55):.1f}" opacity="0.65"/>')
            doc.add(f'<ellipse cx="{ec:.1f}" cy="{eye_y:.1f}" rx="{irx*1.28:.1f}" ry="{iry:.1f}" fill="#fffdfb"/>')
            doc.add(f'<ellipse cx="{ec:.1f}" cy="{eye_y + iry*0.06:.1f}" rx="{irx:.1f}" ry="{iry*0.95:.1f}" fill="{iris_hex}"/>')
            # Upper shadow crescent in iris
            doc.add(f'<path d="M{ec - irx*0.96:.1f},{eye_y:.1f} A{irx:.1f},{iry*0.9:.1f} 0 0,1 {ec + irx*0.96:.1f},{eye_y:.1f} Z" fill="#111520" opacity="0.6"/>')
            doc.add(f'<ellipse cx="{ec:.1f}" cy="{eye_y + iry*0.52:.1f}" rx="{irx*0.58:.1f}" ry="{iry*0.28:.1f}" fill="{glow_pupil}" opacity="0.68"/>')
            # Crisp anime catchlights
            doc.add(f'<circle cx="{ec - irx*0.36:.1f}" cy="{eye_y - iry*0.34:.1f}" r="{irx*0.36:.1f}" fill="#ffffff"/>')
            doc.add(f'<circle cx="{ec + irx*0.35:.1f}" cy="{eye_y + iry*0.42:.1f}" r="{irx*0.18:.1f}" fill="#ffffff" opacity="0.88"/>')
            # Upper lash + subtle corner wing
            doc.add(f'<path d="M{ec - irx*1.42:.1f},{eye_y - iry*0.15:.1f} Q{ec:.1f},{eye_y - iry*1.25:.1f} {ec + irx*1.42:.1f},{eye_y - iry*0.15:.1f}" fill="none" stroke="{ink}" stroke-width="{sw*1.15:.1f}" stroke-linecap="round"/>')
            doc.add(f'<line x1="{ec + sgn*irx*1.28:.1f}" y1="{eye_y - iry*0.25:.1f}" x2="{ec + sgn*irx*1.65:.1f}" y2="{eye_y - iry*0.48:.1f}" stroke="{ink}" stroke-width="{sw*0.8:.1f}" stroke-linecap="round"/>')

    # Tears for tear / cry
    if face in ("tear", "cry"):
        for ec in (cx - ex, cx + ex):
            ty0 = eye_y + r * 0.14
            if face == "cry":
                doc.add(f'<path d="M{ec:.1f},{ty0:.1f} Q{ec - r*0.03:.1f},{ty0 + r*0.22:.1f} {ec:.1f},{ty0 + r*0.42:.1f}" stroke="{tear_col}" stroke-width="{sw*1.25:.1f}" fill="none" opacity="0.85" stroke-linecap="round"/>')
            dy = ty0 + r * (0.42 if face == "cry" else 0.18)
            doc.add(f'<path d="M{ec:.1f},{dy - r*0.11:.1f} Q{ec - r*0.07:.1f},{dy + r*0.03:.1f} {ec:.1f},{dy + r*0.09:.1f} Q{ec + r*0.07:.1f},{dy + r*0.03:.1f} {ec:.1f},{dy - r*0.11:.1f} Z" fill="{tear_col}" opacity="0.9"/>')

    # Mouth
    my = cy + r * 0.62
    if face == "laugh":
        doc.add(f'<path d="M{cx - r*0.22:.1f},{my - r*0.02:.1f} Q{cx:.1f},{my + r*0.28:.1f} {cx + r*0.22:.1f},{my - r*0.02:.1f} Z" fill="#e6757e" stroke="{ink}" stroke-width="{sw*0.75:.1f}" stroke-linejoin="round"/>')
        doc.add(f'<path d="M{cx - r*0.15:.1f},{my + r*0.01:.1f} Q{cx:.1f},{my + r*0.04:.1f} {cx + r*0.15:.1f},{my + r*0.01:.1f}" stroke="#ffffff" stroke-width="{max(1.2, sw*0.7):.1f}" stroke-linecap="round"/>')
    elif face in ("smile", "love", "shy"):
        doc.add(f'<path d="M{cx - r*0.19:.1f},{my - r*0.02:.1f} Q{cx:.1f},{my + r*0.17:.1f} {cx + r*0.19:.1f},{my - r*0.02:.1f}" fill="none" stroke="{lip_col}" stroke-width="{sw*1.05:.1f}" stroke-linecap="round"/>')
    elif face == "wow":
        doc.add(f'<ellipse cx="{cx:.1f}" cy="{my + r*0.05:.1f}" rx="{r*0.10:.1f}" ry="{r*0.13:.1f}" fill="#e6757e" stroke="{ink}" stroke-width="{sw*0.7:.1f}"/>')
    elif face == "wry":
        doc.add(f'<path d="M{cx - r*0.16:.1f},{my + r*0.04:.1f} Q{cx:.1f},{my + r*0.08:.1f} {cx + r*0.18:.1f},{my - r*0.05:.1f}" fill="none" stroke="{lip_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
    elif face in ("sad", "tear", "cry", "worry", "lonely"):
        doc.add(f'<path d="M{cx - r*0.15:.1f},{my + r*0.08:.1f} Q{cx:.1f},{my - r*0.04:.1f} {cx + r*0.15:.1f},{my + r*0.08:.1f}" fill="none" stroke="{lip_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')
    elif face == "angry":
        doc.add(f'<path d="M{cx - r*0.18:.1f},{my + r*0.09:.1f} Q{cx:.1f},{my - r*0.05:.1f} {cx + r*0.18:.1f},{my + r*0.09:.1f}" fill="none" stroke="{ink}" stroke-width="{sw*1.08:.1f}" stroke-linecap="round"/>')
    elif face == "sleepy":
        doc.add(f'<ellipse cx="{cx:.1f}" cy="{my + r*0.05:.1f}" rx="{r*0.07:.1f}" ry="{r*0.09:.1f}" fill="{lip_col}"/>')
    else:  # firm, miss, closed
        doc.add(f'<line x1="{cx - r*0.14:.1f}" y1="{my + r*0.03:.1f}" x2="{cx + r*0.14:.1f}" y2="{my + r*0.03:.1f}" stroke="{lip_col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')


# ---------------------------------------------------------------------------
# Shared Vector Weather
# ---------------------------------------------------------------------------
def draw_vector_weather(doc: SVGDoc, weather: str, family: str, glow_col: Tuple[int, int, int],
                        sky_top: Tuple[int, int, int], r: random.Random) -> None:
    if weather == "cloudy":
        c_col = mix(sky_top, (235, 240, 248), 0.55)
        doc.add('<g opacity="0.48" filter="url(#b_md)">')
        for _ in range(5):
            cx = r.uniform(120, W - 120)
            cy = r.uniform(75, 290)
            rx = r.uniform(150, 320)
            ry = r.uniform(34, 62)
            doc.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{hx(c_col)}"/>')
        doc.add("</g>")
    elif weather == "rain":
        doc.add('<g stroke-linecap="round">')
        for _ in range(130):
            rx = r.uniform(-60, W + 60)
            ry = r.uniform(-40, H - 90)
            rl = r.uniform(36, 86)
            op = r.uniform(0.14, 0.34)
            doc.add(f'<line x1="{rx:.1f}" y1="{ry:.1f}" x2="{rx - rl*0.18:.1f}" y2="{ry + rl:.1f}" stroke="#dce9f5" stroke-width="1.3" opacity="{op:.2f}"/>')
        for _ in range(34):
            rx = r.uniform(0, W)
            ry = r.uniform(0, H)
            rl = r.uniform(80, 138)
            doc.add(f'<line x1="{rx:.1f}" y1="{ry:.1f}" x2="{rx - rl*0.18:.1f}" y2="{ry + rl:.1f}" stroke="#f0f7ff" stroke-width="2.1" opacity="0.22"/>')
        doc.add("</g>")
        if family == "water":
            for _ in range(5):
                rx = r.uniform(200, W - 200)
                ry = r.uniform(720, 845)
                rw = r.uniform(18, 30)
                doc.add(f'<ellipse cx="{rx:.1f}" cy="{ry:.1f}" rx="{rw:.1f}" ry="{rw*0.22:.1f}" fill="none" stroke="#d0e2f0" stroke-width="1.3" opacity="0.38"/>')
    elif weather == "snow":
        doc.add('<g filter="url(#b_xs)">')
        for _ in range(36):
            sx = r.uniform(0, W)
            sy = r.uniform(0, H * 0.92)
            sr = r.uniform(3.5, 8.5)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#ffffff" opacity="{r.uniform(0.24, 0.55):.2f}"/>')
        doc.add("</g>")
        for _ in range(90):
            sx = r.uniform(0, W)
            sy = r.uniform(0, H * 0.92)
            sr = r.uniform(1.4, 3.8)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#fffefe" opacity="{r.uniform(0.55, 0.92):.2f}"/>')


# ---------------------------------------------------------------------------
# Shared Vector Foregrounds
# ---------------------------------------------------------------------------
def draw_vector_foreground(doc: SVGDoc, front: str, ground: float, fg_col: Tuple[int, int, int],
                           acc_col: Tuple[int, int, int], glow_col: Tuple[int, int, int],
                           style: str, r: random.Random) -> None:
    fr = str(front or "none").lower()
    if not fr or fr == "none":
        return

    if fr in ("lanternline", "stringlights", "bunting"):
        pts = [(float(x), 68.0 + math.sin(math.pi * x / W) * 92.0) for x in range(0, W + 1, 96)]
        d_str = f"M{pts[0][0]:.1f},{pts[0][1]:.1f} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts[1:])
        doc.add(f'<path d="{d_str}" fill="none" stroke="{hx(fg_col)}" stroke-width="2.6" opacity="0.82"/>')
        for px, py in pts[1:-1]:
            if fr == "bunting" or (style == "cute" and fr != "lanternline"):
                fcol = hx(acc_col) if int(px) % 192 == 0 else hx(glow_col)
                doc.add(f'<polygon points="{px - 22:.1f},{py:.1f} {px + 22:.1f},{py:.1f} {px:.1f},{py + 38:.1f}" fill="{fcol}" opacity="0.92"/>')
            elif style == "ancient" or fr == "lanternline":
                doc.add(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{py + 22:.1f}" stroke="{hx(fg_col)}" stroke-width="2"/>')
                doc.glow(px, py + 42, 42, glow_col, 0.55)
                doc.add(f'<ellipse cx="{px:.1f}" cy="{py + 42:.1f}" rx="16" ry="20" fill="{hx(acc_col)}" stroke="{hx(fg_col)}" stroke-width="1.5"/>')
                doc.add(f'<ellipse cx="{px:.1f}" cy="{py + 42:.1f}" rx="8" ry="13" fill="{hx(glow_col)}" opacity="0.9"/>')
                doc.add(f'<line x1="{px:.1f}" y1="{py + 62:.1f}" x2="{px:.1f}" y2="{py + 80:.1f}" stroke="{hx(glow_col)}" stroke-width="2" opacity="0.85"/>')
            else:
                doc.glow(px, py + 12, 24, glow_col, 0.72)
                doc.add(f'<circle cx="{px:.1f}" cy="{py + 12:.1f}" r="5.5" fill="#fffdf0"/>')
        return

    if fr in ("railing", "fence", "balustrade"):
        ry = ground - 90.0
        if style == "ancient":
            doc.add(f'<rect x="0" y="{ry:.1f}" width="{W}" height="10" fill="{hx(acc_col)}" opacity="0.88"/>')
            doc.add(f'<rect x="0" y="{ry + 68:.1f}" width="{W}" height="10" fill="{hx(acc_col)}" opacity="0.82"/>')
            for px in range(80, W, 160):
                doc.add(f'<rect x="{px - 7}" y="{ry - 16:.1f}" width="14" height="{ground - ry + 26:.1f}" rx="3" fill="{hx(acc_col)}"/>')
                doc.add(f'<circle cx="{px}" cy="{ry - 18:.1f}" r="9" fill="{hx(glow_col)}"/>')
        elif style == "scifi":
            doc.add(f'<line x1="0" y1="{ry:.1f}" x2="{W}" y2="{ry:.1f}" stroke="{hx(glow_col)}" stroke-width="3.6" opacity="0.9"/>')
            doc.add(f'<line x1="0" y1="{ry + 38:.1f}" x2="{W}" y2="{ry + 38:.1f}" stroke="{hx(acc_col)}" stroke-width="2" opacity="0.72"/>')
            for px in range(120, W, 240):
                doc.add(f'<line x1="{px}" y1="{ry:.1f}" x2="{px}" y2="{ground + 18:.1f}" stroke="{hx(glow_col)}" stroke-width="4" opacity="0.78"/>')
        elif style == "cute":
            doc.add(f'<rect x="0" y="{ry + 16:.1f}" width="{W}" height="10" fill="#fff9f0" opacity="0.92"/>')
            for px in range(60, W, 92):
                doc.add(f'<rect x="{px - 9}" y="{ry - 8:.1f}" width="18" height="{ground - ry + 18:.1f}" rx="7" fill="#fff9f0" opacity="0.95"/>')
        else:
            for px in range(70, W, 155):
                doc.add(f'<rect x="{px - 4}" y="{ry:.1f}" width="8" height="{ground - ry + 6:.1f}" fill="{hx(fg_col)}"/>')
                doc.add(f'<rect x="{px + 1}" y="{ry:.1f}" width="2.5" height="{ground - ry + 6:.1f}" fill="{hx(glow_col)}" opacity="0.45"/>')
            doc.add(f'<rect x="0" y="{ry - 2:.1f}" width="{W}" height="9" fill="{hx(fg_col)}"/>')
            doc.add(f'<rect x="0" y="{ry - 2:.1f}" width="{W}" height="3" fill="{hx(glow_col)}" opacity="0.82"/>')
            doc.add(f'<line x1="0" y1="{ry + 34:.1f}" x2="{W}" y2="{ry + 34:.1f}" stroke="{hx(fg_col)}" stroke-width="3.2" opacity="0.85"/>')
            doc.add(f'<line x1="0" y1="{ry + 62:.1f}" x2="{W}" y2="{ry + 62:.1f}" stroke="{hx(fg_col)}" stroke-width="3.2" opacity="0.78"/>')
        return

    if fr in ("flowers", "sunflowers", "lavender", "tulips", "wildflowers", "petals"):
        for side_x0, side_x1 in ((20, 560), (1360, W - 20)):
            for _ in range(16):
                fx = r.uniform(side_x0, side_x1)
                fy = r.uniform(ground - 40, H - 35)
                fh = r.uniform(42, 105)
                doc.add(f'<path d="M{fx:.1f},{fy + fh*0.65:.1f} Q{fx + r.uniform(-10, 10):.1f},{fy + fh*0.3:.1f} {fx:.1f},{fy:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="2.8" opacity="0.82"/>')
                fcol = hx(acc_col if r.random() < 0.6 else glow_col)
                frad = r.uniform(10, 19)
                doc.add(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{frad:.1f}" fill="{fcol}" opacity="0.92"/>')
                doc.add(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{frad*0.35:.1f}" fill="#fff8dc"/>')
        return

    if fr in ("reeds", "grass", "wheat", "ferns", "bushes"):
        for side_x0, side_x1 in ((0, 520), (1400, W)):
            for _ in range(24):
                gx = r.uniform(side_x0, side_x1)
                gh = r.uniform(85, 200)
                lean = r.uniform(-42, 42)
                doc.add(f'<path d="M{gx:.1f},{H + 10} Q{gx + lean*0.45:.1f},{H - gh*0.55:.1f} {gx + lean:.1f},{H - gh:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="{r.uniform(2.6, 4.6):.1f}" opacity="0.8" stroke-linecap="round"/>')
                if fr in ("reeds", "wheat"):
                    doc.add(f'<ellipse cx="{gx + lean:.1f}" cy="{H - gh:.1f}" rx="6.5" ry="15" fill="{hx(acc_col if fr == "wheat" else fg_col)}" opacity="0.88"/>')
        return

    if fr in ("stones", "rocks", "steps"):
        scol = mix(fg_col, glow_col, 0.22)
        for k in range(5):
            t = k / 4.0
            sy = ground + 14 + t * 130.0
            sw = 92.0 + t * 112.0
            sh = 15.0 + t * 13.0
            sx = W * 0.5 + math.sin(k * 1.1) * (38.0 * (1.0 - t * 0.5))
            doc.add(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{sw:.1f}" ry="{sh:.1f}" fill="{hx(scol)}" stroke="{hx(fg_col)}" stroke-width="1.8" opacity="0.82"/>')
        return

    if fr in ("lamps", "candles", "lanterns"):
        if fr == "candles":
            for cx in (220, 310, 410, 1510, 1610, 1700):
                ch = r.uniform(44, 86)
                cy = ground + r.uniform(10, 52)
                doc.add(f'<rect x="{cx - 11}" y="{cy - ch:.1f}" width="22" height="{ch:.1f}" rx="3" fill="#fcf6e8" stroke="{hx(fg_col)}" stroke-width="1.4"/>')
                doc.glow(cx, cy - ch - 12, 44, glow_col, 0.72)
                doc.add(f'<ellipse cx="{cx}" cy="{cy - ch - 12:.1f}" rx="5.5" ry="11" fill="#ffec96"/>')
        else:
            for lx in (210, 1710):
                if style == "ancient":
                    doc.add(f'<rect x="{lx - 24}" y="{ground - 16:.1f}" width="48" height="28" rx="3" fill="{hx(fg_col)}"/>')
                    doc.add(f'<rect x="{lx - 10}" y="{ground - 108:.1f}" width="20" height="92" fill="{hx(fg_col)}"/>')
                    doc.add(f'<rect x="{lx - 22}" y="{ground - 150:.1f}" width="44" height="44" fill="{hx(fg_col)}"/>')
                    doc.glow(lx, ground - 128, 62, glow_col, 0.75)
                    doc.add(f'<rect x="{lx - 12}" y="{ground - 142:.1f}" width="24" height="28" rx="2" fill="{hx(glow_col)}"/>')
                    doc.add(f'<polygon points="{lx - 40},{ground - 148:.1f} {lx},{ground - 180:.1f} {lx + 40},{ground - 148:.1f}" fill="{hx(fg_col)}"/>')
                else:
                    doc.add(f'<line x1="{lx}" y1="{ground + 10:.1f}" x2="{lx}" y2="{ground - 255:.1f}" stroke="{hx(fg_col)}" stroke-width="7"/>')
                    arm = lx + (52 if lx < 960 else -52)
                    doc.add(f'<line x1="{lx}" y1="{ground - 250:.1f}" x2="{arm}" y2="{ground - 250:.1f}" stroke="{hx(fg_col)}" stroke-width="4.5"/>')
                    doc.glow(arm, ground - 235, 58, glow_col, 0.8)


# ---------------------------------------------------------------------------
# Shared Vector Landmarks (Hero SVG landmarks + all 105 card_parts fallback)
# ---------------------------------------------------------------------------
def draw_vector_landmark(doc: SVGDoc, landmark: str, pos: str, view: str, horizon: float,
                         far_col: Tuple[int, int, int], mid_col: Tuple[int, int, int],
                         near_col: Tuple[int, int, int], glow_col: Tuple[int, int, int],
                         acc_col: Tuple[int, int, int], style: str) -> None:
    lm = str(landmark or "").lower()
    if not lm:
        return
    # Choose balanced horizontal anchor avoiding center characters when pos=='c'
    lx = 1520.0 if pos == "l" else (400.0 if pos == "r" else 1560.0)
    sc = 0.66 if view == "small" else (1.22 if view == "near" else 1.0)
    by = horizon + 12.0

    if lm == "lighthouse":
        doc.add(f'<path d="M{lx - 220:.1f},{by + 16:.1f} L{W + 40},{by + 4:.1f} L{W + 40},{by + 30:.1f} L{lx - 235:.1f},{by + 28:.1f} Z" fill="{hx(near_col)}"/>')
        doc.add(f'<rect x="{lx - 34*sc:.1f}" y="{by - 16*sc:.1f}" width="{68*sc:.1f}" height="{32*sc:.1f}" rx="3" fill="{hx(mid_col)}"/>')
        doc.add(f'<path d="M{lx - 26*sc:.1f},{by - 16*sc:.1f} L{lx - 15*sc:.1f},{by - 185*sc:.1f} L{lx + 15*sc:.1f},{by - 185*sc:.1f} L{lx + 26*sc:.1f},{by - 16*sc:.1f} Z" fill="#f7eee6"/>')
        doc.add(f'<path d="M{lx - 23*sc:.1f},{by - 60*sc:.1f} L{lx - 20*sc:.1f},{by - 110*sc:.1f} L{lx + 20*sc:.1f},{by - 110*sc:.1f} L{lx + 23*sc:.1f},{by - 60*sc:.1f} Z" fill="{hx(acc_col)}"/>')
        doc.add(f'<path d="M{lx - 17*sc:.1f},{by - 152*sc:.1f} L{lx - 15*sc:.1f},{by - 185*sc:.1f} L{lx + 15*sc:.1f},{by - 185*sc:.1f} L{lx + 17*sc:.1f},{by - 152*sc:.1f} Z" fill="{hx(acc_col)}"/>')
        doc.add(f'<rect x="{lx - 22*sc:.1f}" y="{by - 192*sc:.1f}" width="{44*sc:.1f}" height="{7*sc:.1f}" rx="2" fill="{hx(near_col)}"/>')
        doc.glow(lx, by - 204 * sc, 78 * sc, glow_col, 0.78)
        doc.add(f'<rect x="{lx - 13*sc:.1f}" y="{by - 216*sc:.1f}" width="{26*sc:.1f}" height="{24*sc:.1f}" fill="#fff7c4"/>')
        doc.add(f'<polygon points="{lx - 19*sc:.1f},{by - 216*sc:.1f} {lx:.1f},{by - 238*sc:.1f} {lx + 19*sc:.1f},{by - 216*sc:.1f}" fill="{hx(acc_col)}"/>')
        return

    if lm == "pagoda":
        cur_y = by
        for tier in range(3):
            tw = (46 - tier * 9) * sc
            th = (34 - tier * 4) * sc
            doc.add(f'<rect x="{lx - tw:.1f}" y="{cur_y - th:.1f}" width="{tw*2:.1f}" height="{th:.1f}" fill="{hx(mid_col)}"/>')
            doc.add(f'<path d="M{lx - tw*1.45:.1f},{cur_y - th + 4:.1f} Q{lx:.1f},{cur_y - th - 16*sc:.1f} {lx + tw*1.45:.1f},{cur_y - th + 4:.1f} L{lx + tw:.1f},{cur_y - th - 6*sc:.1f} L{lx - tw:.1f},{cur_y - th - 6*sc:.1f} Z" fill="{hx(near_col)}"/>')
            doc.glow(lx, cur_y - th * 0.5, 16 * sc, glow_col, 0.5)
            cur_y -= th + 6 * sc
        doc.add(f'<line x1="{lx:.1f}" y1="{cur_y:.1f}" x2="{lx:.1f}" y2="{cur_y - 28*sc:.1f}" stroke="{hx(near_col)}" stroke-width="{3.2*sc:.1f}"/>')
        return

    if lm == "torii":
        tw = 76 * sc
        th = 138 * sc
        tcol = hx(acc_col if style != "scifi" else glow_col)
        doc.add(f'<rect x="{lx - tw*0.62:.1f}" y="{by - th:.1f}" width="{12*sc:.1f}" height="{th:.1f}" fill="{tcol}"/>')
        doc.add(f'<rect x="{lx + tw*0.62 - 12*sc:.1f}" y="{by - th:.1f}" width="{12*sc:.1f}" height="{th:.1f}" fill="{tcol}"/>')
        doc.add(f'<path d="M{lx - tw*1.05:.1f},{by - th - 6*sc:.1f} Q{lx:.1f},{by - th + 10*sc:.1f} {lx + tw*1.05:.1f},{by - th - 6*sc:.1f} L{lx + tw*0.95:.1f},{by - th + 12*sc:.1f} Q{lx:.1f},{by - th + 24*sc:.1f} {lx - tw*0.95:.1f},{by - th + 12*sc:.1f} Z" fill="{tcol}"/>')
        doc.add(f'<rect x="{lx - tw*0.85:.1f}" y="{by - th*0.72:.1f}" width="{tw*1.7:.1f}" height="{9*sc:.1f}" fill="{tcol}"/>')
        return

    if lm == "ferris":
        wy = by - 145 * sc
        wr = 128 * sc
        doc.add(f'<line x1="{lx}" y1="{wy:.1f}" x2="{lx - 55*sc:.1f}" y2="{by + 8:.1f}" stroke="{hx(mid_col)}" stroke-width="{5*sc:.1f}"/>')
        doc.add(f'<line x1="{lx}" y1="{wy:.1f}" x2="{lx + 55*sc:.1f}" y2="{by + 8:.1f}" stroke="{hx(mid_col)}" stroke-width="{5*sc:.1f}"/>')
        doc.add(f'<circle cx="{lx:.1f}" cy="{wy:.1f}" r="{wr:.1f}" fill="none" stroke="{hx(mid_col)}" stroke-width="{4.5*sc:.1f}"/>')
        doc.add(f'<circle cx="{lx:.1f}" cy="{wy:.1f}" r="{wr*0.78:.1f}" fill="none" stroke="{hx(glow_col)}" stroke-width="{1.8*sc:.1f}" opacity="0.65"/>')
        for k in range(12):
            ang = k * (math.pi / 6.0)
            gx = lx + math.cos(ang) * wr
            gy = wy + math.sin(ang) * wr
            doc.add(f'<line x1="{lx:.1f}" y1="{wy:.1f}" x2="{gx:.1f}" y2="{gy:.1f}" stroke="{hx(far_col)}" stroke-width="1.5" opacity="0.7"/>')
            doc.glow(gx, gy, 15 * sc, glow_col, 0.55)
            doc.add(f'<rect x="{gx - 7*sc:.1f}" y="{gy + 3*sc:.1f}" width="{14*sc:.1f}" height="{12*sc:.1f}" rx="3" fill="{hx(acc_col)}"/>')
        return

    if lm == "windmill":
        doc.add(f'<path d="M{lx - 34*sc:.1f},{by:.1f} L{lx - 20*sc:.1f},{by - 150*sc:.1f} L{lx + 20*sc:.1f},{by - 150*sc:.1f} L{lx + 34*sc:.1f},{by:.1f} Z" fill="{hx(mid_col)}"/>')
        doc.add(f'<path d="M{lx - 24*sc:.1f},{by - 150*sc:.1f} Q{lx:.1f},{by - 184*sc:.1f} {lx + 24*sc:.1f},{by - 150*sc:.1f} Z" fill="{hx(acc_col)}"/>')
        hy = by - 135 * sc
        for ang in (35, 125, 215, 305):
            rad = math.radians(ang)
            ex = lx + math.cos(rad) * 112 * sc
            ey = hy + math.sin(rad) * 112 * sc
            px = -math.sin(rad) * 14 * sc
            py = math.cos(rad) * 14 * sc
            doc.add(f'<line x1="{lx:.1f}" y1="{hy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{hx(near_col)}" stroke-width="{3.2*sc:.1f}"/>')
            doc.add(f'<polygon points="{lx + math.cos(rad)*22*sc:.1f},{hy + math.sin(rad)*22*sc:.1f} {ex:.1f},{ey:.1f} {ex + px:.1f},{ey + py:.1f} {lx + math.cos(rad)*22*sc + px:.1f},{hy + math.sin(rad)*22*sc + py:.1f}" fill="#f7efe4" opacity="0.82"/>')
        return

    if lm in ("castle", "church", "chapel"):
        doc.add(f'<rect x="{lx - 56*sc:.1f}" y="{by - 90*sc:.1f}" width="{112*sc:.1f}" height="{90*sc:.1f}" fill="{hx(mid_col)}"/>')
        doc.add(f'<rect x="{lx - 70*sc:.1f}" y="{by - 135*sc:.1f}" width="{30*sc:.1f}" height="{135*sc:.1f}" fill="{hx(near_col)}"/>')
        doc.add(f'<rect x="{lx + 40*sc:.1f}" y="{by - 135*sc:.1f}" width="{30*sc:.1f}" height="{135*sc:.1f}" fill="{hx(near_col)}"/>')
        doc.add(f'<rect x="{lx - 18*sc:.1f}" y="{by - 170*sc:.1f}" width="{36*sc:.1f}" height="{170*sc:.1f}" fill="{hx(near_col)}"/>')
        for tx, tw, ty in ((lx - 55*sc, 20*sc, by - 135*sc), (lx + 55*sc, 20*sc, by - 135*sc), (lx, 24*sc, by - 170*sc)):
            doc.add(f'<polygon points="{tx - tw:.1f},{ty:.1f} {tx:.1f},{ty - 44*sc:.1f} {tx + tw:.1f},{ty:.1f}" fill="{hx(acc_col)}"/>')
        doc.glow(lx, by - 55 * sc, 40 * sc, glow_col, 0.5)
        doc.add(f'<path d="M{lx - 12*sc:.1f},{by:.1f} L{lx - 12*sc:.1f},{by - 40*sc:.1f} A{12*sc:.1f},{14*sc:.1f} 0 0,1 {lx + 12*sc:.1f},{by - 40*sc:.1f} L{lx + 12*sc:.1f},{by:.1f} Z" fill="{hx(glow_col)}"/>')
        return

    if lm == "bigtree":
        doc.add(f'<path d="M{lx - 22*sc:.1f},{by + 6:.1f} Q{lx - 10*sc:.1f},{by - 90*sc:.1f} {lx - 14*sc:.1f},{by - 160*sc:.1f} L{lx + 14*sc:.1f},{by - 160*sc:.1f} Q{lx + 10*sc:.1f},{by - 90*sc:.1f} {lx + 24*sc:.1f},{by + 6:.1f} Z" fill="{hx(near_col)}"/>')
        for dx, dy, rad, cc in ((-58, -175, 68, mid_col), (56, -168, 66, mid_col), (0, -212, 82, far_col), (-22, -162, 54, acc_col)):
            doc.add(f'<circle cx="{lx + dx*sc:.1f}" cy="{by + dy*sc:.1f}" r="{rad*sc:.1f}" fill="{hx(cc)}" opacity="0.92"/>')
        return

    if lm in ("bridge", "waterwheel", "clocktower", "tower"):
        if lm == "bridge":
            bx0, bx1 = lx - 160 * sc, lx + 160 * sc
            bxm = lx
            doc.add(f'<path d="M{bx0:.1f},{by + 10:.1f} Q{bxm:.1f},{by - 88*sc:.1f} {bx1:.1f},{by + 10:.1f} L{bx1 - 28*sc:.1f},{by + 10:.1f} Q{bxm:.1f},{by - 46*sc:.1f} {bx0 + 28*sc:.1f},{by + 10:.1f} Z" fill="{hx(mid_col)}"/>')
            return
        if lm == "waterwheel":
            wy = by - 55 * sc
            wr = 68 * sc
            doc.add(f'<circle cx="{lx:.1f}" cy="{wy:.1f}" r="{wr:.1f}" fill="none" stroke="{hx(mid_col)}" stroke-width="{7*sc:.1f}"/>')
            for k in range(8):
                a = k * math.pi / 4.0
                doc.add(f'<line x1="{lx:.1f}" y1="{wy:.1f}" x2="{lx + math.cos(a)*wr:.1f}" y2="{wy + math.sin(a)*wr:.1f}" stroke="{hx(near_col)}" stroke-width="{3.2*sc:.1f}"/>')
            return
        # clocktower / tower
        doc.add(f'<rect x="{lx - 26*sc:.1f}" y="{by - 195*sc:.1f}" width="{52*sc:.1f}" height="{195*sc:.1f}" fill="{hx(mid_col)}"/>')
        doc.add(f'<polygon points="{lx - 32*sc:.1f},{by - 195*sc:.1f} {lx:.1f},{by - 255*sc:.1f} {lx + 32*sc:.1f},{by - 195*sc:.1f}" fill="{hx(acc_col)}"/>')
        if lm == "clocktower":
            doc.glow(lx, by - 148 * sc, 34 * sc, glow_col, 0.72)
            doc.add(f'<circle cx="{lx:.1f}" cy="{by - 148*sc:.1f}" r="{16*sc:.1f}" fill="#fff7e2" stroke="{hx(near_col)}" stroke-width="2.5"/>')
            doc.add(f'<path d="M{lx:.1f},{by - 158*sc:.1f} V{by - 148*sc:.1f} L{lx + 8*sc:.1f},{by - 142*sc:.1f}" stroke="{hx(near_col)}" stroke-width="2" fill="none"/>')
        return

    # Universal fallback for all remaining 105 card_parts landmarks
    shapes = G.load_landmark_shapes()
    entry = shapes.get(lm)
    if not entry:
        return
    wide, ops = entry
    col_map = {"f": far_col, "m": mid_col, "s": near_col, "h": acc_col, "g": glow_col, "w": glow_col}
    sx = (W - 360.0) if pos == "l" else (360.0 if pos == "r" else (960.0 if wide else 1520.0))
    sy = horizon + 25.0
    scale = (1.35 if wide else 1.15) * sc
    for op in ops:
        kind = op[0]
        if kind == "r":
            _, x0, y0, x1, y1, cc, _ = op
            c_col = hx(col_map.get(cc, mid_col))
            px0, py0 = sx + min(x0, x1) * scale, sy + min(y0, y1) * scale
            pw, ph = abs(x1 - x0) * scale, abs(y1 - y0) * scale
            doc.add(f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="{c_col}" opacity="0.92"/>')
        elif kind == "w":
            _, x0, y0, x1, y1 = op
            px0, py0 = sx + min(x0, x1) * scale, sy + min(y0, y1) * scale
            pw, ph = abs(x1 - x0) * scale, abs(y1 - y0) * scale
            doc.add(f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="{hx(glow_col)}" opacity="0.88"/>')
        elif kind == "g":
            _, gx, gy, rad = op
            doc.glow(sx + gx * scale, sy + gy * scale, rad * scale * 1.4, glow_col, 0.72)
        elif kind == "e":
            _, cx0, cy0, rx, ry, cc = op
            doc.add(f'<ellipse cx="{sx + cx0*scale:.1f}" cy="{sy + cy0*scale:.1f}" rx="{rx*scale:.1f}" ry="{ry*scale:.1f}" fill="{hx(col_map.get(cc, mid_col))}" opacity="0.92"/>')
        elif kind == "p":
            _, pts, cc, _ = op
            pstr = " ".join(f"{sx + px*scale:.1f},{sy + py*scale:.1f}" for px, py in pts)
            doc.add(f'<polygon points="{pstr}" fill="{hx(col_map.get(cc, mid_col))}" opacity="0.92"/>')
        elif kind == "l":
            _, pts, cc, lw = op
            pstr = "M" + " L".join(f"{sx + px*scale:.1f},{sy + py*scale:.1f}" for px, py in pts)
            doc.add(f'<path d="{pstr}" fill="none" stroke="{hx(col_map.get(cc, mid_col))}" stroke-width="{max(1.5, lw*scale):.1f}" stroke-linecap="round"/>')


# ---------------------------------------------------------------------------
# Shared Vector Props + Held Item Helpers
# ---------------------------------------------------------------------------
def draw_held_coffee_cup(doc: SVGDoc, hx_c: float, hy_c: float, steam_col: str = "#fff3de") -> None:
    """Crisp takeaway coffee cup with sleeve, lid, and steam wisps held naturally in hand."""
    doc.add(f'<polygon points="{hx_c - 10:.1f},{hy_c:.1f} {hx_c + 10:.1f},{hy_c:.1f} {hx_c + 7.5:.1f},{hy_c + 22:.1f} {hx_c - 7.5:.1f},{hy_c + 22:.1f}" fill="#fff8ef"/>')
    doc.add(f'<polygon points="{hx_c - 9:.1f},{hy_c + 6:.1f} {hx_c + 9:.1f},{hy_c + 6:.1f} {hx_c + 8:.1f},{hy_c + 16:.1f} {hx_c - 8:.1f},{hy_c + 16:.1f}" fill="#b8845c"/>')
    doc.add(f'<rect x="{hx_c - 11:.1f}" y="{hy_c - 4:.1f}" width="22" height="4.5" rx="2" fill="#e6dcd2"/>')
    doc.add(f'<path d="M{hx_c - 2:.1f},{hy_c - 7:.1f} Q{hx_c - 7:.1f},{hy_c - 16:.1f} {hx_c - 1:.1f},{hy_c - 24:.1f}" fill="none" stroke="{steam_col}" stroke-width="1.6" opacity="0.65" stroke-linecap="round"/>')
    doc.add(f'<path d="M{hx_c + 4:.1f},{hy_c - 7:.1f} Q{hx_c + 8:.1f},{hy_c - 16:.1f} {hx_c + 3:.1f},{hy_c - 25:.1f}" fill="none" stroke="{steam_col}" stroke-width="1.5" opacity="0.55" stroke-linecap="round"/>')


def draw_vector_props(
    doc: SVGDoc,
    prop: str,
    info: Dict[str, Any],
    ground: float,
    ref_x: float,
    orb_xy: Optional[Tuple[float, float]],
    orb_r: float,
    acc_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
    fg_col: Tuple[int, int, int],
    style: str,
    r: random.Random,
    has_people: bool = True,
) -> None:
    pr = str(prop or "none").lower()
    if pr in ("none",) or (has_people and pr in ("umbrella", "coffee", "tea")):
        return
    if pr not in NATIVE_SVG_PROPS:
        return

    count = int(info.get("count", 1) or 1)
    n_var = int(info.get("n", 0) or 0)
    frame = str(info.get("frame") or "mid").lower()

    # Atmospheric scattered/sky props
    if pr == "birds":
        for bx, by, sc in ((660, 240, 1.0), (725, 212, 0.8), (790, 255, 0.68), (1240, 230, 0.88))[: max(2, min(4, count + 1))]:
            doc.add(f'<path d="M{bx - 18*sc:.1f},{by + 4*sc:.1f} Q{bx - 8*sc:.1f},{by - 9*sc:.1f} {bx:.1f},{by:.1f} Q{bx + 8*sc:.1f},{by - 9*sc:.1f} {bx + 18*sc:.1f},{by + 4*sc:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="{2.5*sc:.1f}" stroke-linecap="round"/>')
        return
    if pr == "stars":
        for k in range(max(14, count * 6)):
            sx, sy = r.uniform(60, W - 60), r.uniform(45, ground * 0.56)
            sr = r.uniform(1.4, 3.4) if k % 4 else r.uniform(4.0, 6.5)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#fffbe6" opacity="{r.uniform(0.45, 0.95):.2f}"/>')
            if k % 5 == 0:
                doc.add(f'<path d="M{sx - sr*2.4:.1f},{sy:.1f} H{sx + sr*2.4:.1f} M{sx:.1f},{sy - sr*2.4:.1f} V{sy + sr*2.4:.1f}" stroke="#fffbe6" stroke-width="1.2" opacity="0.78"/>')
        return
    if pr == "shooting":
        for k in range(max(1, min(3, count))):
            sx = 420 + k * 420 + (n_var % 3) * 70
            sy = 150 + k * 75
            grad = doc.lin_grad([(0.0, (255, 252, 224), 0.95), (1.0, glow_col, 0.0)], 0.0, 0.0, 1.0, 1.0)
            doc.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx + 210:.1f}" y2="{sy - 84:.1f}" stroke="{grad}" stroke-width="3.6" stroke-linecap="round"/>')
            doc.glow(sx, sy, 18, glow_col, 0.88)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4.5" fill="#ffffff"/>')
        return
    if pr == "bigmoon":
        mx = 420 if ref_x > 960 else 1500
        doc.glow(mx, 235, 240, glow_col, 0.72)
        doc.add(f'<circle cx="{mx}" cy="235" r="108" fill="#fff7dc" opacity="0.96"/>')
        return
    if pr == "rainbow":
        ry = ground - 40
        rx = W * 0.5
        for idx, rc in enumerate(((242, 118, 122), (248, 182, 112), (248, 234, 134), (132, 212, 152), (126, 188, 245), (178, 144, 232))):
            rad = 660 - idx * 14
            doc.add(f'<path d="M{rx - rad:.1f},{ry:.1f} A{rad},{rad*0.72:.1f} 0 0,1 {rx + rad:.1f},{ry:.1f}" fill="none" stroke="{hx(rc)}" stroke-width="13" opacity="0.34" filter="url(#b_xs)"/>')
        return
    if pr in ("petals", "leaves"):
        col_a = (255, 198, 214) if pr == "petals" else mix(acc_col, (224, 128, 72), 0.5)
        for _ in range(28):
            px, py = r.uniform(40, W - 40), r.uniform(60, ground - 20)
            ang = r.uniform(0, 180)
            doc.add(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="8.5" ry="4.2" transform="rotate({ang:.1f} {px:.1f} {py:.1f})" fill="{hx(col_a)}" opacity="{r.uniform(0.55, 0.9):.2f}"/>')
        return
    if pr == "fireflies":
        for _ in range(max(18, count * 8)):
            fx, fy = r.uniform(80, W - 80), r.uniform(ground - 320, ground + 40)
            doc.glow(fx, fy, r.uniform(16, 30), (242, 255, 150), 0.72)
            doc.add(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="3.2" fill="#ffffd6"/>')
        return
    if pr == "fireworks":
        for idx in range(max(1, min(3, count))):
            fx = 440 + idx * 520 + (n_var % 2) * 90
            fy = 210 + (idx % 2) * 70
            fc = acc_col if idx % 2 == 0 else glow_col
            doc.glow(fx, fy, 110, fc, 0.45)
            for a in range(0, 360, 24):
                rad = math.radians(a)
                doc.add(f'<line x1="{fx + math.cos(rad)*18:.1f}" y1="{fy + math.sin(rad)*18:.1f}" x2="{fx + math.cos(rad)*86:.1f}" y2="{fy + math.sin(rad)*86:.1f}" stroke="{hx(fc)}" stroke-width="2.4" stroke-linecap="round" opacity="0.88"/>')
        return
    if pr == "bubbles":
        for _ in range(18):
            bx, by, br = r.uniform(120, W - 120), r.uniform(140, ground - 40), r.uniform(12, 34)
            doc.add(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" fill="{hx(glow_col)}" fill-opacity="0.14" stroke="#ffffff" stroke-width="1.6" opacity="0.65"/>')
            doc.add(f'<circle cx="{bx - br*0.32:.1f}" cy="{by - br*0.32:.1f}" r="{br*0.2:.1f}" fill="#ffffff" opacity="0.72"/>')
        return
    if pr == "raincloud":
        anchors = [{"head": (ref_x, ground - 260.0), "hand_r": (ref_x + 40.0, ground - 160.0)}]
        spots = G.stage_prop_positions(frame, anchors, ground, 1, n_var, r, orb_xy, orb_r)
        for sx, sy, sc in spots:
            s = sc / 150.0
            doc.add(f'<path d="M{sx - 75*s:.1f},{sy + 12*s:.1f} C{sx - 85*s:.1f},{sy - 24*s:.1f} {sx - 40*s:.1f},{sy - 46*s:.1f} {sx - 10*s:.1f},{sy - 30*s:.1f} C{sx + 15*s:.1f},{sy - 56*s:.1f} {sx + 68*s:.1f},{sy - 42*s:.1f} {sx + 74*s:.1f},{sy - 8*s:.1f} C{sx + 92*s:.1f},{sy + 2*s:.1f} {sx + 84*s:.1f},{sy + 24*s:.1f} {sx + 60*s:.1f},{sy + 24*s:.1f} L{sx - 58*s:.1f},{sy + 24*s:.1f} Z" fill="{hx(mix(fg_col, (165, 182, 206), 0.6))}" opacity="0.9"/>')
            for dx in (-38, -12, 14, 40):
                doc.add(f'<line x1="{sx + dx*s:.1f}" y1="{sy + 32*s:.1f}" x2="{sx + (dx - 8)*s:.1f}" y2="{sy + 68*s:.1f}" stroke="#cce2f5" stroke-width="2.5" stroke-linecap="round"/>')
        return
    if pr == "tears":
        for _ in range(12):
            tx, ty = r.uniform(220, W - 220), r.uniform(160, ground - 100)
            doc.add(f'<path d="M{tx:.1f},{ty - 14:.1f} Q{tx - 10:.1f},{ty + 4:.1f} {tx:.1f},{ty + 12:.1f} Q{tx + 10:.1f},{ty + 4:.1f} {tx:.1f},{ty - 14:.1f} Z" fill="#b8e4ff" opacity="0.72"/>')
        return

    # Focal emblem / object props positioned via G.stage_prop_positions
    anchors = [{"head": (ref_x, ground - 260.0), "hand_r": (ref_x + 40.0, ground - 160.0)},
               {"head": (ref_x + 80.0, ground - 260.0), "hand_l": (ref_x - 40.0, ground - 160.0)}]
    spots = G.stage_prop_positions(frame, anchors, ground, count, n_var, r, orb_xy, orb_r)
    for sx, sy, sz in spots:
        s = sz / 145.0
        if pr == "hearts":
            doc.glow(sx, sy, 52 * s, acc_col, 0.35)
            doc.add(f'<path d="M{sx:.1f},{sy + 32*s:.1f} C{sx - 52*s:.1f},{sy + 4*s:.1f} {sx - 48*s:.1f},{sy - 36*s:.1f} {sx:.1f},{sy - 12*s:.1f} C{sx + 48*s:.1f},{sy - 36*s:.1f} {sx + 52*s:.1f},{sy + 4*s:.1f} {sx:.1f},{sy + 32*s:.1f} Z" fill="{hx(acc_col)}" opacity="0.9"/>')
        elif pr == "lantern":
            doc.glow(sx, sy, 68 * s, glow_col, 0.72)
            doc.add(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{22*s:.1f}" ry="{28*s:.1f}" fill="{hx(acc_col)}" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{11*s:.1f}" ry="{18*s:.1f}" fill="#fff3bd"/>')
            doc.add(f'<line x1="{sx:.1f}" y1="{sy + 28*s:.1f}" x2="{sx:.1f}" y2="{sy + 52*s:.1f}" stroke="{hx(glow_col)}" stroke-width="2.5"/>')
        elif pr in ("butterfly", "butterflies"):
            bcol = hx(acc_col)
            doc.add(f'<path d="M{sx:.1f},{sy:.1f} C{sx - 34*s:.1f},{sy - 34*s:.1f} {sx - 44*s:.1f},{sy + 6*s:.1f} {sx:.1f},{sy + 8*s:.1f} C{sx + 44*s:.1f},{sy + 6*s:.1f} {sx + 34*s:.1f},{sy - 34*s:.1f} {sx:.1f},{sy:.1f} Z" fill="{bcol}" opacity="0.88"/>')
            doc.add(f'<path d="M{sx:.1f},{sy + 6:.1f} C{sx - 26*s:.1f},{sy + 6*s:.1f} {sx - 24*s:.1f},{sy + 32*s:.1f} {sx:.1f},{sy + 18*s:.1f} C{sx + 24*s:.1f},{sy + 32*s:.1f} {sx + 26*s:.1f},{sy + 6*s:.1f} {sx:.1f},{sy + 6:.1f} Z" fill="{hx(glow_col)}" opacity="0.82"/>')
        elif pr == "balloons":
            for dx, dy, bc in ((-22, 0, acc_col), (18, -14, glow_col)):
                doc.add(f'<ellipse cx="{sx + dx*s:.1f}" cy="{sy + dy*s:.1f}" rx="{22*s:.1f}" ry="{28*s:.1f}" fill="{hx(bc)}" opacity="0.9"/>')
                doc.add(f'<path d="M{sx + dx*s:.1f},{sy + dy*s + 28*s:.1f} Q{sx + dx*s - 6*s:.1f},{sy + dy*s + 54*s:.1f} {sx:.1f},{sy + 76*s:.1f}" fill="none" stroke="#ffffff" stroke-width="1.6" opacity="0.75"/>')
        elif pr == "letter":
            doc.add(f'<rect x="{sx - 34*s:.1f}" y="{sy - 22*s:.1f}" width="{68*s:.1f}" height="{44*s:.1f}" rx="4" fill="#fffaf0" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<path d="M{sx - 34*s:.1f},{sy - 22*s:.1f} L{sx:.1f},{sy + 6*s:.1f} L{sx + 34*s:.1f},{sy - 22*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 4*s:.1f}" r="{5.5*s:.1f}" fill="{hx(acc_col)}"/>')
        elif pr in ("rose", "flower"):
            doc.add(f'<line x1="{sx:.1f}" y1="{sy + 8*s:.1f}" x2="{sx:.1f}" y2="{sy + 54*s:.1f}" stroke="#4e8260" stroke-width="{3.2*s:.1f}" stroke-linecap="round"/>')
            doc.add(f'<ellipse cx="{sx + 10*s:.1f}" cy="{sy + 34*s:.1f}" rx="{11*s:.1f}" ry="{5*s:.1f}" transform="rotate(-25 {sx + 10*s:.1f} {sy + 34*s:.1f})" fill="#55946b"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{18*s:.1f}" fill="{hx(acc_col)}"/>')
            doc.add(f'<path d="M{sx - 9*s:.1f},{sy - 2*s:.1f} Q{sx:.1f},{sy - 12*s:.1f} {sx + 9*s:.1f},{sy + 2*s:.1f}" fill="none" stroke="#fff0f2" stroke-width="1.8" opacity="0.8"/>')
        elif pr == "ring":
            doc.glow(sx, sy, 48 * s, glow_col, 0.55)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 6*s:.1f}" r="{22*s:.1f}" fill="none" stroke="#f7d57e" stroke-width="{5*s:.1f}"/>')
            doc.add(f'<polygon points="{sx - 8*s:.1f},{sy - 18*s:.1f} {sx:.1f},{sy - 28*s:.1f} {sx + 8*s:.1f},{sy - 18*s:.1f} {sx:.1f},{sy - 10*s:.1f}" fill="#e6f9ff"/>')
        elif pr == "crown":
            doc.glow(sx, sy, 50 * s, glow_col, 0.45)
            doc.add(f'<polygon points="{sx - 30*s:.1f},{sy + 16*s:.1f} {sx - 34*s:.1f},{sy - 14*s:.1f} {sx - 14*s:.1f},{sy + 2*s:.1f} {sx:.1f},{sy - 22*s:.1f} {sx + 14*s:.1f},{sy + 2*s:.1f} {sx + 34*s:.1f},{sy - 14*s:.1f} {sx + 30*s:.1f},{sy + 16*s:.1f}" fill="#f5c95d" stroke="{hx(fg_col)}" stroke-width="1.8"/>')
        elif pr == "guitar":
            doc.add(f'<ellipse cx="{sx - 6*s:.1f}" cy="{sy + 12*s:.1f}" rx="{22*s:.1f}" ry="{26*s:.1f}" fill="#b86b42" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<ellipse cx="{sx - 2*s:.1f}" cy="{sy - 8*s:.1f}" rx="{16*s:.1f}" ry="{18*s:.1f}" fill="#b86b42" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<circle cx="{sx - 4*s:.1f}" cy="{sy + 8*s:.1f}" r="{7*s:.1f}" fill="#452718"/>')
            doc.add(f'<line x1="{sx - 2*s:.1f}" y1="{sy - 18*s:.1f}" x2="{sx + 24*s:.1f}" y2="{sy - 56*s:.1f}" stroke="#452718" stroke-width="{6*s:.1f}" stroke-linecap="round"/>')
        elif pr == "camera":
            doc.add(f'<rect x="{sx - 32*s:.1f}" y="{sy - 20*s:.1f}" width="{64*s:.1f}" height="{42*s:.1f}" rx="7" fill="#32384a" stroke="#e6e9f2" stroke-width="2"/>')
            doc.add(f'<rect x="{sx - 14*s:.1f}" y="{sy - 27*s:.1f}" width="{24*s:.1f}" height="{9*s:.1f}" rx="3" fill="#32384a"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 1*s:.1f}" r="{14*s:.1f}" fill="#1b202e" stroke="#a6b5cc" stroke-width="3"/>')
            doc.add(f'<circle cx="{sx - 4*s:.1f}" cy="{sy - 3*s:.1f}" r="{4*s:.1f}" fill="#ffffff" opacity="0.65"/>')
        elif pr == "clock":
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{30*s:.1f}" fill="#fffaf0" stroke="{hx(fg_col)}" stroke-width="4"/>')
            doc.add(f'<path d="M{sx:.1f},{sy - 18*s:.1f} V{sy:.1f} L{sx + 13*s:.1f},{sy + 7*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="3" stroke-linecap="round"/>')
        elif pr == "candle":
            doc.add(f'<rect x="{sx - 12*s:.1f}" y="{sy - 8*s:.1f}" width="{24*s:.1f}" height="{48*s:.1f}" rx="3" fill="#fcf5e6"/>')
            doc.glow(sx, sy - 20 * s, 44 * s, glow_col, 0.72)
            doc.add(f'<ellipse cx="{sx:.1f}" cy="{sy - 20*s:.1f}" rx="{6*s:.1f}" ry="{12*s:.1f}" fill="#ffe896"/>')
        elif pr == "wings":
            doc.glow(sx, sy, 68 * s, glow_col, 0.35)
            for sgn in (-1, 1):
                doc.add(f'<path d="M{sx:.1f},{sy + 8*s:.1f} C{sx + sgn*26*s:.1f},{sy - 42*s:.1f} {sx + sgn*82*s:.1f},{sy - 34*s:.1f} {sx + sgn*76*s:.1f},{sy + 6*s:.1f} C{sx + sgn*56*s:.1f},{sy + 14*s:.1f} {sx + sgn*26*s:.1f},{sy + 26*s:.1f} {sx:.1f},{sy + 14*s:.1f} Z" fill="#fffaf5" opacity="0.86"/>')
        elif pr == "thread":
            doc.add(f'<path d="M240,{ground - 70:.1f} C620,{ground - 120:.1f} 1300,{ground - 40:.1f} 1680,{ground - 85:.1f}" fill="none" stroke="#e64e5a" stroke-width="3.2" opacity="0.88"/>')
        elif pr == "paperboat":
            by = max(ground - 15.0, 790.0)
            doc.add(f'<polygon points="{sx - 34*s:.1f},{by:.1f} {sx + 34*s:.1f},{by:.1f} {sx + 22*s:.1f},{by + 14*s:.1f} {sx - 22*s:.1f},{by + 14*s:.1f}" fill="#fffaf0" stroke="{hx(fg_col)}" stroke-width="1.5"/>')
            doc.add(f'<polygon points="{sx - 18*s:.1f},{by:.1f} {sx:.1f},{by - 24*s:.1f} {sx + 18*s:.1f},{by:.1f}" fill="#f2ece0" stroke="{hx(fg_col)}" stroke-width="1.5"/>')
        elif pr == "cranes":
            doc.add(f'<polygon points="{sx - 28*s:.1f},{sy:.1f} {sx:.1f},{sy - 16*s:.1f} {sx + 28*s:.1f},{sy - 6*s:.1f} {sx + 8*s:.1f},{sy + 12*s:.1f}" fill="#fff7e8" opacity="0.92"/>')
        elif pr == "broken":
            doc.add(f'<path d="M{sx - 4*s:.1f},{sy - 12*s:.1f} C{sx - 40*s:.1f},{sy - 32*s:.1f} {sx - 46*s:.1f},{sy + 6*s:.1f} {sx - 4*s:.1f},{sy + 28*s:.1f} L{sx - 12*s:.1f},{sy + 6*s:.1f} Z" fill="{hx(acc_col)}" opacity="0.88"/>')
            doc.add(f'<path d="M{sx + 6*s:.1f},{sy - 10*s:.1f} C{sx + 42*s:.1f},{sy - 30*s:.1f} {sx + 48*s:.1f},{sy + 8*s:.1f} {sx + 6*s:.1f},{sy + 30*s:.1f} L{sx + 14*s:.1f},{sy + 8*s:.1f} Z" fill="{hx(acc_col)}" opacity="0.88"/>')
        elif pr == "dandelion":
            doc.add(f'<line x1="{sx:.1f}" y1="{sy + 48*s:.1f}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="{hx(fg_col)}" stroke-width="2.5"/>')
            doc.glow(sx, sy, 42 * s, (255, 252, 235), 0.72)
            for a in range(0, 360, 30):
                rad = math.radians(a)
                doc.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx + math.cos(rad)*22*s:.1f}" y2="{sy + math.sin(rad)*22*s:.1f}" stroke="#fffcf2" stroke-width="1.5"/>')
                doc.add(f'<circle cx="{sx + math.cos(rad)*22*s:.1f}" cy="{sy + math.sin(rad)*22*s:.1f}" r="2.2" fill="#ffffff"/>')
        elif pr == "bike":
            by = ground + 2
            doc.add(f'<circle cx="{sx - 48*s:.1f}" cy="{by - 28*s:.1f}" r="{26*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="4"/>')
            doc.add(f'<circle cx="{sx + 48*s:.1f}" cy="{by - 28*s:.1f}" r="{26*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="4"/>')
            doc.add(f'<path d="M{sx - 48*s:.1f},{by - 28*s:.1f} L{sx - 6*s:.1f},{by - 28*s:.1f} L{sx + 28*s:.1f},{by - 64*s:.1f} L{sx - 18*s:.1f},{by - 64*s:.1f} Z M{sx + 48*s:.1f},{by - 28*s:.1f} L{sx + 26*s:.1f},{by - 78*s:.1f}" fill="none" stroke="{hx(acc_col)}" stroke-width="4.5" stroke-linejoin="round"/>')
        elif pr in ("coffee", "tea"):
            draw_held_coffee_cup(doc, sx, sy)
        elif pr == "umbrella":
            doc.add(f'<path d="M{sx - 72*s:.1f},{sy:.1f} C{sx - 48*s:.1f},{sy - 52*s:.1f} {sx + 48*s:.1f},{sy - 52*s:.1f} {sx + 72*s:.1f},{sy:.1f} Z" fill="{hx(acc_col)}" opacity="0.92"/>')
            doc.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx:.1f}" y2="{sy + 68*s:.1f}" stroke="{hx(fg_col)}" stroke-width="4"/>')


def composite_fallback_props(
    img: Image.Image,
    info: Dict[str, Any],
    ground: float,
    ref_x: float,
    orb_xy: Optional[Tuple[float, float]],
    orb_r: float,
    acc_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
    seed: int,
) -> Image.Image:
    """For the ~1,450 card_icons and ~500 Fluent Emoji outside NATIVE_SVG_PROPS,
    composite harmonized Canvas drawings cleanly over the rasterized SVG base."""
    pr = str(info.get("prop") or "none").lower()
    if pr in NATIVE_SVG_PROPS:
        return img
    c = G.Canvas(seed ^ 0xA55A)
    r = random.Random(seed ^ 0xA55A)
    anchors = [{"head": (ref_x, ground - 260.0), "hand_r": (ref_x + 40.0, ground - 160.0)},
               {"head": (ref_x + 80.0, ground - 260.0), "hand_l": (ref_x - 40.0, ground - 160.0)}]
    spots = G.stage_prop_positions(
        str(info.get("frame") or "mid"), anchors, ground,
        int(info.get("count", 1) or 1), int(info.get("n", 0) or 0), r, orb_xy, orb_r,
    )
    for sx, sy, sz in spots:
        G.draw_icon_harmonised(
            c, pr, sx, sy, sz,
            tint_fn=lambda col: mix(col, acc_col, 0.35),
            glow_col=glow_col,
        )
    return c.composite_onto(img)


# ---------------------------------------------------------------------------
# Vector Hands Close-up (honours frame='hands')
# ---------------------------------------------------------------------------
def draw_vector_hands_closeup(
    doc: SVGDoc,
    style: str,
    sleeve_l: Tuple[int, int, int],
    sleeve_r: Tuple[int, int, int],
    acc_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
    skin_top: Tuple[int, int, int],
    skin_bot: Tuple[int, int, int],
    prop: str = "none",
) -> None:
    cy = H * 0.56
    doc.glow(W * 0.5, cy, 280, glow_col, 0.55)
    if style == "scifi":
        doc.add(f'<circle cx="960" cy="{cy:.1f}" r="122" fill="none" stroke="{hx(glow_col)}" stroke-width="3" opacity="0.72"/>')
        doc.add(f'<circle cx="960" cy="{cy:.1f}" r="146" fill="none" stroke="{hx(acc_col)}" stroke-width="1.5" stroke-dasharray="14 10" opacity="0.55"/>')

    # Styled left & right sleeves entering softly from edges
    sl = hx(sleeve_l)
    sr = hx(sleeve_r)
    if style == "ancient":
        doc.add(f'<path d="M-20,{cy - 125:.1f} C380,{cy - 90:.1f} 640,{cy - 70:.1f} 750,{cy - 58:.1f} L728,{cy + 165:.1f} C520,{cy + 210:.1f} 220,{cy + 250:.1f} -20,{cy + 265:.1f} Z" fill="{sl}"/>')
        doc.add(f'<line x1="744" y1="{cy - 58:.1f}" x2="722" y2="{cy + 165:.1f}" stroke="{hx(acc_col)}" stroke-width="10"/>')
        doc.add(f'<path d="M{W + 20},{cy - 125:.1f} C1540,{cy - 90:.1f} 1280,{cy - 70:.1f} 1170,{cy - 58:.1f} L1192,{cy + 165:.1f} C1400,{cy + 210:.1f} 1700,{cy + 250:.1f} {W + 20},{cy + 265:.1f} Z" fill="{sr}"/>')
        doc.add(f'<line x1="1176" y1="{cy - 58:.1f}" x2="1198" y2="{cy + 165:.1f}" stroke="{hx(acc_col)}" stroke-width="10"/>')
    else:
        sl_g = doc.lin_grad([(0.0, mix(sleeve_l, (255, 255, 255), 0.14), 1.0), (1.0, mix(sleeve_l, (10, 12, 22), 0.22), 1.0)])
        sr_g = doc.lin_grad([(0.0, mix(sleeve_r, (255, 255, 255), 0.14), 1.0), (1.0, mix(sleeve_r, (10, 12, 22), 0.22), 1.0)])
        doc.add(f'<path d="M-20,{cy - 92:.1f} L765,{cy - 48:.1f} L765,{cy + 66:.1f} L-20,{cy + 115:.1f} Z" fill="{sl_g}" stroke="{hx(mix(sleeve_l, glow_col, 0.35))}" stroke-width="2"/>')
        doc.add(f'<path d="M{W + 20},{cy - 92:.1f} L1155,{cy - 48:.1f} L1155,{cy + 66:.1f} L{W + 20},{cy + 115:.1f} Z" fill="{sr_g}" stroke="{hx(mix(sleeve_r, glow_col, 0.35))}" stroke-width="2"/>')
        if style == "scifi":
            doc.add(f'<line x1="762" y1="{cy - 48:.1f}" x2="762" y2="{cy + 66:.1f}" stroke="{hx(glow_col)}" stroke-width="5"/>')
            doc.add(f'<line x1="1158" y1="{cy - 48:.1f}" x2="1158" y2="{cy + 66:.1f}" stroke="{hx(acc_col)}" stroke-width="5"/>')

    sk = doc.lin_grad([(0.0, skin_top, 1.0), (1.0, skin_bot, 1.0)])
    edge = hx(mix(skin_bot, (70, 48, 48), 0.42))
    # Palms & overlapping interlaced fingers
    doc.add(f'<ellipse cx="848" cy="{cy + 6:.1f}" rx="116" ry="54" fill="{sk}" stroke="{edge}" stroke-width="2.2"/>')
    doc.add(f'<ellipse cx="1072" cy="{cy + 6:.1f}" rx="116" ry="54" fill="{sk}" stroke="{edge}" stroke-width="2.2"/>')
    for dy in (-22, -6, 10, 26):
        doc.add(f'<rect x="888" y="{cy + dy - 10:.1f}" width="144" height="20" rx="10" fill="{sk}" stroke="{edge}" stroke-width="1.8"/>')

    if prop == "thread" or style == "ancient":
        doc.add(f'<path d="M745,{cy + 42:.1f} Q860,{cy + 94:.1f} 960,{cy + 68:.1f} Q1060,{cy + 94:.1f} 1175,{cy + 42:.1f}" fill="none" stroke="#e64b58" stroke-width="4.5" stroke-linecap="round"/>')
    if style == "cute" or prop == "hearts":
        hx_c, hy_c = 960.0, cy - 110.0
        doc.add(f'<path d="M{hx_c:.1f},{hy_c + 42:.1f} C{hx_c - 64:.1f},{hy_c + 6:.1f} {hx_c - 60:.1f},{hy_c - 44:.1f} {hx_c:.1f},{hy_c - 14:.1f} C{hx_c + 60:.1f},{hy_c - 44:.1f} {hx_c + 64:.1f},{hy_c + 6:.1f} {hx_c:.1f},{hy_c + 42:.1f} Z" fill="{hx(acc_col)}" opacity="0.92"/>')


# ---------------------------------------------------------------------------
# Subtle Vignette + Style Frame + Special Framing Post-Process
# ---------------------------------------------------------------------------
def finish_svg_card(
    doc: SVGDoc,
    info: Dict[str, Any],
    base_style: str,
    ground_col: Tuple[int, int, int],
    border_col: Tuple[int, int, int],
    wall_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
    acc_col: Tuple[int, int, int],
    ref_x: float,
    ground: float,
    orb_xy: Optional[Tuple[float, float]],
    orb_r: float,
    seed: int,
    has_seal: bool = False,
) -> Image.Image:
    # Subtle soft bottom veil for subtitle legibility
    veil_grad = doc.lin_grad([
        (0.0, ground_col, 0.0),
        (0.75, ground_col, 0.0),
        (1.0, ground_col, 0.24),
    ])
    doc.add(f'<rect width="{W}" height="{H}" fill="{veil_grad}"/>')

    # Clean vector border
    doc.add(f'<rect x="28" y="28" width="{W - 56}" height="{H - 56}" fill="none" stroke="{hx(border_col)}" stroke-width="1.5" opacity="0.44"/>')
    if base_style == "ancient":
        doc.add(f'<rect x="36" y="36" width="{W - 72}" height="{H - 72}" fill="none" stroke="{hx(border_col)}" stroke-width="0.9" opacity="0.30"/>')
    if has_seal:
        doc.add(
            '<g transform="translate(60,60)" opacity="0.82">'
            '<rect width="38" height="58" rx="4" fill="#b3382e"/>'
            '<rect x="4" y="4" width="30" height="50" rx="2" fill="none" stroke="#f7e3d4" stroke-width="1.2" opacity="0.8"/>'
            '<path d="M12,15 H26 M19,11 V28 M11,22 H27 M12,35 H26 M19,32 V47 M11,42 H27" stroke="#f7e3d4" stroke-width="1.8" stroke-linecap="round"/>'
            '</g>'
        )

    img = doc.render_rgb()

    # Composite any rare non-native card_icons/emoji seamlessly
    img = composite_fallback_props(img, info, ground, ref_x, orb_xy, orb_r, acc_col, glow_col, seed)

    # Apply special shots (split, window, photo, globe, memory, tilt)
    frame = str(info.get("frame") or "mid").lower()
    if frame in ("split", "window", "photo", "globe", "memory", "tilt"):
        img = G.apply_special_framing(
            img, frame, border_col, wall_col, glow_col,
            str(info.get("weather") or "clear"), seed, style=base_style,
        )
    return img


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
def draw(spec: str, world: Optional[Dict[str, Any]] = None, seed: int = 0, variant: str = "svg_modern",
         look: int = 0) -> Image.Image:
    if variant not in SVG_VARIANTS:
        raise KeyError(variant)
    if variant == "svg_modern":
        from . import card_gemini_svg_modern
        return card_gemini_svg_modern.draw(spec, world, seed, look=look)
    if variant == "svg_ancient":
        from . import card_gemini_svg_ancient
        return card_gemini_svg_ancient.draw(spec, world, seed, look=look)
    if variant == "svg_cute":
        from . import card_gemini_svg_cute
        return card_gemini_svg_cute.draw(spec, world, seed, look=look)
    from . import card_gemini_svg_scifi
    return card_gemini_svg_scifi.draw(spec, world, seed, look=look)
