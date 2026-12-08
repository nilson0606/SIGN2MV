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
    "notes", "plane", "kite", "clover", "frames", "dots", "ask", "call",
    "thought", "dream", "hourglass", "calendar", "suitcase", "phone", "key",
    "wine", "diary", "footprints", "door", "rays", "cat",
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
        for _ in range(36):
            sx = r.uniform(0, W)
            sy = r.uniform(0, H * 0.92)
            sr = r.uniform(4.2, 9.2)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#ffffff" opacity="{r.uniform(0.14, 0.30):.2f}"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr*0.48:.1f}" fill="#ffffff" opacity="{r.uniform(0.32, 0.58):.2f}"/>')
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
def draw_held_coffee_cup(doc: SVGDoc, hx_c: float, hy_c: float, steam_col: str = "#fff3de", scale: float = 1.0) -> None:
    """Crisp takeaway coffee cup with sleeve, lid, and steam wisps held naturally in hand."""
    s = scale
    doc.add(f'<polygon points="{hx_c - 10*s:.1f},{hy_c:.1f} {hx_c + 10*s:.1f},{hy_c:.1f} {hx_c + 7.5*s:.1f},{hy_c + 22*s:.1f} {hx_c - 7.5*s:.1f},{hy_c + 22*s:.1f}" fill="#fff8ef"/>')
    doc.add(f'<polygon points="{hx_c - 9*s:.1f},{hy_c + 6*s:.1f} {hx_c + 9*s:.1f},{hy_c + 6*s:.1f} {hx_c + 8*s:.1f},{hy_c + 16*s:.1f} {hx_c - 8*s:.1f},{hy_c + 16*s:.1f}" fill="#b8845c"/>')
    doc.add(f'<rect x="{hx_c - 11*s:.1f}" y="{hy_c - 4*s:.1f}" width="{22*s:.1f}" height="{4.5*s:.1f}" rx="{2*s:.1f}" fill="#e6dcd2"/>')
    doc.add(f'<path d="M{hx_c - 2*s:.1f},{hy_c - 7*s:.1f} Q{hx_c - 7*s:.1f},{hy_c - 16*s:.1f} {hx_c - 1*s:.1f},{hy_c - 24*s:.1f}" fill="none" stroke="{steam_col}" stroke-width="{1.6*s:.1f}" opacity="0.65" stroke-linecap="round"/>')
    doc.add(f'<path d="M{hx_c + 4*s:.1f},{hy_c - 7*s:.1f} Q{hx_c + 8*s:.1f},{hy_c - 16*s:.1f} {hx_c + 3*s:.1f},{hy_c - 25*s:.1f}" fill="none" stroke="{steam_col}" stroke-width="{1.5*s:.1f}" opacity="0.55" stroke-linecap="round"/>')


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
        flock = (
            (590, 252, 1.12), (655, 224, 0.92), (722, 246, 0.78),
            (788, 212, 0.64), (1180, 242, 0.96), (1252, 218, 0.80),
            (1324, 248, 0.65), (1385, 225, 0.54),
        )
        n_b = max(4, min(len(flock), count + 4))
        for bx, by, sc in flock[:n_b]:
            doc.add(f'<path d="M{bx - 21*sc:.1f},{by + 5*sc:.1f} Q{bx - 10*sc:.1f},{by - 11*sc:.1f} {bx:.1f},{by:.1f} Q{bx + 10*sc:.1f},{by - 11*sc:.1f} {bx + 21*sc:.1f},{by + 5*sc:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="{2.6*sc:.1f}" stroke-linecap="round" opacity="0.88"/>')
        return
    if pr == "rays":
        # Volumetric sunlit diagonal rays streaming softly from upper corner
        x_orig = 220.0 if (orb_xy is None or orb_xy[0] < 960) else 1680.0
        dir_x = 1.0 if x_orig < 960 else -1.0
        for idx, (off, w_top, w_bot, op) in enumerate(((-80, 95, 260, 0.14), (70, 140, 380, 0.17), (260, 110, 310, 0.12))):
            rx0 = x_orig + off * dir_x
            rx1 = rx0 + dir_x * (460 + idx * 90)
            rg = doc.lin_grad([(0.0, glow_col, op), (0.65, glow_col, op * 0.45), (1.0, glow_col, 0.0)], 0.0, 0.0, 0.25 * dir_x + 0.5, 1.0)
            doc.add(f'<polygon points="{rx0:.1f},0 {rx0 + w_top:.1f},0 {rx1 + w_bot:.1f},{ground + 90:.1f} {rx1:.1f},{ground + 90:.1f}" fill="{rg}"/>')
        return
    if pr == "stars":
        for k in range(max(18, count * 7)):
            sx, sy = r.uniform(60, W - 60), r.uniform(45, ground * 0.58)
            sr = r.uniform(1.4, 3.4) if k % 4 else r.uniform(4.2, 6.8)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#fffbe6" opacity="{r.uniform(0.45, 0.95):.2f}"/>')
            if k % 5 == 0:
                doc.glow(sx, sy, sr * 5.0, glow_col, 0.38)
                doc.add(f'<path d="M{sx - sr*2.6:.1f},{sy:.1f} H{sx + sr*2.6:.1f} M{sx:.1f},{sy - sr*2.6:.1f} V{sy + sr*2.6:.1f}" stroke="#fffbe6" stroke-width="1.3" opacity="0.82"/>')
        return
    if pr == "shooting":
        for k in range(max(1, min(3, count))):
            sx = 420 + k * 420 + (n_var % 3) * 70
            sy = 150 + k * 75
            grad = doc.lin_grad([(0.0, (255, 252, 224), 0.95), (1.0, glow_col, 0.0)], 0.0, 0.0, 1.0, 1.0)
            doc.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx + 230:.1f}" y2="{sy - 92:.1f}" stroke="{grad}" stroke-width="4.0" stroke-linecap="round"/>')
            doc.glow(sx, sy, 22, glow_col, 0.90)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="5.0" fill="#ffffff"/>')
        return
    if pr == "bigmoon":
        mx = 420 if ref_x > 960 else 1500
        doc.glow(mx, 235, 250, glow_col, 0.76)
        doc.add(f'<circle cx="{mx}" cy="235" r="110" fill="#fff7dc" opacity="0.96"/>')
        doc.add(f'<circle cx="{mx - 34}" cy="210" r="18" fill="#efe1b8" opacity="0.45"/>')
        doc.add(f'<circle cx="{mx + 28}" cy="256" r="24" fill="#efe1b8" opacity="0.38"/>')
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
        col_b = (255, 224, 234) if pr == "petals" else mix(glow_col, (238, 182, 92), 0.55)
        for k in range(36):
            px, py = r.uniform(40, W - 40), r.uniform(60, ground - 15)
            ang = r.uniform(0, 180)
            cc = col_a if k % 3 else col_b
            doc.add(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="9.0" ry="4.4" transform="rotate({ang:.1f} {px:.1f} {py:.1f})" fill="{hx(cc)}" opacity="{r.uniform(0.55, 0.92):.2f}"/>')
        return
    if pr == "fireflies":
        for _ in range(max(20, count * 8)):
            fx, fy = r.uniform(80, W - 80), r.uniform(ground - 330, ground + 45)
            doc.glow(fx, fy, r.uniform(18, 32), (242, 255, 150), 0.74)
            doc.add(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="3.4" fill="#ffffd6"/>')
        return
    if pr == "fireworks":
        for idx in range(max(1, min(3, count))):
            fx = 440 + idx * 520 + (n_var % 2) * 90
            fy = 210 + (idx % 2) * 70
            fc = acc_col if idx % 2 == 0 else glow_col
            doc.glow(fx, fy, 118, fc, 0.48)
            for a in range(0, 360, 20):
                rad = math.radians(a)
                r_in = 16 if a % 40 == 0 else 28
                r_out = 92 if a % 40 == 0 else 66
                doc.add(f'<line x1="{fx + math.cos(rad)*r_in:.1f}" y1="{fy + math.sin(rad)*r_in:.1f}" x2="{fx + math.cos(rad)*r_out:.1f}" y2="{fy + math.sin(rad)*r_out:.1f}" stroke="{hx(fc)}" stroke-width="2.4" stroke-linecap="round" opacity="0.88"/>')
                doc.add(f'<circle cx="{fx + math.cos(rad)*r_out:.1f}" cy="{fy + math.sin(rad)*r_out:.1f}" r="2.8" fill="#fffdf0" opacity="0.9"/>')
        return
    if pr == "bubbles":
        for _ in range(22):
            bx, by, br = r.uniform(120, W - 120), r.uniform(140, ground - 40), r.uniform(12, 36)
            doc.add(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" fill="{hx(glow_col)}" fill-opacity="0.15" stroke="#ffffff" stroke-width="1.6" opacity="0.68"/>')
            doc.add(f'<circle cx="{bx - br*0.32:.1f}" cy="{by - br*0.32:.1f}" r="{br*0.21:.1f}" fill="#ffffff" opacity="0.76"/>')
        return
    if pr == "notes":
        # Flowing translucent staff ribbon + glowing musical notes around upper stage
        ny0 = 265.0
        doc.add(f'<path d="M260,{ny0 + 20:.1f} Q640,{ny0 - 45:.1f} 960,{ny0 + 10:.1f} T1660,{ny0 - 20:.1f}" fill="none" stroke="{hx(glow_col)}" stroke-width="2.2" opacity="0.38"/>')
        doc.add(f'<path d="M260,{ny0 + 38:.1f} Q640,{ny0 - 27:.1f} 960,{ny0 + 28:.1f} T1660,{ny0 - 2:.1f}" fill="none" stroke="{hx(acc_col)}" stroke-width="1.6" opacity="0.28"/>')
        note_spots = ((390, 255, 1.05), (560, 215, 0.85), (780, 240, 0.95), (1140, 225, 1.0), (1340, 258, 0.88), (1530, 210, 1.1))
        for idx_n, (nx, ny, ns) in enumerate(note_spots[: max(4, min(6, count + 3))]):
            ncol = glow_col if idx_n % 2 == 0 else acc_col
            doc.glow(nx, ny, 36 * ns, ncol, 0.42)
            doc.add(f'<ellipse cx="{nx:.1f}" cy="{ny:.1f}" rx="{11*ns:.1f}" ry="{7.5*ns:.1f}" transform="rotate(-22 {nx:.1f} {ny:.1f})" fill="{hx(ncol)}"/>')
            doc.add(f'<line x1="{nx + 9*ns:.1f}" y1="{ny:.1f}" x2="{nx + 9*ns:.1f}" y2="{ny - 34*ns:.1f}" stroke="{hx(ncol)}" stroke-width="{3.0*ns:.1f}" stroke-linecap="round"/>')
            if idx_n % 2 == 0:
                doc.add(f'<path d="M{nx + 9*ns:.1f},{ny - 34*ns:.1f} Q{nx + 24*ns:.1f},{ny - 28*ns:.1f} {nx + 20*ns:.1f},{ny - 14*ns:.1f}" fill="none" stroke="{hx(ncol)}" stroke-width="{3.2*ns:.1f}" stroke-linecap="round"/>')
            else:
                doc.add(f'<ellipse cx="{nx + 22*ns:.1f}" cy="{ny + 5*ns:.1f}" rx="{10*ns:.1f}" ry="{7*ns:.1f}" transform="rotate(-22 {nx + 22*ns:.1f} {ny + 5*ns:.1f})" fill="{hx(ncol)}"/>')
                doc.add(f'<line x1="{nx + 30*ns:.1f}" y1="{ny + 5*ns:.1f}" x2="{nx + 30*ns:.1f}" y2="{ny - 28*ns:.1f}" stroke="{hx(ncol)}" stroke-width="{3.0*ns:.1f}" stroke-linecap="round"/>')
                doc.add(f'<line x1="{nx + 9*ns:.1f}" y1="{ny - 34*ns:.1f}" x2="{nx + 30*ns:.1f}" y2="{ny - 28*ns:.1f}" stroke="{hx(ncol)}" stroke-width="{4.5*ns:.1f}" stroke-linecap="round"/>')
        return
    if pr == "frames":
        # Hanging Polaroid memory string across upper scene with wooden pegs
        doc.add(f'<path d="M160,115 Q960,215 1760,115" fill="none" stroke="{hx(fg_col)}" stroke-width="3.2" opacity="0.72"/>')
        for idx_f, (fx, fy, ang, fc) in enumerate(((470, 215, -7, acc_col), (960, 245, 4, glow_col), (1450, 215, -5, mix(acc_col, glow_col, 0.5)))):
            doc.add(f'<g transform="translate({fx},{fy}) rotate({ang})">')
            doc.add('<rect x="-56" y="-44" width="112" height="128" rx="6" fill="#fcf9f2" stroke="#d8d0c4" stroke-width="2"/>')
            doc.add(f'<rect x="-44" y="-32" width="88" height="72" rx="2" fill="{hx(fc)}" opacity="0.82"/>')
            doc.add('<circle cx="0" cy="-2" r="14" fill="#fffaf0" opacity="0.75"/>')
            doc.add('<rect x="-6" y="-54" width="12" height="18" rx="2" fill="#b8845c"/>')
            doc.add('</g>')
        return
    if pr == "footprints":
        # Soft glowing footprints leading across foreground ground
        for k in range(7):
            fx = 360 + k * 145
            fy = ground + 26 + (16 if k % 2 == 0 else -10)
            doc.add(f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="18" ry="8.5" transform="rotate(-10 {fx:.1f} {fy:.1f})" fill="{hx(glow_col)}" opacity="{0.28 + k * 0.06:.2f}"/>')
            doc.add(f'<ellipse cx="{fx - 22:.1f}" cy="{fy + 3:.1f}" rx="8" ry="6.5" transform="rotate(-10 {fx - 22:.1f} {fy + 3:.1f})" fill="{hx(glow_col)}" opacity="{0.25 + k * 0.06:.2f}"/>')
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
        for _ in range(14):
            tx, ty = r.uniform(220, W - 220), r.uniform(160, ground - 100)
            doc.add(f'<path d="M{tx:.1f},{ty - 14:.1f} Q{tx - 10:.1f},{ty + 4:.1f} {tx:.1f},{ty + 12:.1f} Q{tx + 10:.1f},{ty + 4:.1f} {tx:.1f},{ty - 14:.1f} Z" fill="#b8e4ff" opacity="0.74"/>')
        return

    # Focal emblem / object props positioned via G.stage_prop_positions
    anchors = [{"head": (ref_x, ground - 260.0), "hand_r": (ref_x + 40.0, ground - 160.0)},
               {"head": (ref_x + 80.0, ground - 260.0), "hand_l": (ref_x - 40.0, ground - 160.0)}]
    if frame == "still":
        spots = [(960.0, 625.0, 390.0)]
    else:
        spots = G.stage_prop_positions(frame, anchors, ground, count, n_var, r, orb_xy, orb_r)
    for idx_sp, (sx, sy, sz) in enumerate(spots):
        s = sz / 145.0
        if pr == "hearts":
            doc.glow(sx, sy, 58 * s, acc_col, 0.42)
            hg = doc.lin_grad([(0.0, mix(acc_col, (255, 225, 232), 0.35), 0.96), (1.0, acc_col, 0.94)])
            doc.add(f'<path d="M{sx:.1f},{sy + 34*s:.1f} C{sx - 54*s:.1f},{sy + 4*s:.1f} {sx - 50*s:.1f},{sy - 38*s:.1f} {sx:.1f},{sy - 13*s:.1f} C{sx + 50*s:.1f},{sy - 38*s:.1f} {sx + 54*s:.1f},{sy + 4*s:.1f} {sx:.1f},{sy + 34*s:.1f} Z" fill="{hg}"/>')
            doc.add(f'<ellipse cx="{sx - 16*s:.1f}" cy="{sy - 14*s:.1f}" rx="{7*s:.1f}" ry="{4*s:.1f}" transform="rotate(-30 {sx - 16*s:.1f} {sy - 14*s:.1f})" fill="#ffffff" opacity="0.65"/>')
            for dx_h, dy_h, hs in ((-46, -28, 0.38), (44, -34, 0.32)):
                doc.add(f'<path d="M{sx + dx_h*s:.1f},{sy + (dy_h + 26)*s:.1f} C{sx + (dx_h - 38*hs)*s:.1f},{sy + dy_h*s:.1f} {sx + (dx_h - 34*hs)*s:.1f},{sy + (dy_h - 28*hs)*s:.1f} {sx + dx_h*s:.1f},{sy + (dy_h - 8*hs)*s:.1f} C{sx + (dx_h + 34*hs)*s:.1f},{sy + (dy_h - 28*hs)*s:.1f} {sx + (dx_h + 38*hs)*s:.1f},{sy + dy_h*s:.1f} {sx + dx_h*s:.1f},{sy + (dy_h + 26)*s:.1f} Z" fill="{hx(glow_col)}" opacity="0.78"/>')
        elif pr == "lantern":
            for dx_l, dy_l, ls, op_l in ((0, 0, 1.0, 0.96), (-68, -42, 0.62, 0.78), (74, -54, 0.54, 0.72)):
                lx, ly, sc_l = sx + dx_l * s, sy + dy_l * s, s * ls
                doc.glow(lx, ly, 68 * sc_l, glow_col, 0.72 * op_l)
                doc.add(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{22*sc_l:.1f}" ry="{28*sc_l:.1f}" fill="{hx(acc_col)}" stroke="{hx(fg_col)}" stroke-width="1.8" opacity="{op_l:.2f}"/>')
                doc.add(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{11*sc_l:.1f}" ry="{18*sc_l:.1f}" fill="#fff3bd" opacity="{op_l:.2f}"/>')
                doc.add(f'<line x1="{lx:.1f}" y1="{ly + 28*sc_l:.1f}" x2="{lx:.1f}" y2="{ly + 52*sc_l:.1f}" stroke="{hx(glow_col)}" stroke-width="{2.2*ls:.1f}" opacity="{op_l:.2f}"/>')
        elif pr in ("butterfly", "butterflies"):
            for dx_b, dy_b, bs in ((0, 0, 1.0), (-48, -32, 0.62)):
                bx, by, sc_b = sx + dx_b * s, sy + dy_b * s, s * bs
                bcol = hx(acc_col)
                doc.add(f'<path d="M{bx:.1f},{by:.1f} C{bx - 34*sc_b:.1f},{by - 34*sc_b:.1f} {bx - 44*sc_b:.1f},{by + 6*sc_b:.1f} {bx:.1f},{by + 8*sc_b:.1f} C{bx + 44*sc_b:.1f},{by + 6*sc_b:.1f} {bx + 34*sc_b:.1f},{by - 34*sc_b:.1f} {bx:.1f},{by:.1f} Z" fill="{bcol}" opacity="0.88"/>')
                doc.add(f'<path d="M{bx:.1f},{by + 6*sc_b:.1f} C{bx - 26*sc_b:.1f},{by + 6*sc_b:.1f} {bx - 24*sc_b:.1f},{by + 32*sc_b:.1f} {bx:.1f},{by + 18*sc_b:.1f} C{bx + 24*sc_b:.1f},{by + 32*sc_b:.1f} {bx + 26*sc_b:.1f},{by + 6*sc_b:.1f} {bx:.1f},{by + 6*sc_b:.1f} Z" fill="{hx(glow_col)}" opacity="0.82"/>')
                doc.add(f'<line x1="{bx:.1f}" y1="{by - 6*sc_b:.1f}" x2="{bx:.1f}" y2="{by + 18*sc_b:.1f}" stroke="{hx(fg_col)}" stroke-width="{2.2*sc_b:.1f}" stroke-linecap="round"/>')
        elif pr == "balloons":
            for dx, dy, bc in ((-34, 8, acc_col), (0, -24, glow_col), (32, 4, mix(acc_col, (140, 198, 252), 0.5)), (-14, -48, mix(glow_col, (255, 194, 214), 0.5))):
                bx, by = sx + dx * s, sy + dy * s
                bg = doc.rad_grad([(0.0, mix(bc, (255, 255, 255), 0.55), 0.96), (0.7, bc, 0.95), (1.0, mix(bc, fg_col, 0.3), 0.94)], 0.35, 0.30, 0.72)
                doc.add(f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{20*s:.1f}" ry="{26*s:.1f}" fill="{bg}"/>')
                doc.add(f'<circle cx="{bx - 6*s:.1f}" cy="{by - 8*s:.1f}" r="{4.5*s:.1f}" fill="#ffffff" opacity="0.72"/>')
                doc.add(f'<path d="M{bx:.1f},{by + 26*s:.1f} Q{bx - 5*s:.1f},{by + 54*s:.1f} {sx:.1f},{sy + 82*s:.1f}" fill="none" stroke="#ffffff" stroke-width="1.6" opacity="0.78"/>')
        elif pr == "letter":
            doc.glow(sx, sy, 52 * s, glow_col, 0.32)
            doc.add(f'<rect x="{sx - 44*s:.1f}" y="{sy - 34*s:.1f}" width="{56*s:.1f}" height="{40*s:.1f}" rx="3" transform="rotate(-9 {sx:.1f} {sy:.1f})" fill="#fdf8ec" stroke="{hx(fg_col)}" stroke-width="1.4" opacity="0.88"/>')
            doc.add(f'<rect x="{sx - 36*s:.1f}" y="{sy - 22*s:.1f}" width="{72*s:.1f}" height="{46*s:.1f}" rx="4" fill="#fffaf0" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<path d="M{sx - 36*s:.1f},{sy - 22*s:.1f} L{sx:.1f},{sy + 7*s:.1f} L{sx + 36*s:.1f},{sy - 22*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 5*s:.1f}" r="{6.2*s:.1f}" fill="{hx(acc_col)}"/>')
        elif pr in ("rose", "flower"):
            doc.add(f'<line x1="{sx:.1f}" y1="{sy + 8*s:.1f}" x2="{sx:.1f}" y2="{sy + 56*s:.1f}" stroke="#4e8260" stroke-width="{3.4*s:.1f}" stroke-linecap="round"/>')
            doc.add(f'<ellipse cx="{sx + 11*s:.1f}" cy="{sy + 34*s:.1f}" rx="{12*s:.1f}" ry="{5.5*s:.1f}" transform="rotate(-25 {sx + 11*s:.1f} {sy + 34*s:.1f})" fill="#55946b"/>')
            doc.add(f'<ellipse cx="{sx - 10*s:.1f}" cy="{sy + 42*s:.1f}" rx="{10*s:.1f}" ry="{4.5*s:.1f}" transform="rotate(25 {sx - 10*s:.1f} {sy + 42*s:.1f})" fill="#48845d"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{19*s:.1f}" fill="{hx(acc_col)}"/>')
            doc.add(f'<path d="M{sx - 10*s:.1f},{sy - 2*s:.1f} Q{sx:.1f},{sy - 13*s:.1f} {sx + 10*s:.1f},{sy + 2*s:.1f}" fill="none" stroke="#fff0f2" stroke-width="2.0" opacity="0.85"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{5*s:.1f}" fill="{hx(glow_col)}" opacity="0.9"/>')
        elif pr == "clover":
            doc.add(f'<path d="M{sx:.1f},{sy + 6*s:.1f} Q{sx + 8*s:.1f},{sy + 36*s:.1f} {sx - 4*s:.1f},{sy + 62*s:.1f}" fill="none" stroke="#4f8e5d" stroke-width="{3.4*s:.1f}" stroke-linecap="round"/>')
            for ang_c in (45, 135, 225, 315):
                rc = math.radians(ang_c)
                lx, ly = sx + math.cos(rc) * 18 * s, sy + math.sin(rc) * 18 * s
                doc.add(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="{14*s:.1f}" fill="#68b678" stroke="#407a4e" stroke-width="1.4"/>')
            doc.add(f'<circle cx="{sx - 8*s:.1f}" cy="{sy - 12*s:.1f}" r="{3.2*s:.1f}" fill="#ffffff" opacity="0.72"/>')
        elif pr == "plane":
            doc.add(f'<path d="M{sx - 115*s:.1f},{sy + 42*s:.1f} Q{sx - 55*s:.1f},{sy + 38*s:.1f} {sx - 18*s:.1f},{sy + 14*s:.1f}" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-dasharray="8 8" opacity="0.72"/>')
            doc.add(f'<polygon points="{sx - 34*s:.1f},{sy + 4*s:.1f} {sx + 48*s:.1f},{sy - 22*s:.1f} {sx - 4*s:.1f},{sy + 24*s:.1f}" fill="#fffdf6" stroke="{hx(fg_col)}" stroke-width="1.6"/>')
            doc.add(f'<polygon points="{sx - 4*s:.1f},{sy + 24*s:.1f} {sx + 48*s:.1f},{sy - 22*s:.1f} {sx + 10*s:.1f},{sy + 38*s:.1f}" fill="#dce6f4" stroke="{hx(fg_col)}" stroke-width="1.6"/>')
        elif pr == "kite":
            doc.add(f'<path d="M{sx:.1f},{sy + 32*s:.1f} Q{sx - 18*s:.1f},{sy + 72*s:.1f} {sx - 6*s:.1f},{sy + 108*s:.1f}" fill="none" stroke="#fff8ee" stroke-width="2.0" opacity="0.78"/>')
            doc.add(f'<polygon points="{sx:.1f},{sy - 36*s:.1f} {sx + 28*s:.1f},{sy:.1f} {sx:.1f},{sy + 36*s:.1f} {sx - 28*s:.1f},{sy:.1f}" fill="{hx(acc_col)}" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<polygon points="{sx:.1f},{sy - 36*s:.1f} {sx + 28*s:.1f},{sy:.1f} {sx:.1f},{sy:.1f}" fill="{hx(glow_col)}" opacity="0.75"/>')
            doc.add(f'<line x1="{sx - 28*s:.1f}" y1="{sy:.1f}" x2="{sx + 28*s:.1f}" y2="{sy:.1f}" stroke="{hx(fg_col)}" stroke-width="1.6"/>')
            doc.add(f'<line x1="{sx:.1f}" y1="{sy - 36*s:.1f}" x2="{sx:.1f}" y2="{sy + 36*s:.1f}" stroke="{hx(fg_col)}" stroke-width="1.6"/>')
        elif pr == "ring":
            doc.glow(sx, sy, 52 * s, glow_col, 0.58)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 6*s:.1f}" r="{22*s:.1f}" fill="none" stroke="#f7d57e" stroke-width="{5.5*s:.1f}"/>')
            doc.add(f'<polygon points="{sx - 9*s:.1f},{sy - 18*s:.1f} {sx:.1f},{sy - 30*s:.1f} {sx + 9*s:.1f},{sy - 18*s:.1f} {sx:.1f},{sy - 10*s:.1f}" fill="#e6f9ff"/>')
        elif pr == "crown":
            doc.glow(sx, sy, 54 * s, glow_col, 0.48)
            doc.add(f'<polygon points="{sx - 30*s:.1f},{sy + 16*s:.1f} {sx - 34*s:.1f},{sy - 14*s:.1f} {sx - 14*s:.1f},{sy + 2*s:.1f} {sx:.1f},{sy - 22*s:.1f} {sx + 14*s:.1f},{sy + 2*s:.1f} {sx + 34*s:.1f},{sy - 14*s:.1f} {sx + 30*s:.1f},{sy + 16*s:.1f}" fill="#f5c95d" stroke="{hx(fg_col)}" stroke-width="1.8"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 4*s:.1f}" r="{4*s:.1f}" fill="{hx(acc_col)}"/>')
        elif pr == "guitar":
            gg = doc.lin_grad([(0.0, (214, 134, 82), 1.0), (1.0, (142, 76, 44), 1.0)])
            doc.add(f'<ellipse cx="{sx - 8*s:.1f}" cy="{sy + 14*s:.1f}" rx="{24*s:.1f}" ry="{28*s:.1f}" fill="{gg}" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<ellipse cx="{sx - 2*s:.1f}" cy="{sy - 10*s:.1f}" rx="{17*s:.1f}" ry="{19*s:.1f}" fill="{gg}" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<circle cx="{sx - 5*s:.1f}" cy="{sy + 8*s:.1f}" r="{7.5*s:.1f}" fill="#3d2114" stroke="#f2d6a8" stroke-width="1.4"/>')
            doc.add(f'<rect x="{sx - 12*s:.1f}" y="{sy + 24*s:.1f}" width="{14*s:.1f}" height="{4.5*s:.1f}" rx="1.5" fill="#3d2114"/>')
            doc.add(f'<line x1="{sx - 1*s:.1f}" y1="{sy - 18*s:.1f}" x2="{sx + 26*s:.1f}" y2="{sy - 62*s:.1f}" stroke="#452718" stroke-width="{6.5*s:.1f}" stroke-linecap="round"/>')
            doc.add(f'<line x1="{sx - 5*s:.1f}" y1="{sy + 22*s:.1f}" x2="{sx + 24*s:.1f}" y2="{sy - 58*s:.1f}" stroke="#f5ebdc" stroke-width="1.2" opacity="0.8"/>')
        elif pr == "camera":
            doc.add(f'<rect x="{sx - 34*s:.1f}" y="{sy - 20*s:.1f}" width="{68*s:.1f}" height="{44*s:.1f}" rx="7" fill="#32384a" stroke="#e6e9f2" stroke-width="2"/>')
            doc.add(f'<rect x="{sx - 14*s:.1f}" y="{sy - 28*s:.1f}" width="{26*s:.1f}" height="{10*s:.1f}" rx="3" fill="#32384a"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 1*s:.1f}" r="{15*s:.1f}" fill="#1b202e" stroke="#a6b5cc" stroke-width="3"/>')
            doc.add(f'<circle cx="{sx - 4*s:.1f}" cy="{sy - 3*s:.1f}" r="{4.2*s:.1f}" fill="#ffffff" opacity="0.72"/>')
            doc.add(f'<circle cx="{sx + 22*s:.1f}" cy="{sy - 11*s:.1f}" r="{3.2*s:.1f}" fill="{hx(acc_col)}"/>')
        elif pr == "clock":
            doc.glow(sx, sy, 48 * s, glow_col, 0.32)
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{32*s:.1f}" fill="#fffaf0" stroke="{hx(fg_col)}" stroke-width="4"/>')
            for a_c in range(0, 360, 30):
                rc = math.radians(a_c)
                doc.add(f'<line x1="{sx + math.cos(rc)*24*s:.1f}" y1="{sy + math.sin(rc)*24*s:.1f}" x2="{sx + math.cos(rc)*28*s:.1f}" y2="{sy + math.sin(rc)*28*s:.1f}" stroke="{hx(fg_col)}" stroke-width="1.6"/>')
            doc.add(f'<path d="M{sx:.1f},{sy - 19*s:.1f} V{sy:.1f} L{sx + 14*s:.1f},{sy + 7*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="3.2" stroke-linecap="round"/>')
        elif pr == "candle":
            doc.add(f'<rect x="{sx - 13*s:.1f}" y="{sy - 8*s:.1f}" width="{26*s:.1f}" height="{48*s:.1f}" rx="3" fill="#fcf5e6" stroke="{hx(fg_col)}" stroke-width="1.2"/>')
            doc.glow(sx, sy - 20 * s, 48 * s, glow_col, 0.78)
            doc.add(f'<ellipse cx="{sx:.1f}" cy="{sy - 20*s:.1f}" rx="{6.5*s:.1f}" ry="{13*s:.1f}" fill="#ffe896"/>')
        elif pr == "wings":
            doc.glow(sx, sy, 74 * s, glow_col, 0.40)
            for sgn in (-1, 1):
                doc.add(f'<path d="M{sx:.1f},{sy + 8*s:.1f} C{sx + sgn*26*s:.1f},{sy - 46*s:.1f} {sx + sgn*86*s:.1f},{sy - 36*s:.1f} {sx + sgn*78*s:.1f},{sy + 6*s:.1f} C{sx + sgn*58*s:.1f},{sy + 14*s:.1f} {sx + sgn*26*s:.1f},{sy + 26*s:.1f} {sx:.1f},{sy + 14*s:.1f} Z" fill="#fffaf5" opacity="0.88"/>')
        elif pr == "thread":
            doc.add(f'<path d="M240,{ground - 70:.1f} C620,{ground - 120:.1f} 1300,{ground - 40:.1f} 1680,{ground - 85:.1f}" fill="none" stroke="#e64e5a" stroke-width="3.5" opacity="0.90"/>')
        elif pr == "paperboat":
            by = max(ground - 15.0, 790.0)
            doc.add(f'<polygon points="{sx - 36*s:.1f},{by:.1f} {sx + 36*s:.1f},{by:.1f} {sx + 23*s:.1f},{by + 15*s:.1f} {sx - 23*s:.1f},{by + 15*s:.1f}" fill="#fffaf0" stroke="{hx(fg_col)}" stroke-width="1.6"/>')
            doc.add(f'<polygon points="{sx - 18*s:.1f},{by:.1f} {sx:.1f},{by - 26*s:.1f} {sx + 18*s:.1f},{by:.1f}" fill="#f2ece0" stroke="{hx(fg_col)}" stroke-width="1.6"/>')
            doc.add(f'<ellipse cx="{sx:.1f}" cy="{by + 18*s:.1f}" rx="{44*s:.1f}" ry="{5*s:.1f}" fill="none" stroke="#ffffff" stroke-width="1.4" opacity="0.52"/>')
        elif pr == "cranes":
            for dx_c, dy_c, cs in ((0, 0, 1.0), (-42, -26, 0.72), (44, -18, 0.65)):
                cx_c, cy_c, sc_c = sx + dx_c * s, sy + dy_c * s, s * cs
                doc.add(f'<polygon points="{cx_c - 30*sc_c:.1f},{cy_c:.1f} {cx_c:.1f},{cy_c - 18*sc_c:.1f} {cx_c + 30*sc_c:.1f},{cy_c - 6*sc_c:.1f} {cx_c + 9*sc_c:.1f},{cy_c + 13*sc_c:.1f}" fill="#fff7e8" stroke="{hx(fg_col)}" stroke-width="1.2" opacity="0.94"/>')
        elif pr == "broken":
            doc.add(f'<path d="M{sx - 4*s:.1f},{sy - 12*s:.1f} C{sx - 40*s:.1f},{sy - 32*s:.1f} {sx - 46*s:.1f},{sy + 6*s:.1f} {sx - 4*s:.1f},{sy + 28*s:.1f} L{sx - 12*s:.1f},{sy + 6*s:.1f} Z" fill="{hx(acc_col)}" opacity="0.88"/>')
            doc.add(f'<path d="M{sx + 6*s:.1f},{sy - 10*s:.1f} C{sx + 42*s:.1f},{sy - 30*s:.1f} {sx + 48*s:.1f},{sy + 8*s:.1f} {sx + 6*s:.1f},{sy + 30*s:.1f} L{sx + 14*s:.1f},{sy + 8*s:.1f} Z" fill="{hx(acc_col)}" opacity="0.88"/>')
        elif pr == "dandelion":
            doc.add(f'<line x1="{sx:.1f}" y1="{sy + 48*s:.1f}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="{hx(fg_col)}" stroke-width="2.5"/>')
            doc.glow(sx, sy, 46 * s, (255, 252, 235), 0.74)
            for a in range(0, 360, 30):
                rad = math.radians(a)
                doc.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx + math.cos(rad)*22*s:.1f}" y2="{sy + math.sin(rad)*22*s:.1f}" stroke="#fffcf2" stroke-width="1.5"/>')
                doc.add(f'<circle cx="{sx + math.cos(rad)*22*s:.1f}" cy="{sy + math.sin(rad)*22*s:.1f}" r="2.3" fill="#ffffff"/>')
        elif pr == "bike":
            by = ground + 2
            for wx_b in (sx - 48 * s, sx + 48 * s):
                doc.add(f'<circle cx="{wx_b:.1f}" cy="{by - 28*s:.1f}" r="{26*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="4.2"/>')
                for sp_a in range(0, 180, 45):
                    sr = math.radians(sp_a)
                    doc.add(f'<line x1="{wx_b - math.cos(sr)*24*s:.1f}" y1="{by - 28*s - math.sin(sr)*24*s:.1f}" x2="{wx_b + math.cos(sr)*24*s:.1f}" y2="{by - 28*s + math.sin(sr)*24*s:.1f}" stroke="{hx(fg_col)}" stroke-width="1.4" opacity="0.65"/>')
            doc.add(f'<path d="M{sx - 48*s:.1f},{by - 28*s:.1f} L{sx - 6*s:.1f},{by - 28*s:.1f} L{sx + 28*s:.1f},{by - 64*s:.1f} L{sx - 18*s:.1f},{by - 64*s:.1f} Z M{sx + 48*s:.1f},{by - 28*s:.1f} L{sx + 26*s:.1f},{by - 78*s:.1f}" fill="none" stroke="{hx(acc_col)}" stroke-width="4.5" stroke-linejoin="round"/>')
            doc.add(f'<rect x="{sx + 24*s:.1f}" y="{by - 72*s:.1f}" width="{22*s:.1f}" height="{16*s:.1f}" rx="3" fill="#c9986b"/>')
        elif pr in ("coffee", "tea"):
            draw_held_coffee_cup(doc, sx, sy + (22.0 if frame == "still" else 0.0), scale=(3.4 if frame == "still" else 1.0))
        elif pr == "umbrella":
            doc.add(f'<path d="M{sx - 72*s:.1f},{sy:.1f} C{sx - 48*s:.1f},{sy - 52*s:.1f} {sx + 48*s:.1f},{sy - 52*s:.1f} {sx + 72*s:.1f},{sy:.1f} Z" fill="{hx(acc_col)}" opacity="0.92"/>')
            doc.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx:.1f}" y2="{sy + 68*s:.1f}" stroke="{hx(fg_col)}" stroke-width="4"/>')
        elif pr in ("dots", "ask", "call", "thought", "dream"):
            doc.glow(sx, sy, 56 * s, glow_col, 0.34)
            if pr in ("thought", "dream"):
                doc.add(f'<circle cx="{sx - 28*s:.1f}" cy="{sy + 38*s:.1f}" r="{7*s:.1f}" fill="#fffdf8" opacity="0.90"/>')
                doc.add(f'<circle cx="{sx - 40*s:.1f}" cy="{sy + 52*s:.1f}" r="{4.5*s:.1f}" fill="#fffdf8" opacity="0.82"/>')
                doc.add(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{48*s:.1f}" ry="{30*s:.1f}" fill="#fffdf8" opacity="0.92" stroke="{hx(fg_col)}" stroke-width="1.8"/>')
                doc.add(f'<circle cx="{sx - 24*s:.1f}" cy="{sy - 14*s:.1f}" r="{22*s:.1f}" fill="#fffdf8" opacity="0.92"/>')
                doc.add(f'<circle cx="{sx + 22*s:.1f}" cy="{sy - 12*s:.1f}" r="{20*s:.1f}" fill="#fffdf8" opacity="0.92"/>')
                if pr == "dream":
                    doc.add(f'<circle cx="{sx:.1f}" cy="{sy - 2*s:.1f}" r="{10*s:.1f}" fill="{hx(glow_col)}"/>')
                    doc.add(f'<circle cx="{sx + 5*s:.1f}" cy="{sy - 5*s:.1f}" r="{8*s:.1f}" fill="#fffdf8"/>')
                else:
                    for kx in (-16, 0, 16):
                        doc.add(f'<circle cx="{sx + kx*s:.1f}" cy="{sy:.1f}" r="{3.6*s:.1f}" fill="{hx(acc_col)}"/>')
            else:
                doc.add(f'<rect x="{sx - 46*s:.1f}" y="{sy - 28*s:.1f}" width="{92*s:.1f}" height="{56*s:.1f}" rx="{22*s:.1f}" fill="#fffdf8" opacity="0.92" stroke="{hx(fg_col)}" stroke-width="2"/>')
                doc.add(f'<polygon points="{sx - 18*s:.1f},{sy + 26*s:.1f} {sx + 2*s:.1f},{sy + 26*s:.1f} {sx - 16*s:.1f},{sy + 44*s:.1f}" fill="#fffdf8"/>')
                if pr == "dots":
                    for kx in (-18, 0, 18):
                        doc.add(f'<circle cx="{sx + kx*s:.1f}" cy="{sy:.1f}" r="{4.2*s:.1f}" fill="{hx(fg_col)}"/>')
                elif pr == "call":
                    doc.add(f'<rect x="{sx - 4*s:.1f}" y="{sy - 16*s:.1f}" width="{8*s:.1f}" height="{20*s:.1f}" rx="4" fill="{hx(acc_col)}"/>')
                    doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 12*s:.1f}" r="{4.2*s:.1f}" fill="{hx(acc_col)}"/>')
                else:  # ask
                    doc.add(f'<path d="M{sx - 8*s:.1f},{sy - 8*s:.1f} C{sx - 8*s:.1f},{sy - 20*s:.1f} {sx + 10*s:.1f},{sy - 20*s:.1f} {sx + 10*s:.1f},{sy - 8*s:.1f} C{sx + 10*s:.1f},{sy - 1*s:.1f} {sx:.1f},{sy + 2*s:.1f} {sx:.1f},{sy + 7*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="3.2" stroke-linecap="round"/>')
                    doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 15*s:.1f}" r="{3.2*s:.1f}" fill="{hx(fg_col)}"/>')
        elif pr == "hourglass":
            doc.glow(sx, sy, 46 * s, glow_col, 0.36)
            doc.add(f'<rect x="{sx - 24*s:.1f}" y="{sy - 34*s:.1f}" width="{48*s:.1f}" height="{6*s:.1f}" rx="2" fill="{hx(fg_col)}"/>')
            doc.add(f'<rect x="{sx - 24*s:.1f}" y="{sy + 28*s:.1f}" width="{48*s:.1f}" height="{6*s:.1f}" rx="2" fill="{hx(fg_col)}"/>')
            doc.add(f'<path d="M{sx - 18*s:.1f},{sy - 28*s:.1f} L{sx + 18*s:.1f},{sy - 28*s:.1f} L{sx + 4*s:.1f},{sy:.1f} L{sx + 18*s:.1f},{sy + 28*s:.1f} L{sx - 18*s:.1f},{sy + 28*s:.1f} L{sx - 4*s:.1f},{sy:.1f} Z" fill="#e8f5ff" fill-opacity="0.45" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<polygon points="{sx - 12*s:.1f},{sy + 26*s:.1f} {sx + 12*s:.1f},{sy + 26*s:.1f} {sx:.1f},{sy + 10*s:.1f}" fill="{hx(glow_col)}"/>')
        elif pr == "calendar":
            doc.add(f'<rect x="{sx - 30*s:.1f}" y="{sy - 26*s:.1f}" width="{60*s:.1f}" height="{56*s:.1f}" rx="6" fill="#fffaf2" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<rect x="{sx - 30*s:.1f}" y="{sy - 26*s:.1f}" width="{60*s:.1f}" height="{16*s:.1f}" rx="4" fill="{hx(acc_col)}"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{sy + 11*s:.1f}" r="{9*s:.1f}" fill="none" stroke="{hx(acc_col)}" stroke-width="2.5"/>')
        elif pr == "suitcase":
            doc.add(f'<path d="M{sx - 12*s:.1f},{sy - 24*s:.1f} V{sy - 34*s:.1f} H{sx + 12*s:.1f} V{sy - 24*s:.1f}" fill="none" stroke="{hx(fg_col)}" stroke-width="3.5"/>')
            doc.add(f'<rect x="{sx - 34*s:.1f}" y="{sy - 24*s:.1f}" width="{68*s:.1f}" height="{48*s:.1f}" rx="8" fill="#b47a52" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<line x1="{sx - 16*s:.1f}" y1="{sy - 24*s:.1f}" x2="{sx - 16*s:.1f}" y2="{sy + 24*s:.1f}" stroke="{hx(fg_col)}" stroke-width="3"/>')
            doc.add(f'<line x1="{sx + 16*s:.1f}" y1="{sy - 24*s:.1f}" x2="{sx + 16*s:.1f}" y2="{sy + 24*s:.1f}" stroke="{hx(fg_col)}" stroke-width="3"/>')
        elif pr == "phone":
            doc.glow(sx, sy, 48 * s, glow_col, 0.50)
            doc.add(f'<rect x="{sx - 18*s:.1f}" y="{sy - 32*s:.1f}" width="{36*s:.1f}" height="{64*s:.1f}" rx="6" fill="#1e2436" stroke="#c8d4e8" stroke-width="2"/>')
            doc.add(f'<rect x="{sx - 14*s:.1f}" y="{sy - 24*s:.1f}" width="{28*s:.1f}" height="{46*s:.1f}" rx="2" fill="{hx(glow_col)}" opacity="0.88"/>')
        elif pr == "key":
            doc.glow(sx, sy, 44 * s, glow_col, 0.45)
            doc.add(f'<circle cx="{sx - 16*s:.1f}" cy="{sy:.1f}" r="{13*s:.1f}" fill="none" stroke="#f5ce6b" stroke-width="{4.5*s:.1f}"/>')
            doc.add(f'<line x1="{sx - 3*s:.1f}" y1="{sy:.1f}" x2="{sx + 30*s:.1f}" y2="{sy:.1f}" stroke="#f5ce6b" stroke-width="{4.5*s:.1f}" stroke-linecap="round"/>')
            doc.add(f'<path d="M{sx + 18*s:.1f},{sy:.1f} V{sy + 11*s:.1f} M{sx + 27*s:.1f},{sy:.1f} V{sy + 11*s:.1f}" stroke="#f5ce6b" stroke-width="{3.8*s:.1f}" stroke-linecap="round"/>')
        elif pr == "wine":
            doc.add(f'<path d="M{sx - 18*s:.1f},{sy - 26*s:.1f} H{sx + 18*s:.1f} C{sx + 18*s:.1f},{sy + 2*s:.1f} {sx - 18*s:.1f},{sy + 2*s:.1f} {sx - 18*s:.1f},{sy - 26*s:.1f} Z" fill="#eef6ff" fill-opacity="0.45" stroke="#ffffff" stroke-width="1.8"/>')
            doc.add(f'<path d="M{sx - 14*s:.1f},{sy - 10*s:.1f} H{sx + 14*s:.1f} C{sx + 14*s:.1f},{sy + 1*s:.1f} {sx - 14*s:.1f},{sy + 1*s:.1f} {sx - 14*s:.1f},{sy - 10*s:.1f} Z" fill="{hx(acc_col)}" opacity="0.86"/>')
            doc.add(f'<line x1="{sx:.1f}" y1="{sy + 2*s:.1f}" x2="{sx:.1f}" y2="{sy + 30*s:.1f}" stroke="#ffffff" stroke-width="2.6"/>')
            doc.add(f'<line x1="{sx - 14*s:.1f}" y1="{sy + 30*s:.1f}" x2="{sx + 14*s:.1f}" y2="{sy + 30*s:.1f}" stroke="#ffffff" stroke-width="3.0" stroke-linecap="round"/>')
        elif pr == "diary":
            doc.add(f'<rect x="{sx - 28*s:.1f}" y="{sy - 32*s:.1f}" width="{56*s:.1f}" height="{64*s:.1f}" rx="5" fill="{hx(acc_col)}" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<rect x="{sx - 28*s:.1f}" y="{sy - 32*s:.1f}" width="{10*s:.1f}" height="{64*s:.1f}" rx="2" fill="{hx(fg_col)}"/>')
            doc.add(f'<rect x="{sx - 10*s:.1f}" y="{sy - 14*s:.1f}" width="{28*s:.1f}" height="{16*s:.1f}" rx="2" fill="#fffaf0"/>')
        elif pr == "door":
            doc.glow(sx, sy, 62 * s, glow_col, 0.50)
            doc.add(f'<rect x="{sx - 28*s:.1f}" y="{sy - 46*s:.1f}" width="{56*s:.1f}" height="{92*s:.1f}" rx="3" fill="#fff3d2" stroke="{hx(fg_col)}" stroke-width="3"/>')
            doc.add(f'<polygon points="{sx - 28*s:.1f},{sy - 46*s:.1f} {sx + 4*s:.1f},{sy - 38*s:.1f} {sx + 4*s:.1f},{sy + 38*s:.1f} {sx - 28*s:.1f},{sy + 46*s:.1f}" fill="{hx(acc_col)}" stroke="{hx(fg_col)}" stroke-width="2"/>')
            doc.add(f'<circle cx="{sx - 2*s:.1f}" cy="{sy + 2*s:.1f}" r="{3.2*s:.1f}" fill="#ffe896"/>')
        elif pr == "cat":
            cy_c = ground - 4 if idx_sp == 0 else sy
            c_col = "#2c3042" if style != "cute" else "#f4b488"
            doc.add(f'<ellipse cx="{sx:.1f}" cy="{cy_c - 18*s:.1f}" rx="{16*s:.1f}" ry="{22*s:.1f}" fill="{c_col}"/>')
            doc.add(f'<circle cx="{sx:.1f}" cy="{cy_c - 44*s:.1f}" r="{14*s:.1f}" fill="{c_col}"/>')
            doc.add(f'<polygon points="{sx - 12*s:.1f},{cy_c - 52*s:.1f} {sx - 10*s:.1f},{cy_c - 66*s:.1f} {sx - 2*s:.1f},{cy_c - 55*s:.1f}" fill="{c_col}"/>')
            doc.add(f'<polygon points="{sx + 12*s:.1f},{cy_c - 52*s:.1f} {sx + 10*s:.1f},{cy_c - 66*s:.1f} {sx + 2*s:.1f},{cy_c - 55*s:.1f}" fill="{c_col}"/>')
            doc.add(f'<path d="M{sx + 14*s:.1f},{cy_c - 10*s:.1f} Q{sx + 38*s:.1f},{cy_c - 16*s:.1f} {sx + 32*s:.1f},{cy_c - 38*s:.1f}" fill="none" stroke="{c_col}" stroke-width="{5*s:.1f}" stroke-linecap="round"/>')
            doc.add(f'<circle cx="{sx - 5*s:.1f}" cy="{cy_c - 46*s:.1f}" r="{2.2*s:.1f}" fill="#ffe794"/><circle cx="{sx + 5*s:.1f}" cy="{cy_c - 46*s:.1f}" r="{2.2*s:.1f}" fill="#ffe794"/>')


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
    frame_l = str(info.get("frame") or "mid").lower()
    if frame_l == "still":
        spots = [(960.0, 615.0, 250.0)]
    else:
        spots = G.stage_prop_positions(
            frame_l, anchors, ground,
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
# Stage Helpers: Sitting Bench, Still-Life Tabletop, Over-Shoulder & Ambience
# ---------------------------------------------------------------------------
def draw_sitting_bench(
    doc: SVGDoc,
    cx: float,
    foot_y: float,
    width: float,
    style: str,
    near_col: Tuple[int, int, int],
    acc_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
) -> None:
    """Style-matched bench drawn behind seated characters."""
    seat_y = foot_y - 34.0
    hw = width * 0.5
    if style == "scifi":
        doc.glow(cx, seat_y + 18, hw * 0.9, glow_col, 0.28)
        doc.add(f'<rect x="{cx - hw:.1f}" y="{seat_y:.1f}" width="{width:.1f}" height="14" rx="5" fill="{hx(near_col)}" stroke="{hx(glow_col)}" stroke-width="2.5"/>')
        doc.add(f'<line x1="{cx - hw + 16:.1f}" y1="{seat_y - 44:.1f}" x2="{cx + hw - 16:.1f}" y2="{seat_y - 44:.1f}" stroke="{hx(acc_col)}" stroke-width="4" opacity="0.78"/>')
        for lx in (cx - hw + 28, cx + hw - 28):
            doc.add(f'<line x1="{lx:.1f}" y1="{seat_y - 44:.1f}" x2="{lx:.1f}" y2="{foot_y + 6:.1f}" stroke="{hx(glow_col)}" stroke-width="4.5"/>')
    elif style == "ancient":
        stone = mix(near_col, (205, 198, 186), 0.52)
        doc.add(f'<rect x="{cx - hw:.1f}" y="{seat_y:.1f}" width="{width:.1f}" height="16" rx="4" fill="{hx(stone)}" stroke="{hx(near_col)}" stroke-width="2"/>')
        for lx in (cx - hw + 34, cx + hw - 34):
            doc.add(f'<rect x="{lx - 14:.1f}" y="{seat_y + 16:.1f}" width="28" height="{foot_y - seat_y - 12:.1f}" rx="3" fill="{hx(mix(stone, near_col, 0.35))}"/>')
    elif style == "cute":
        doc.add(f'<rect x="{cx - hw:.1f}" y="{seat_y - 54:.1f}" width="{width:.1f}" height="24" rx="8" fill="#fff6eb" stroke="{hx(acc_col)}" stroke-width="2.5"/>')
        doc.add(f'<rect x="{cx - hw:.1f}" y="{seat_y:.1f}" width="{width:.1f}" height="16" rx="7" fill="#fff6eb" stroke="{hx(acc_col)}" stroke-width="2.5"/>')
        for lx in (cx - hw + 26, cx + hw - 26):
            doc.add(f'<rect x="{lx - 7:.1f}" y="{seat_y - 56:.1f}" width="14" height="{foot_y - seat_y + 60:.1f}" rx="5" fill="{hx(acc_col)}"/>')
    else:
        wood = mix(acc_col, (148, 102, 74), 0.72)
        doc.add(f'<rect x="{cx - hw + 8:.1f}" y="{seat_y - 52:.1f}" width="{width - 16:.1f}" height="14" rx="3" fill="{hx(wood)}" stroke="{hx(near_col)}" stroke-width="1.6"/>')
        doc.add(f'<rect x="{cx - hw + 8:.1f}" y="{seat_y - 30:.1f}" width="{width - 16:.1f}" height="14" rx="3" fill="{hx(wood)}" stroke="{hx(near_col)}" stroke-width="1.6"/>')
        doc.add(f'<rect x="{cx - hw:.1f}" y="{seat_y:.1f}" width="{width:.1f}" height="14" rx="3" fill="{hx(wood)}" stroke="{hx(near_col)}" stroke-width="1.8"/>')
        for lx in (cx - hw + 28, cx + hw - 28):
            doc.add(f'<line x1="{lx:.1f}" y1="{seat_y - 54:.1f}" x2="{lx:.1f}" y2="{foot_y + 6:.1f}" stroke="{hx(near_col)}" stroke-width="7" stroke-linecap="round"/>')


def draw_still_life_stage(
    doc: SVGDoc,
    style: str,
    ground: float,
    near_col: Tuple[int, int, int],
    mid_col: Tuple[int, int, int],
    acc_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
    prop: str,
) -> Tuple[float, float]:
    """Tabletop / windowsill stage for frame='still', returning (prop_cx, prop_cy)."""
    ty = 720.0
    if style == "scifi":
        tg = doc.lin_grad([(0.0, mix(mid_col, glow_col, 0.18), 0.96), (1.0, near_col, 1.0)])
        doc.add(f'<rect x="0" y="{ty:.1f}" width="{W}" height="{H - ty:.1f}" fill="{tg}"/>')
        doc.add(f'<line x1="0" y1="{ty:.1f}" x2="{W}" y2="{ty:.1f}" stroke="{hx(glow_col)}" stroke-width="4" opacity="0.85"/>')
    elif style == "ancient":
        wood = mix(near_col, (92, 62, 46), 0.55)
        tg = doc.lin_grad([(0.0, mix(wood, glow_col, 0.15), 0.98), (1.0, near_col, 1.0)])
        doc.add(f'<rect x="0" y="{ty:.1f}" width="{W}" height="{H - ty:.1f}" fill="{tg}"/>')
        doc.add(f'<rect x="0" y="{ty:.1f}" width="{W}" height="12" fill="{hx(acc_col)}" opacity="0.65"/>')
    else:
        wood = mix(mid_col, (192, 148, 118), 0.65)
        tg = doc.lin_grad([(0.0, mix(wood, glow_col, 0.20), 1.0), (1.0, mix(wood, near_col, 0.45), 1.0)])
        doc.add(f'<rect x="0" y="{ty:.1f}" width="{W}" height="{H - ty:.1f}" fill="{tg}"/>')
        doc.add(f'<line x1="0" y1="{ty + 4:.1f}" x2="{W}" y2="{ty + 4:.1f}" stroke="{hx(glow_col)}" stroke-width="3" opacity="0.45"/>')

    # Soft light pool + companion ceramic vase & saucer on tabletop
    doc.glow(960, ty - 40, 320, glow_col, 0.44)
    doc.add(f'<ellipse cx="960" cy="{ty + 24:.1f}" rx="230" ry="22" fill="{hx(near_col)}" opacity="0.28"/>')
    doc.add(f'<rect x="315" y="{ty - 108:.1f}" width="78" height="112" rx="18" fill="{hx(mix(mid_col, glow_col, 0.35))}" opacity="0.82"/>')
    doc.add(f'<circle cx="354" cy="{ty - 138:.1f}" r="36" fill="{hx(acc_col)}" opacity="0.78"/>')
    doc.add(f'<circle cx="328" cy="{ty - 122:.1f}" r="22" fill="{hx(glow_col)}" opacity="0.72"/>')
    if prop in ("none", ""):
        draw_held_coffee_cup(doc, 960.0, ty - 62.0, scale=3.4)
    return 960.0, ty - 95.0


def draw_over_shoulder_foreground(
    doc: SVGDoc,
    ref_x: float,
    near_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
) -> None:
    """Cinematic dark backlit foreground shoulder + head silhouette for frame='over'."""
    on_left = ref_x >= 960.0
    hx_s = 235.0 if on_left else (W - 235.0)
    sx_outer = -40.0 if on_left else (W + 40.0)
    sx_inner = 560.0 if on_left else (W - 560.0)
    sh_c = mix(near_col, (10, 12, 22), 0.58)
    doc.add(f'<g opacity="0.96">')
    doc.add(f'<path d="M{sx_outer:.1f},{H + 20} C{hx_s - (140 if on_left else -140):.1f},820 {hx_s + (110 if on_left else -110):.1f},810 {sx_inner:.1f},{H + 20} Z" fill="{hx(sh_c)}"/>')
    doc.add(f'<ellipse cx="{hx_s:.1f}" cy="760" rx="145" ry="158" fill="{hx(sh_c)}"/>')
    rim_x = hx_s + (135.0 if on_left else -135.0)
    doc.add(f'<path d="M{hx_s:.1f},608 C{rim_x + (30 if on_left else -30):.1f},690 {rim_x:.1f},810 {sx_inner - (90 if on_left else -90):.1f},980" fill="none" stroke="{hx(glow_col)}" stroke-width="5.5" opacity="0.62" stroke-linecap="round"/>')
    doc.add('</g>')


def draw_ambient_enrichment(
    doc: SVGDoc,
    style: str,
    family: str,
    light: str,
    ground: float,
    near_col: Tuple[int, int, int],
    mid_col: Tuple[int, int, int],
    acc_col: Tuple[int, int, int],
    glow_col: Tuple[int, int, int],
    r: random.Random,
    frame: str,
    front: str,
) -> None:
    """Tasteful edge foliage/architectural framing & atmospheric motes outside central faces/subtitles."""
    fr = str(frame or "mid").lower()
    if fr in ("close", "hands", "still"):
        return
    # Soft backlit floating motes / sparkles in mid-sky
    n_motes = 16 if light in ("night", "dusk", "sunset", "golden") or style == "scifi" else 10
    for idx in range(n_motes):
        mx = r.uniform(70, W - 70)
        my = r.uniform(90, ground - 110)
        mr = r.uniform(2.2, 5.2)
        op = r.uniform(0.28, 0.65)
        doc.add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{hx(glow_col)}" opacity="{op:.2f}"/>')
        if style == "cute" and idx % 4 == 0:
            doc.add(f'<path d="M{mx - 9:.1f},{my:.1f} H{mx + 9:.1f} M{mx:.1f},{my - 9:.1f} V{my + 9:.1f}" stroke="#fffcf2" stroke-width="1.3" opacity="0.68"/>')

    # Edge-only framing foliage/silhouette sprigs when no explicit foreground already fills margins
    if str(front or "none").lower() in ("", "none") and family != "indoor":
        for side in (-1, 1):
            bx = 0.0 if side < 0 else float(W)
            dx = 1.0 if side < 0 else -1.0
            if style == "scifi":
                doc.add(f'<path d="M{bx:.1f},{ground - 120:.1f} L{bx + dx*95:.1f},{ground - 175:.1f} L{bx + dx*70:.1f},{ground + 20:.1f} L{bx:.1f},{ground + 20:.1f} Z" fill="{hx(near_col)}" opacity="0.72"/>')
                doc.add(f'<line x1="{bx + dx*18:.1f}" y1="{ground - 125:.1f}" x2="{bx + dx*92:.1f}" y2="{ground - 172:.1f}" stroke="{hx(glow_col)}" stroke-width="2.5" opacity="0.7"/>')
            elif style == "ancient":
                doc.add(f'<path d="M{bx:.1f},215 Q{bx + dx*140:.1f},190 {bx + dx*225:.1f},230" fill="none" stroke="{hx(near_col)}" stroke-width="6" opacity="0.75"/>')
                for px_o in (90, 155, 205):
                    doc.add(f'<ellipse cx="{bx + dx*px_o:.1f}" cy="222" rx="14" ry="5.5" transform="rotate({24*side} {bx + dx*px_o:.1f} 222)" fill="{hx(mid_col)}" opacity="0.78"/>')
            else:
                for ox, oy, rad in ((34, ground - 26, 72), (105, ground + 6, 56)):
                    doc.add(f'<circle cx="{bx + dx*ox:.1f}" cy="{oy:.1f}" r="{rad}" fill="{hx(near_col)}" opacity="0.58"/>')
                doc.add(f'<circle cx="{bx + dx*72:.1f}" cy="{ground - 48:.1f}" r="12" fill="{hx(acc_col)}" opacity="0.75"/>')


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
    water_col: Optional[Tuple[int, int, int]] = None,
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

    # Apply water mirror reflection when frame == "mirror"
    frame = str(info.get("frame") or "mid").lower()
    if frame == "mirror":
        hy_m = min(H - 120, max(580, int(round(ground + 42))))
        wt = water_col or wall_col
        img = G.water_reflect(img, hy_m, wt, glow_col, orb_xy, seed, clarity=0.62)

    # Apply special shots (split, window, photo, globe, memory, tilt)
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
