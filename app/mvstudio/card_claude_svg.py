"""極簡_claude・SVG: the cards of 極簡_claude (cardworld) painted as vector shapes and drawn by resvg.

The scenes, the people, the song's look and every choice of a card are cardworld's, so a song's cards look
the same in both styles apart from how they are painted. cardworld paints through K: everything it draws goes
through K.d, an ImageDraw, with seven kinds of shapes (ellipse, arc, line, pieslice, polygon, rectangle,
rounded rectangle). SK is K with K.d replaced by SvgDraw, which writes those shapes as SVG instead; whenever
cardworld needs the pixels (a blur, the reflection in water, the finished card), what is written so far is
drawn by resvg onto the picture and painting goes on above it.

Where SVG can do better than the shapes it is given, SK paints differently, with the same random numbers so
the card stays the same card:
- the sky, the ground and the water as smooth gradients (not one line a row); the hills lighter at the top;
- a soft glow around the sun, the moon and lamps, and faint round discs (the rings Pillow stacks for a glow)
  with soft edges, so the rings melt together;
- large outlined shapes (people's hair and clothes, buildings) a little lighter at the top and darker at the
  bottom; a round tree's leaves shaded as one;
- at night, dusk and under clouds, lit windows and lamps glow (blurred by Pillow at a quarter size and put into
  the SVG as a picture: an SVG blur over a large area takes resvg many seconds);
- soft shadows under people; outlines as true curves with round joins.
The finished card is drawn straight at 1920x1080 (small()); the canvas at twice the size is only drawn when
cardworld needs its pixels. About 0.5-1.5 s a card, against 0.2-0.4 s for Pillow.
"""
from __future__ import annotations

import base64
import io
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    import resvg_py
except ImportError:      # the style is offered only when it is there (cards.svg_status)
    resvg_py = None  # type: ignore[assignment]

from PIL import Image, ImageDraw, ImageFilter

from . import cardworld as cw

W, H, S = cw.W, cw.H, cw.S
CW, CH = W * S, H * S          # the canvas: twice the card's size, as cardworld paints
SHADE_MIN = 40                 # shapes at least this tall (canvas pixels) get the soft light-to-dark shading
SHADE_TOP, SHADE_BOTTOM = 0.12, 0.14   # how much lighter at the top, darker at the bottom
GLOW_LIGHTS = ("night", "dusk", "overcast")   # lit windows and lamps glow in these lights
HAZE_ALPHA, HAZE_MIN, HAZE_EDGE = 60, 192, 48  # faint discs this big (both ways) get a soft edge this wide (canvas pixels)
GLOW_SCALE, GLOW_BLUR = 4, 16  # the glow is blurred at a quarter of the canvas size; its blur in canvas pixels


def _f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _col(c: Sequence[int]) -> Tuple[str, float]:
    a = (c[3] / 255.0) if len(c) > 3 else 1.0
    return f"#{int(c[0]) & 255:02x}{int(c[1]) & 255:02x}{int(c[2]) & 255:02x}", a


def _fill(c: Optional[Sequence[int]]) -> str:
    if c is None:
        return 'fill="none"'
    h, a = _col(c)
    return f'fill="{h}"' + (f' fill-opacity="{a:.3f}"' if a < 0.999 else "")


def _stroke(c: Optional[Sequence[int]], w: float, cap: str = "butt", join: str = "miter") -> str:
    if c is None or w <= 0:
        return ""
    h, a = _col(c)
    return (f' stroke="{h}" stroke-width="{_f(w)}"' + (f' stroke-opacity="{a:.3f}"' if a < 0.999 else "")
            + f' stroke-linecap="{cap}" stroke-linejoin="{join}"')


def _box(xy) -> Tuple[float, float, float, float]:
    if len(xy) == 2:
        (x0, y0), (x1, y1) = xy
    else:
        x0, y0, x1, y1 = xy
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)


def _pts(xy) -> List[Tuple[float, float]]:
    xy = list(xy)
    if xy and not isinstance(xy[0], (tuple, list)):
        return [(xy[i], xy[i + 1]) for i in range(0, len(xy) - 1, 2)]
    return [(p[0], p[1]) for p in xy]


def _arc_path(cx, cy, rx, ry, a0, a1, pie=False) -> str:
    """Pillow's angles: degrees, clockwise from three o'clock (y goes down)."""
    while a1 < a0:
        a1 += 360
    span = a1 - a0
    p = lambda a: (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))   # noqa: E731
    (x0, y0), (x1, y1) = p(a0), p(a1)
    if span >= 359.99:        # the whole way round: two halves
        xm, ym = p(a0 + 180)
        d = f"M{_f(x0)},{_f(y0)} A{_f(rx)},{_f(ry)} 0 1 1 {_f(xm)},{_f(ym)} A{_f(rx)},{_f(ry)} 0 1 1 {_f(x0)},{_f(y0)}"
        return d + (" Z" if pie else "")
    large = 1 if span > 180 else 0
    arc = f"A{_f(rx)},{_f(ry)} 0 {large} 1 {_f(x1)},{_f(y1)}"
    if pie:
        return f"M{_f(cx)},{_f(cy)} L{_f(x0)},{_f(y0)} {arc} Z"
    return f"M{_f(x0)},{_f(y0)} {arc}"


class SvgDraw:
    """The part of ImageDraw that cardworld uses, writing SVG into k._ops (coordinates are canvas pixels).
    Pillow draws an outline inside the shape's box; so does this (the path is half a width in)."""

    def __init__(self, k: "SK") -> None:
        self.k = k

    def _add(self, s: str) -> None:
        if not self.k._lit:
            self.k._glow_close()
        self.k._ops.append(s)

    def _shade(self, fill, y0: float, y1: float, outlined: bool) -> str:
        """A large outlined shape of one solid colour is a little lighter at the top and darker at the bottom.
        Shapes without an outline are left flat: they are usually parts of one thing (the blobs of a tree's
        leaves, of a cloud) that would show their seams."""
        if (fill is None or (len(fill) > 3 and fill[3] < 255) or y1 - y0 < SHADE_MIN or self.k.flat or self.k._lit
                or self.k._noshade or not (outlined or self.k._outlined)):
            return _fill(fill)
        return self.k._shade_fill(tuple(fill[:3]))

    def ellipse(self, xy, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        w = width if outline is not None else 0
        if (outline is None and fill is not None and len(fill) > 3 and fill[3] <= HAZE_ALPHA and min(x1 - x0, y1 - y0) >= HAZE_MIN
                and max(x1 - x0, y1 - y0) <= 1.5 * min(x1 - x0, y1 - y0)):
            # a faint round disc: one of the rings Pillow stacks for a glow; with a soft edge the rings melt
            # together (a flat one, such as a shadow, stays as it is)
            self._add(self.k._haze((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, fill))
            return
        rx, ry = max(0.0, (x1 - x0) / 2 - w / 2), max(0.0, (y1 - y0) / 2 - w / 2)
        self._add(f'<ellipse cx="{_f((x0 + x1) / 2)}" cy="{_f((y0 + y1) / 2)}" rx="{_f(rx)}" ry="{_f(ry)}" '
                  f'{self._shade(fill, y0, y1, outline is not None)}{_stroke(outline, w)}/>')

    def arc(self, xy, start, end, fill=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        w = max(1, width)
        d = _arc_path((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - w / 2, (y1 - y0) / 2 - w / 2, start, end)
        self._add(f'<path d="{d}" fill="none"{_stroke(fill, w, "round", "round")}/>')

    def pieslice(self, xy, start, end, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        w = width if outline is not None else 0
        d = _arc_path((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - w / 2, (y1 - y0) / 2 - w / 2, start, end, pie=True)
        self._add(f'<path d="{d}" {self._shade(fill, y0, y1, outline is not None)}{_stroke(outline, w, join="round")}/>')

    def chord(self, xy, start, end, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        w = width if outline is not None else 0
        d = _arc_path((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - w / 2, (y1 - y0) / 2 - w / 2, start, end) + " Z"
        self._add(f'<path d="{d}" {_fill(fill)}{_stroke(outline, w, join="round")}/>')

    def line(self, xy, fill=None, width=0, joint=None):
        q = _pts(xy)
        if len(q) < 2 or fill is None:
            return
        round_ = joint == "curve"
        pts = " ".join(f"{_f(x)},{_f(y)}" for x, y in q)
        self._add(f'<polyline points="{pts}" fill="none"'
                  f'{_stroke(fill, max(1, width), "round" if round_ else "butt", "round" if round_ else "miter")}/>')

    def polygon(self, xy, fill=None, outline=None, width=1):
        q = _pts(xy)
        if len(q) < 3:
            return
        pts = " ".join(f"{_f(x)},{_f(y)}" for x, y in q)
        ys = [y for _x, y in q]
        self._add(f'<polygon points="{pts}" {self._shade(fill, min(ys), max(ys), outline is not None)}'
                  f'{_stroke(outline, width if outline is not None else 0, join="round")}/>')

    def rectangle(self, xy, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        w = width if outline is not None else 0
        self._add(f'<rect x="{_f(x0 + w / 2)}" y="{_f(y0 + w / 2)}" width="{_f(max(0, x1 - x0 - w))}" '
                  f'height="{_f(max(0, y1 - y0 - w))}" {self._shade(fill, y0, y1, outline is not None)}{_stroke(outline, w)}/>')

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=0):
        x0, y0, x1, y1 = _box(xy)
        w = width if outline is not None else 0
        r = max(0.0, min(radius, (x1 - x0) / 2, (y1 - y0) / 2) - w / 2)
        self._add(f'<rect x="{_f(x0 + w / 2)}" y="{_f(y0 + w / 2)}" width="{_f(max(0, x1 - x0 - w))}" '
                  f'height="{_f(max(0, y1 - y0 - w))}" rx="{_f(r)}" {self._shade(fill, y0, y1, outline is not None)}{_stroke(outline, w, join="round")}/>')


def _lamplight(col) -> bool:
    """A warm light (a lit window, a lamp, a candle): what glows at night. Things drawn in their own colours
    (e=True) are not all lights: a white cup or a letter keeps its colour but does not glow."""
    r, g, b = col[:3]
    return r >= 230 and g >= 150 and b <= 190 and r - b >= 60


def available() -> bool:
    return resvg_py is not None


class SK(cw.K):
    """cardworld's canvas, painted in SVG; .im is the picture so far (drawing what is written)."""

    def __init__(self, world, light, seed):
        self._ops: List[str] = []
        self._defs: List[str] = []
        self._uid = 0
        self._shades: Dict[Tuple[int, int, int], str] = {}
        self._lit = False
        self._outlined = False
        self._noshade = False
        self._shadow_filter = False
        self._glow_at: Optional[int] = None
        self._glow_items: List[str] = []
        super().__init__(world, light, seed)
        self.d = SvgDraw(self)

    # ---- the picture so far
    @property
    def im(self) -> Image.Image:
        if self._ops:
            self._flush()
        return self._base

    @im.setter
    def im(self, value: Image.Image) -> None:
        self._base = value
        self._ops = []

    def _render(self, w: int, h: int) -> Image.Image:
        """What is written so far, drawn at w x h (transparent where nothing is)."""
        self._glow_close()
        if resvg_py is None:
            raise RuntimeError("resvg-py is missing")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {CW} {CH}">'
               f'<defs>{"".join(self._defs)}</defs>{"".join(self._ops)}</svg>')
        return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg, width=w, height=h, skip_system_fonts=True))).convert("RGBA")

    def _flush(self) -> None:
        base = self._base.convert("RGBA")
        base.alpha_composite(self._render(CW, CH))
        self._base = base.convert("RGB")
        self._ops = []

    def small(self) -> Image.Image:
        """The card at its own size. What is still only written is drawn straight at that size (resvg's edges
        need no second size to be smooth, and a quarter of the pixels takes a quarter of the time)."""
        base = self._base.resize((W, H), Image.LANCZOS).convert("RGBA")
        if self._ops:
            base.alpha_composite(self._render(W, H))
        return base.convert("RGB")

    def _shade_fill(self, col: Tuple[int, int, int]) -> str:
        gid = self._shades.get(col)
        if gid is None:
            gid = self._shades[col] = self._id("s")
            top, bottom = cw._mix(col, (255, 255, 255), SHADE_TOP), cw._mix(col, (16, 20, 44), SHADE_BOTTOM)
            self._defs.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                              f'<stop offset="0" stop-color="{_col(top)[0]}"/><stop offset="0.55" stop-color="{_col(col)[0]}"/>'
                              f'<stop offset="1" stop-color="{_col(bottom)[0]}"/></linearGradient>')
        return f'fill="url(#{gid})"'

    def _halo(self, x0: float, y0: float, x1: float, y1: float, col, round_: bool = False) -> None:
        """A soft light around something that shines (card pixels), drawn behind it. The lights of a row of
        windows are blurred together into one small picture (Pillow) put in the SVG: an SVG blur filter over
        a large area takes resvg many seconds."""
        if self.flat or self.light not in GLOW_LIGHTS or not _lamplight(col):
            return
        if self._glow_at is None:
            self._glow_at = len(self._ops)
            self._ops.append("")
        pad = max(10.0, min(40.0, (x1 - x0 + y1 - y0) * 0.18))
        self._glow_items.append((round_, cw.P(x0 - pad), cw.P(y0 - pad), cw.P(x1 + pad), cw.P(y1 + pad),
                                 tuple(col[:3]), 0.5 if round_ else 0.42, cw.P(pad)))

    def _haze(self, cx: float, cy: float, rx: float, ry: float, fill) -> str:
        gid = self._id("h")
        h, a = _col(fill)
        edge = max(0.0, 1.0 - HAZE_EDGE / max(1.0, min(rx, ry)))
        self._defs.append(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{h}" stop-opacity="{a:.3f}"/>'
                          f'<stop offset="{edge:.3f}" stop-color="{h}" stop-opacity="{a:.3f}"/>'
                          f'<stop offset="1" stop-color="{h}" stop-opacity="0"/></radialGradient>')
        return f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx)}" ry="{_f(ry)}" fill="url(#{gid})"/>'

    def _put(self, op: str) -> None:
        self._glow_close()
        self._ops.append(op)

    def _glow_close(self) -> None:
        if self._glow_at is None:
            return
        items, at = self._glow_items, self._glow_at
        self._glow_at, self._glow_items = None, []
        q, blur = GLOW_SCALE, GLOW_BLUR
        gx0 = max(0, int(min(i[1] for i in items) - 3 * blur)); gy0 = max(0, int(min(i[2] for i in items) - 3 * blur))
        gx1 = min(CW, int(max(i[3] for i in items) + 3 * blur) + 1); gy1 = min(CH, int(max(i[4] for i in items) + 3 * blur) + 1)
        if gx1 - gx0 < 4 or gy1 - gy0 < 4:
            return
        im = Image.new("RGBA", ((gx1 - gx0) // q + 1, (gy1 - gy0) // q + 1), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        for round_, x0, y0, x1, y1, rgb, alpha, rr in items:
            box = [(x0 - gx0) / q, (y0 - gy0) / q, (x1 - gx0) / q, (y1 - gy0) / q]
            if round_:
                d.ellipse(box, fill=rgb + (int(alpha * 255),))
            else:
                d.rounded_rectangle(box, radius=rr / q, fill=rgb + (int(alpha * 255),))
        im = im.filter(ImageFilter.GaussianBlur(blur / q))
        buf = io.BytesIO()
        im.save(buf, "PNG")
        data = base64.b64encode(buf.getvalue()).decode("ascii")
        self._ops[at] = (f'<image x="{gx0}" y="{gy0}" width="{im.width * q}" height="{im.height * q}" '
                         f'preserveAspectRatio="none" href="data:image/png;base64,{data}"/>')

    def rect(self, x0, y0, x1, y1, fill, line=True, r=0, e=False, raw=False):
        if e:
            self._halo(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), fill)
        self._lit = e                     # something that shines stays one even colour
        super().rect(x0, y0, x1, y1, fill, line=line, r=r, e=e, raw=raw)
        self._lit = False

    def tree(self, x, y, s=1.0, col=(118, 190, 132), trunk=(150, 112, 92), far=0.0, kind="round"):
        """The leaves of a round tree are several blobs: shaded one by one they show their seams, so they are
        painted flat and shaded together, through a clip of all of them."""
        if kind == "pine" or self.flat:
            return super().tree(x, y, s, col, trunk, far, kind)
        self._noshade = True
        super().tree(x, y, s, col, trunk, far, kind)
        self._noshade = False
        blobs = [(x + dx * s, y + dy * s, rr * s, rr * s * 0.88) for dx, dy, rr in ((-70, -200, 78), (64, -206, 84), (0, -280, 100), (-10, -190, 80))]
        blobs.append((x, y - 228 * s, 112 * s, 84 * s))
        top, bottom = min(b[1] - b[3] for b in blobs), max(b[1] + b[3] for b in blobs)
        cid = self._id("c")
        self._defs.append(f'<clipPath id="{cid}">' + "".join(
            f'<ellipse cx="{_f(cw.P(bx))}" cy="{_f(cw.P(by))}" rx="{_f(cw.P(bw))}" ry="{_f(cw.P(bh))}"/>' for bx, by, bw, bh in blobs) + "</clipPath>")
        fill = self._vgrad([(0.0, (255, 255, 255, int(255 * SHADE_TOP))), (0.55, (255, 255, 255, 0)),
                            (1.0, (16, 20, 44, int(255 * SHADE_BOTTOM)))], cw.P(top), cw.P(bottom))
        self._put(f'<rect x="{_f(cw.P(x - 220 * s))}" y="{_f(cw.P(top))}" width="{_f(cw.P(440 * s))}" '
                  f'height="{_f(cw.P(bottom - top))}" {fill} clip-path="url(#{cid})"/>')

    def poly(self, pts, fill, line=True, skin=False, e=False, raw=False):
        self._outlined = bool(line)       # its outline is drawn after it, as a line
        super().poly(pts, fill, line=line, skin=skin, e=e, raw=raw)
        self._outlined = False

    def ell(self, x, y, rx, ry, fill, line=True, skin=False, e=False, raw=False):
        if e:
            self._halo(x - rx, y - ry, x + rx, y + ry, fill, round_=True)
        self._lit = e
        super().ell(x, y, rx, ry, fill, line=line, skin=skin, e=e, raw=raw)
        self._lit = False

    def _id(self, kind: str) -> str:
        self._uid += 1
        return f"{kind}{self._uid}"

    def _vgrad(self, stops: Sequence[Tuple[float, Sequence[int]]], y0: float, y1: float) -> str:
        """A top-to-bottom gradient in canvas pixels; returns its fill="url(#..)"."""
        gid = self._id("g")
        st = "".join(f'<stop offset="{o:.4f}" stop-color="{_col(c)[0]}" stop-opacity="{_col(c)[1]:.3f}"/>' for o, c in stops)
        self._defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="{_f(y0)}" x2="0" y2="{_f(y1)}">{st}</linearGradient>')
        return f'fill="url(#{gid})"'

    def _glow(self, x: float, y: float, r0: float, r1: float, col: Sequence[int], peak: float) -> None:
        """A soft round light: `peak` at r0, nothing at r1 (card pixels)."""
        gid = self._id("o")
        o0 = r0 / r1
        st = "".join(f'<stop offset="{o0 + (1 - o0) * t:.4f}" stop-color="{_col(col)[0]}" stop-opacity="{peak * (1 - t) ** 2:.3f}"/>'
                     for t in (0.0, 0.25, 0.5, 0.75, 1.0))
        self._defs.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{_f(cw.P(x))}" cy="{_f(cw.P(y))}" '
                          f'r="{_f(cw.P(r1))}"><stop offset="0" stop-color="{_col(col)[0]}" stop-opacity="{peak:.3f}"/>{st}</radialGradient>')
        self._put(f'<circle cx="{_f(cw.P(x))}" cy="{_f(cw.P(y))}" r="{_f(cw.P(r1))}" fill="url(#{gid})"/>')

    # ---- what SVG paints better (the same random numbers as cardworld.K, so the card stays the same)
    def sky(self):
        a, b, c = self.sky3
        self._put(f'<rect x="0" y="0" width="{CW}" height="{CH}" '
                         + self._vgrad([(0.0, a), (0.5, b), (0.85, c), (1.0, c)], 0, CH) + "/>")
        if self.light == "night":
            for _ in range(150):
                x, y, rr = self.r.uniform(0, W), self.r.uniform(0, 640), self.r.choice((1.5, 2, 2, 3))
                self.d.ellipse([cw.P(x - rr), cw.P(y - rr), cw.P(x + rr), cw.P(y + rr)], fill=(255, 255, 255, self.r.randint(120, 255)))
        elif self.light == "dusk":
            for _ in range(40):
                x, y = self.r.uniform(0, W), self.r.uniform(0, 300)
                self.d.ellipse([cw.P(x - 2), cw.P(y - 2), cw.P(x + 2), cw.P(y + 2)], fill=(255, 255, 255, self.r.randint(80, 190)))

    def band(self, y0, y1, top, bottom, e=False):
        a, b = self.c(top, e=e), self.c(bottom, e=e)
        self._put(f'<rect x="0" y="{_f(cw.P(y0))}" width="{CW}" height="{_f(cw.P(y1) - cw.P(y0))}" '
                         + self._vgrad([(0.0, a), (1.0, b)], cw.P(y0), cw.P(y1)) + "/>")

    def orb(self, horizon=700, side=None):
        kind = self.L["orb"]
        if not kind:
            return None
        x = self.r.uniform(260, 700) if (side or self.r.choice("lr")) == "l" else self.r.uniform(1220, 1660)
        if kind in ("moon", "thin"):
            y, rr = self.r.uniform(130, 300), 62
            self._glow(x, y, rr, rr + 90, (255, 250, 220), 0.30)
            self.d.ellipse([cw.P(x - rr), cw.P(y - rr), cw.P(x + rr), cw.P(y + rr)], fill=(255, 248, 214))
            if kind == "thin" or self.r.random() < 0.6:
                self.d.ellipse([cw.P(x - rr + 30), cw.P(y - rr - 12), cw.P(x + rr + 30), cw.P(y + rr - 12)], fill=self.sky3[0])
            return x, y
        y = {"sun": self.r.uniform(150, 280), "low": horizon - self.r.uniform(170, 260), "set": horizon - self.r.uniform(30, 90)}[kind]
        rr = {"sun": 74, "low": 92, "set": 120}[kind]
        col = {"sun": (255, 244, 170), "low": (255, 232, 150), "set": (255, 206, 130)}[kind]
        self._glow(x, y, rr, rr + 190, col, 0.55)
        self.d.ellipse([cw.P(x - rr), cw.P(y - rr), cw.P(x + rr), cw.P(y + rr)], fill=col)
        return x, y

    def ridge(self, y, amp, col, step=24, rough=0.3, far=0.0, line=False):
        ph, ph2 = self.r.uniform(0, 6), self.r.uniform(0, 6)
        pts = [(x, y + math.sin(x / 300 + ph) * amp + math.sin(x / 110 + ph2) * amp * rough) for x in range(-30, W + 60, step)]
        f = self.far(col, far) if far else self.c(col)
        top = min(p[1] for p in pts)
        light = cw._mix(f, self.sky3[2], 0.16)          # a little lighter where it meets the sky
        fill = self._vgrad([(0.0, light), (1.0, f)], cw.P(top), cw.P(top + max(160.0, amp * 3)))
        q = pts + [(W + 30, H + 30), (-30, H + 30)]
        s = " ".join(f"{_f(cw.P(px))},{_f(cw.P(py))}" for px, py in q)
        self._put(f'<polygon points="{s}" {fill}/>')
        if line:
            qq = [(cw.P(px), cw.P(py)) for px, py in q]
            self.d.line(qq + [qq[0], qq[1]], fill=self.edge(f), width=cw.P(self.lw), joint="curve")
        return pts

    def lamp(self, x, y, h=380, s=1.0):
        self.stroke([(x, y), (x, y - h * s)], (84, 92, 120), 9 * s)
        self.stroke([(x, y - h * s), (x + 44 * s, y - h * s)], (84, 92, 120), 9 * s)
        on = self.dark or self.light == "overcast"
        if on:
            top, bottom = cw.P(y - h * s + 8), cw.P(y)
            pts = f"{_f(cw.P(x + 44 * s))},{_f(top)} {_f(cw.P(x - 80 * s))},{_f(bottom)} {_f(cw.P(x + 180 * s))},{_f(bottom)}"
            self._put(f'<polygon points="{pts}" '
                             + self._vgrad([(0.0, (255, 238, 170, 90)), (1.0, (255, 238, 170, 18))], top, bottom) + "/>")
            self._glow(x + 44 * s, y - h * s + 10 * s, 14 * s, 70 * s, (255, 240, 170), 0.5)
        self.ell(x + 44 * s, y - h * s + 10 * s, 20 * s, 13 * s, (255, 240, 170) if on else (236, 238, 244), e=on)

    def shadow(self, x, y, s):
        if not self._shadow_filter:
            self._shadow_filter = True
            self._defs.append('<filter id="blur_sh" x="-30%" y="-200%" width="160%" height="500%"><feGaussianBlur stdDeviation="9"/></filter>')
        self._put(f'<ellipse cx="{_f(cw.P(x))}" cy="{_f(cw.P(y))}" rx="{_f(cw.P(84 * s))}" ry="{_f(cw.P(15 * s))}" '
                         f'fill="#141e3c" fill-opacity="0.26" filter="url(#blur_sh)"/>')


def draw(spec: str, world: Dict[str, Any], seed: int = 0) -> Image.Image:
    """The card as a 1920x1080 picture, painted in SVG (cardworld.draw with SK)."""
    return cw.draw(spec, world, seed, painter=SK)
