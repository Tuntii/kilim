"""Draws Kilim Serif, kilim's default typeface, and writes assets/fonts/KilimSerif-Regular.ttf.

    pip install fonttools skia-pathops
    python scripts/build_font.py [out.ttf]

Every serif is the same flat-based triangle and every dot a diamond, the two shapes a
kilim is woven from. The Latin letters, figures and ASCII punctuation are drawn here;
accented letters are composed from them. Everything else Noto Sans has (Greek,
Cyrillic, symbols) is taken from it, so changing the default font loses no character.
Vertical metrics are Noto Sans's: a layout keeps its line heights.
"""
import os
import re
import sys
import unicodedata

import pathops
from fontTools import subset
from fontTools.otlLib.builder import PairPosBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.otBase import ValueRecord

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
FAMILY = "Kilim Serif"
VERSION = "1.000"

XH, CAP, ASC, DESC = 536, 714, 766, -240
S = 86        # lowercase stem
C = 96        # capital stem
T = 58        # thin strokes and bars
OV = 12       # overshoot of round shapes
EXT = 44      # how far a serif reaches past its stem
TIP, RISE = 16, 62  # a serif's blunt tip, and its slope up to the stem


# --- shapes -------------------------------------------------------------------------

def d(text):
    """A shape from SVG-like M/L/C/Z commands with absolute coordinates."""
    p = pathops.Path()
    pen = p.getPen()
    for cmd, args in re.findall(r"([MLCZ])([^MLCZ]*)", text):
        n = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", args)]
        pts = list(zip(n[::2], n[1::2]))
        if cmd == "M":
            pen.moveTo(pts[0])
            for q in pts[1:]:
                pen.lineTo(q)
        elif cmd == "L":
            for q in pts:
                pen.lineTo(q)
        elif cmd == "C":
            for i in range(0, len(pts), 3):
                pen.curveTo(*pts[i:i + 3])
        else:
            pen.closePath()
    return p


def poly(*pts):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    pen.closePath()
    return p


def add(*shapes):
    out = pathops.Path()
    for s in shapes:
        out = pathops.op(out, s, pathops.PathOp.UNION)
    return out


def sub(a, *cut):
    for c in cut:
        a = pathops.op(a, c, pathops.PathOp.DIFFERENCE)
    return a


def clip(a, x0, y0, x1, y1):
    return pathops.op(a, box(x0, y0, x1, y1), pathops.PathOp.INTERSECTION)


def move(p, dx=0, dy=0, sx=1, sy=1, skew=0):
    out = pathops.Path()
    p.draw(TransformPen(out.getPen(), (sx, 0, skew, sy, dx, dy)))
    return out


def turn(p, w, h):
    """p turned half round inside a w x h box."""
    return move(p, w, h, -1, -1)


def box(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def oval(x0, y0, x1, y1, k=0.58):
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    a, b = rx * k, ry * k
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((cx, y1))
    pen.curveTo((cx + a, y1), (x1, cy + b), (x1, cy))
    pen.curveTo((x1, cy - b), (cx + a, y0), (cx, y0))
    pen.curveTo((cx - a, y0), (x0, cy - b), (x0, cy))
    pen.curveTo((x0, cy + b), (cx - a, y1), (cx, y1))
    pen.closePath()
    return p


def ring(x0, y0, x1, y1, v, h, k=0.58):
    return sub(oval(x0, y0, x1, y1, k), oval(x0 + v, y0 + h, x1 - v, y1 - h, k))


def foot(x, w, y=0, l=EXT, r=EXT):
    return poly((x - l, y), (x + w + r, y), (x + w + r, y + (TIP if r else TIP + RISE)), (x + w, y + TIP + RISE),
                (x, y + TIP + RISE), (x - l, y + (TIP if l else TIP + RISE)))


def head(x, w, y, l=EXT, r=EXT):
    return move(foot(x, w, 0, l, r), 0, y, 1, -1)


def lean(x, w, k, l=EXT, r=EXT):
    """The foot of a diagonal that moves k to the right for each unit up."""
    def rise(ext, out):                 # leaning over its own serif, the slope starts lower
        return TIP + (min(RISE, ext * .5 / out) if out > 0 else RISE)
    a, b = rise(l, -k), rise(r, k)
    return poly((x - l, 0), (x + w + r, 0), (x + w + r, TIP), (x + w + k * b, b), (x + k * a, a), (x - l, TIP))


def hang(x, w, y, k, l=EXT, r=EXT):
    """The head of a diagonal that moves k to the right for each unit up."""
    return move(lean(x, w, -k, l, r), 0, y, 1, -1)


def stem(x, w, y0, y1):
    return box(x, y0, x + w, y1)


def pt(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def stroke(nodes, widths):
    """A curve [p, c, c, p, c, c, p...] drawn with a width at each p, butt ends."""
    left, right = [], []

    def normal(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = (dx * dx + dy * dy) ** 0.5
        return (-dy / n, dx / n)

    segs = [nodes[i:i + 4] for i in range(0, len(nodes) - 1, 3)]
    for i, (p0, c1, c2, p3) in enumerate(segs):
        n0, n1 = normal(p0, c1), normal(c2, p3)
        w0, w1 = widths[i] / 2, widths[i + 1] / 2
        chord = ((p3[0] - p0[0]) ** 2 + (p3[1] - p0[1]) ** 2) ** 0.5
        for side, out in ((1, left), (-1, right)):
            a = (p0[0] + side * n0[0] * w0, p0[1] + side * n0[1] * w0)
            b = (p3[0] + side * n1[0] * w1, p3[1] + side * n1[1] * w1)
            k = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 / chord
            q1 = (a[0] + (c1[0] - p0[0]) * k, a[1] + (c1[1] - p0[1]) * k)
            q2 = (b[0] + (c2[0] - p3[0]) * k, b[1] + (c2[1] - p3[1]) * k)
            out.append((a, q1, q2, b))
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(left[0][0])
    for a, q1, q2, b in left:
        pen.lineTo(a)
        pen.curveTo(q1, q2, b)
    for a, q1, q2, b in reversed(right):
        pen.lineTo(b)
        pen.curveTo(q2, q1, a)
    pen.closePath()
    p.simplify(fix_winding=True)
    return p


def slant(x0, y0, x1, y1, w):
    """A straight diagonal, w wide measured along the x axis."""
    return poly((x0, y0), (x0 + w, y0), (x1 + w, y1), (x1, y1))


def diamond(cx, cy, r):
    return poly((cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy))


# --- glyphs: name -> (shape, advance) -------------------------------------------------

G = {}


def arch(x0, x1, top=XH + OV, w=S):
    """From the right edge x0 of one stem over to a stem whose left edge is x1."""
    r = x1 + w
    a = x1 - (x1 - x0) * 0.16
    y = top - 215
    return d(f"M{r} 0 L{r} {y} C{r} {top - 70} {a + (r - a) * .62} {top} {a} {top} "
             f"C{a - 78} {top} {x0 + 34} {top - 48} {x0 - 6} {top - 118} L{x0 - 6} {top - 192} "
             f"C{x0 + 36} {top - 116} {a - 78} {top - 76} {a - 22} {top - 76} "
             f"C{a + 34} {top - 76} {x1} {top - 118} {x1} {y - 8} L{x1} 0 Z")


def dot(cx, y=710, r=70):
    return diamond(cx, y, r)


def lowercase():
    x = 74
    bowl = ring(46, -OV, 470, XH + OV, S + 2, 64)  # of d, q and g; turned for b and p
    n2 = x + S + 226
    nw = n2 + S + x
    G["n"] = add(stem(x, S, 0, XH), head(x, S, XH, r=0), foot(x, S), arch(x + S, n2), foot(n2, S)), nw
    G["h"] = add(stem(x, S, 0, ASC), head(x, S, ASC, r=0), foot(x, S), arch(x + S, n2), foot(n2, S)), nw
    G["u"] = add(turn(add(stem(x, S, 0, XH), arch(x + S, n2)), nw, XH), head(x, S, XH, r=0),
                 stem(n2, S, 0, XH), head(n2, S, XH, r=0), foot(n2, S, l=0)), nw
    m2, m3 = x + S + 204, x + 2 * S + 408
    G["m"] = add(stem(x, S, 0, XH), head(x, S, XH, r=0), foot(x, S), arch(x + S, m2), foot(m2, S),
                 arch(m2 + S, m3), foot(m3, S)), m3 + S + x
    r0, top = x + S, XH + OV
    G["r"] = add(stem(x, S, 0, XH), head(x, S, XH, r=0), foot(x, S, r=EXT + 14),
                 d(f"M{r0 - 6} {top - 112} C{r0 + 28} {top - 40} {r0 + 74} {top} {r0 + 132} {top} "
                   f"C{r0 + 160} {top} {r0 + 186} {top - 4} {r0 + 206} {top - 12} L{r0 + 206} {top - 158} "
                   f"L{r0 + 142} {top - 82} C{r0 + 70} {top - 78} {r0 + 24} {top - 128} {r0 - 6} {top - 206} Z")), 394

    dx = 396
    G["d"] = add(clip(bowl, 0, -50, dx + 40, 700), stem(dx, S, 0, ASC), head(dx, S, ASC, r=0), foot(dx, S, l=0)), 556
    G["q"] = add(clip(bowl, 0, -50, dx + 40, 700), stem(dx, S, DESC, XH), head(dx, S, XH, l=0), foot(dx, S, DESC)), 552
    b = turn(clip(bowl, 0, -50, dx + 40, 700), 556, XH)
    G["b"] = add(b, stem(x, S, 0, ASC), head(x, S, ASC, r=0)), 556
    G["p"] = add(b, stem(x, S, DESC, XH), head(x, S, XH, r=0), foot(x, S, DESC)), 556
    G["g"] = add(clip(bowl, 0, -50, dx + 40, 700), stem(dx, S, -10, XH), head(dx, S, XH, l=0),
                 d(f"M{dx + S} 0 C{dx + S} -160 400 -252 252 -252 C184 -252 118 -238 72 -212 L72 -78 "
                   f"L134 -160 C170 -174 208 -180 248 -180 C350 -180 {dx} -128 {dx} 0 Z")), 552

    G["o"] = ring(42, -OV, 506, XH + OV, S + 4, 62), 548
    G["a"] = add(d("M406 0 L406 356 C406 486 340 548 236 548 C172 548 116 530 78 502 L78 366 L136 450 "
                   "C164 468 194 476 226 476 C290 476 320 440 320 352 L320 0 Z"),
                 d("M334 326 C150 326 44 268 44 146 C44 46 112 -12 196 -12 C262 -12 312 22 334 74 L334 144 "
                   "C308 88 270 58 224 58 C170 58 134 92 134 152 C134 226 192 266 334 268 Z"),
                 foot(320, S, l=0)), 482
    G["c"] = d("M430 502 C388 534 338 548 286 548 C140 548 42 430 42 262 C42 96 138 -12 276 -12 "
               "C348 -12 402 14 442 64 L416 104 C380 74 344 60 300 60 C196 60 134 142 134 276 "
               "C134 402 190 478 282 478 C318 478 346 470 370 452 L430 366 Z"), 474
    G["e"] = sub(d("M474 258 L474 292 C474 452 392 548 264 548 C132 548 42 426 42 258 C42 92 140 -12 282 -12 "
                   "C358 -12 418 16 464 68 L440 106 C400 75 356 60 308 60 C202 60 136 136 134 258 Z"),
                 d("M137 314 L384 314 C382 420 338 484 262 484 C192 484 146 420 137 314 Z")), 512
    fx = 88
    G["f"] = add(stem(fx, S, 0, 580), foot(fx, S, r=EXT + 14), box(26, XH - T, 318, XH),
                 d(f"M{fx} 570 C{fx} 706 150 778 256 778 C296 778 330 770 356 756 L356 626 L298 704 "
                   f"C284 708 272 710 258 710 C200 710 {fx + S} 670 {fx + S} 570 Z")), 338
    i = add(stem(x + 8, S, 0, XH), head(x + 8, S, XH, r=0), foot(x + 8, S))
    G["dotlessi"] = i, 250
    G["i"] = add(i, dot(x + 8 + S / 2 - 4)), 250
    j = add(stem(92, S, -20, XH), head(92, S, XH, r=0),
            d(f"M{92 + S} 0 C{92 + S} -160 118 -252 8 -252 C-26 -252 -56 -246 -80 -234 L-80 -104 L-24 -178 "
              f"C70 -180 92 -120 92 0 Z"))
    G["dotlessj"] = j, 252
    G["j"] = add(j, dot(92 + S / 2 - 4)), 252
    G["k"] = add(stem(x, S, 0, ASC), head(x, S, ASC, r=0), foot(x, S),
                 poly((x + S - 4, 206), (x + S - 4, 290), (384, XH), (466, XH)), hang(384, 82, XH, .88, r=EXT - 8),
                 poly((226, 318), (300, 376), (502, 0), (412, 0)), lean(412, 90, -.56, l=EXT - 6, r=EXT - 4)), 548
    G["l"] = add(stem(x + 8, S, 0, ASC), head(x + 8, S, ASC, r=0), foot(x + 8, S)), 250
    G["s"] = add(stroke([(356, 480), (318, 506), (272, 518), (222, 518), (144, 518), (98, 474), (98, 408),
                         (98, 290), (350, 290), (350, 140), (350, 62), (290, 18), (204, 18),
                         (150, 18), (104, 32), (66, 62)], [56, 64, 88, 90, 64, 56]),
                 poly((372, 503), (388, 490), (388, 374), (322, 502)),
                 poly((49, 40), (34, 54), (34, 170), (104, 40))), 442
    G["t"] = add(d(f"M96 140 C96 38 144 -12 226 -12 C276 -12 318 6 348 40 L326 78 C302 64 282 58 260 58 "
                   f"C206 58 {96 + S} 86 {96 + S} 144 L{96 + S} {XH + 146} L96 {XH - 20} Z"),
                 box(26, XH - T, 326, XH)), 362
    G["v"] = add(poly((60, XH), (160, XH), (296, 116), (308, 0), (230, 0)),
                 poly((404, XH), (468, XH), (308, 0), (262, 0), (256, 80)),
                 hang(60, 100, XH, -.32), hang(404, 64, XH, .3)), 530
    G["w"] = add(poly((56, XH), (152, XH), (262, 130), (272, 0), (204, 0)),
                 poly((372, XH - 20), (430, XH - 20), (272, 0), (228, 0), (224, 80)),
                 poly((356, XH), (446, XH), (556, 130), (566, 0), (498, 0)),
                 poly((652, XH), (714, XH), (566, 0), (522, 0), (518, 80)),
                 hang(56, 96, XH, -.27, r=EXT - 8), hang(652, 62, XH, .27)), 772
    G["x"] = add(slant(396, 0, 64, XH, 102), slant(76, 0, 384, XH, 66),
                 hang(64, 102, XH, -.62, r=EXT - 8), hang(384, 66, XH, .57, r=EXT - 4),
                 lean(76, 66, .57, l=EXT - 4, r=EXT - 4), lean(396, 102, -.62, l=EXT - 8, r=EXT - 2)), 562
    G["y"] = add(poly((60, XH), (160, XH), (300, 130), (304, 20), (244, 0)),
                 d(f"M404 {XH} L468 {XH} L268 -120 C236 -206 190 -252 116 -252 C84 -252 58 -246 36 -234 L36 -104 "
                   "L96 -176 C150 -182 180 -160 204 -100 L246 6 Z"),
                 hang(60, 100, XH, -.34), hang(404, 64, XH, .3)), 530
    G["z"] = add(box(52, XH - T, 440, XH), box(40, 0, 448, T), slant(40, T, 336, XH - T, 104),
                 poly((52, XH), (52, XH - 160), (68, XH - 160), (122, XH - T)),
                 poly((448, 0), (448, 164), (432, 164), (376, T))), 490


def capitals():
    x = 82

    def bar(y, x0, x1):
        return box(x0, y - T / 2, x1, y + T / 2)

    def beak_down(xr, top, h=150):      # the triangle hanging from the end of a top bar
        return poly((xr, top), (xr, top - h), (xr - 16, top - h), (xr - 74, top - T), (xr - 74, top))

    def beak_up(xr, y, h=160):
        return poly((xr, y), (xr, y + h), (xr - 16, y + h), (xr - 78, y + T), (xr - 78, y))

    def tick(xr, y):                    # the triangle that ends a middle bar
        return poly((xr, y - 74), (xr, y + 74), (xr - 14, y + 74), (xr - 60, y), (xr - 14, y - 74))

    G["A"] = add(poly((66, 0), (134, 0), (352, 590), (376, CAP), (304, CAP)),
                 poly((304, CAP), (384, CAP), (640, 0), (532, 0), (316, 616)), box(170, 206, 490, 206 + T),
                 lean(66, 68, .36), lean(532, 108, -.36, r=EXT - 2)), 706
    G["B"] = add(stem(x, C, 0, CAP), box(x, CAP - T, 330, CAP), box(x, 0, 350, T), box(x, 356, 340, 356 + T),
                 clip(ring(120, 356, 540, CAP, C, T), 320, 300, 700, 800),
                 clip(ring(110, 0, 588, 356 + T, C + 4, T), 330, -20, 700, 500),
                 head(x, C, CAP, r=0), foot(x, C, r=0)), 634
    G["C"] = d("M600 664 C548 706 480 726 404 726 C188 726 44 576 44 354 C44 132 184 -12 390 -12 "
               "C484 -12 560 20 616 82 L588 122 C534 78 478 58 412 58 C246 58 150 170 150 366 "
               "C150 552 244 656 398 656 C446 656 488 644 524 620 L600 502 Z"), 652
    G["D"] = add(stem(x, C, 0, CAP), box(x, CAP - T - 2, 330, CAP), box(x, 0, 330, T + 2),
                 clip(ring(-20, 0, 662, CAP, C + 8, T + 2), 318, -20, 800, 800),
                 head(x, C, CAP, r=0), foot(x, C, r=0)), 706
    e = add(stem(x, C, 0, CAP), box(x, CAP - T, 530, CAP), bar(376, x, 430), tick(446, 376), beak_down(530, CAP),
            head(x, C, CAP, r=0))
    G["E"] = add(e, box(x, 0, 548, T), beak_up(552, 0), foot(x, C, r=0)), 594
    G["F"] = add(e, foot(x, C, r=EXT + 14)), 564
    G["G"] = add(d("M612 664 C560 706 488 726 408 726 C190 726 44 576 44 354 C44 132 184 -12 396 -12 "
                   "C484 -12 564 14 626 60 L626 300 L528 300 L528 94 C492 70 454 58 408 58 C246 58 150 170 150 366 "
                   "C150 552 246 656 402 656 C452 656 496 644 534 620 L612 502 Z"),
                 head(528, 98, 330, l=EXT + 10, r=EXT - 4)), 704
    hx = 530
    G["H"] = add(stem(x, C, 0, CAP), stem(hx, C, 0, CAP), bar(376, x, hx + 20), foot(x, C), head(x, C, CAP),
                 foot(hx, C), head(hx, C, CAP)), hx + C + x
    G["I"] = add(stem(x, C, 0, CAP), foot(x, C), head(x, C, CAP)), 2 * x + C
    G["J"] = add(d("M250 714 L250 190 C250 44 176 -30 44 -30 C6 -30 -22 -22 -44 -10 L-44 128 L22 42 "
                   "C116 34 154 84 154 196 L154 714 Z"), head(154, C, CAP)), 326
    G["J"] = move(G["J"][0], 34), 356
    G["K"] = add(stem(x, C, 0, CAP), foot(x, C), head(x, C, CAP),
                 poly((x + C - 4, 268), (x + C - 4, 362), (500, CAP), (590, CAP)), hang(500, 90, CAP, .86, r=EXT - 6),
                 poly((272, 410), (352, 486), (646, 0), (540, 0)), lean(540, 106, -.62, l=EXT - 6, r=EXT - 4)), 690
    G["L"] = add(stem(x, C, 0, CAP), box(x, 0, 520, T), beak_up(528, 0, 176), foot(x, C, r=0), head(x, C, CAP)), 562
    mx = 698
    G["M"] = add(stem(x + 6, 66, 0, CAP), stem(mx, C, 0, CAP), foot(x + 6, 66), foot(mx, C),
                 poly((x, CAP), (x + 106, CAP), (446, 196), (450, 60), (394, 60)),
                 poly((mx + 20, CAP), (mx - 32, CAP), (400, 60), (450, 60), (mx + 20, 640)),
                 head(x + 6, 66, CAP, r=0), head(mx, C, CAP, l=0)), mx + C + x
    nx = 560
    G["N"] = add(stem(x + 6, 64, 0, CAP), stem(nx, 64, 0, CAP), foot(x + 6, 64), head(nx, 64, CAP),
                 poly((x, CAP), (x + 112, CAP), (nx + 64, 90), (nx + 64, 0), (nx + 14, 0), (x + 40, 620)),
                 head(x + 6, 64, CAP, r=0)), nx + 64 + x
    G["O"] = ring(44, -OV, 710, CAP + OV, C + 10, 64), 754
    pb = clip(ring(100, 300, 560, CAP, C + 2, T), 326, 200, 700, 800)
    G["P"] = add(stem(x, C, 0, CAP), box(x, CAP - T, 334, CAP), box(x, 300, 334, 300 + T), pb,
                 head(x, C, CAP, r=0), foot(x, C, r=EXT + 14)), 600
    G["Q"] = add(G["O"][0], d("M330 36 C420 40 470 -40 540 -112 C590 -164 660 -182 734 -160 L734 -98 "
                              "C660 -110 620 -80 580 -30 L520 44 Z")), 754
    G["R"] = add(stem(x, C, 0, CAP), box(x, CAP - T, 334, CAP), box(x, 326, 334, 326 + T),
                 clip(ring(100, 326, 556, CAP, C + 2, T), 326, 200, 700, 800), head(x, C, CAP, r=0), foot(x, C),
                 poly((306, 350), (404, 366), (628, 0), (524, 0)), lean(524, 104, -.617, l=EXT - 8, r=EXT - 8)), 668
    G["S"] = add(stroke([(486, 636), (430, 676), (366, 694), (300, 694), (184, 694), (112, 636), (112, 540),
                         (112, 376), (480, 392), (480, 184), (480, 78), (396, 20), (272, 20),
                         (190, 20), (126, 42), (72, 88)], [60, 68, 100, 104, 68, 60]),
                 poly((504, 660), (520, 646), (520, 500), (440, 652)),
                 poly((52, 65), (36, 80), (36, 228), (116, 64))), 582
    G["T"] = add(stem(268, C, 0, CAP), foot(268, C, l=EXT + 10, r=EXT + 10), box(34, CAP - T, 598, CAP),
                 beak_down(598, CAP, 168), move(beak_down(598, CAP, 168), 632, 0, -1, 1)), 632
    G["U"] = add(d("M170 714 L170 250 C170 118 230 62 350 62 C474 62 538 124 538 254 L538 714 L602 714 L602 246 "
                   "C602 74 506 -12 336 -12 C164 -12 74 72 74 240 L74 714 Z"), head(74, C, CAP), head(538, 64, CAP)), 682
    G["V"] = add(poly((58, CAP), (168, CAP), (368, 142), (388, 0), (308, 0)),
                 poly((566, CAP), (634, CAP), (388, 0), (336, 0), (328, 84)),
                 hang(58, 110, CAP, -.35), hang(566, 68, CAP, .345, r=EXT - 4)), 694
    G["W"] = add(poly((54, CAP), (162, CAP), (316, 156), (330, 0), (256, 0)),
                 poly((492, CAP - 30), (552, CAP - 30), (330, 0), (284, 0), (276, 90)),
                 poly((470, CAP), (572, CAP), (726, 156), (740, 0), (666, 0)),
                 poly((884, CAP), (950, CAP), (740, 0), (694, 0), (686, 90)),
                 hang(54, 108, CAP, -.28), hang(884, 66, CAP, .29, r=EXT - 2)), 1008
    G["X"] = add(slant(506, 0, 72, CAP, 114), slant(80, 0, 496, CAP, 70),
                 hang(72, 114, CAP, -.61, r=EXT - 4), hang(496, 70, CAP, .58, r=EXT - 4),
                 lean(80, 70, .58, l=EXT - 2, r=EXT - 2), lean(506, 114, -.61, l=EXT - 4, r=EXT - 8)), 700
    G["Y"] = add(stem(282, C, 0, 330), foot(282, C, l=EXT + 8, r=EXT + 8),
                 poly((52, CAP), (164, CAP), (356, 372), (378, 300), (282, 300)),
                 poly((532, CAP), (604, CAP), (378, 312), (310, 300), (318, 366)),
                 hang(52, 112, CAP, -.56, r=EXT - 4), hang(532, 72, CAP, .55, r=EXT - 8)), 654
    G["Z"] = add(box(62, CAP - T, 566, CAP), box(44, 0, 578, T), slant(44, T, 448, CAP - T, 118),
                 move(beak_down(566, CAP, 168), 628, 0, -1, 1), beak_up(582, 0, 176)), 624


FIG = 572  # every figure is as wide: numbers line up in a column


def figures():
    h = CAP
    G["zero"] = ring(46, -OV, 526, h + OV, S + 6, 60), FIG
    G["one"] = add(stem(252, 90, 0, h), foot(252, 90, l=96, r=96),
                   poly((342, h), (252, h), (112, h - 74), (112, h - 126), (256, h - 96))), FIG
    G["two"] = add(d("M70 0 L70 62 L296 292 C376 374 404 432 404 506 C404 600 354 658 264 658 C234 658 206 652 182 638 "
                     "L92 516 L92 676 C146 710 208 726 276 726 C412 726 498 646 498 520 C498 424 450 348 350 254 "
                     "L160 72 L160 0 Z"), box(70, 0, 508, 74),
                  poly((512, 0), (512, 186), (496, 186), (428, 72), (428, 0))), FIG
    G["three"] = add(d("M88 682 C140 712 200 726 266 726 C396 726 474 660 474 552 C474 470 428 412 342 386 "
                       "C446 368 502 304 502 206 C502 66 402 -12 236 -12 C172 -12 114 0 62 26 L62 180 L142 72 "
                       "C170 60 202 54 236 54 C344 54 406 110 406 206 C406 298 346 348 236 348 L188 348 L188 412 L230 412 "
                       "C328 412 382 462 382 546 C382 618 338 660 260 660 C226 660 196 654 168 640 L88 536 Z")), FIG
    G["four"] = add(poly((336, h), (426, h), (426, 0), (336, 0)), box(34, 172, 540, 240),
                    poly((34, 172), (34, 236), (336, h), (426, h), (352, 610), (114, 236), (114, 200)),
                    foot(336, 90, l=70, r=66)), FIG
    G["five"] = add(d("M106 714 L470 714 L470 640 L180 640 L168 436 C196 446 228 450 262 450 C412 450 506 366 506 228 "
                      "C506 80 402 -12 238 -12 C174 -12 116 0 66 26 L66 180 L146 72 C172 60 204 54 238 54 "
                      "C346 54 410 118 410 222 C410 326 348 384 236 384 C184 384 136 376 90 360 Z"),
                    poly((470, 714), (486, 714), (486, 562), (470, 562), (408, 640))), FIG
    six = add(ring(54, -OV, 524, 446, S + 6, 58),
              d("M54 230 C54 480 186 664 420 730 L440 676 C258 610 152 462 146 262 Z"))
    G["six"] = six, FIG
    G["nine"] = turn(six, FIG, h), FIG
    G["seven"] = add(box(60, h - 74, 516, h), poly((414, h - 66), (516, h - 66), (516, h - 90), (286, 0), (180, 0)),
                     poly((60, h), (60, h - 184), (76, h - 184), (144, h - 72), (144, h))), FIG
    G["eight"] = add(ring(84, 356, 488, h + OV, S - 4, 56), ring(50, -OV, 522, 412, S + 4, 58)), FIG


def punctuation():
    r = 74
    dotp = diamond(0, r - 8, r)
    comma = add(dotp, poly((r, r - 8), (-6, -138), (-52, -112), (-16, -8)))
    G["period"] = move(dotp, 122), 244
    G["comma"] = move(comma, 122), 244
    G["colon"] = add(move(dotp, 130), move(dotp, 130, 384)), 260
    G["semicolon"] = add(move(comma, 130), move(dotp, 130, 384)), 260
    G["ellipsis"] = add(*(move(dotp, 122 + 244 * k) for k in range(3))), 732
    G["periodcentered"] = move(dotp, 122, 230), 244
    G["bullet"] = diamond(190, 330, 130), 380
    wedge = poly((-52, CAP + 10), (52, CAP + 10), (24, 214), (-24, 214))
    G["exclam"] = add(move(wedge, 140), move(dotp, 140)), 280
    G["exclamdown"] = turn(G["exclam"][0], 280, XH), 280
    q = add(d("M66 684 C114 712 168 726 226 726 C346 726 422 654 422 546 C422 456 372 400 306 352 C268 324 254 302 254 262 "
              "L254 214 L188 214 L188 270 C188 334 214 370 262 412 C310 454 332 490 332 542 C332 616 292 660 220 660 "
              "C190 660 164 654 142 640 L66 520 Z"), move(dotp, 221))
    G["question"] = q, 466
    G["questiondown"] = turn(q, 466, XH), 466
    tick = poly((-42, CAP + 10), (42, CAP + 10), (16, 462), (-16, 462))
    G["quotesingle"] = move(tick, 110), 220
    G["quotedbl"] = add(move(tick, 110), move(tick, 260)), 370
    lq = turn(move(comma, 0), 0, 0)
    G["quoteright"] = move(comma, 122, CAP - 126), 244
    G["quoteleft"] = move(lq, 122, CAP - 124), 244
    G["quotedblright"] = add(move(comma, 122, CAP - 126), move(comma, 312, CAP - 126)), 434
    G["quotedblleft"] = add(move(lq, 122, CAP - 124), move(lq, 312, CAP - 124)), 434
    G["quotesinglbase"] = G["comma"]
    G["quotedblbase"] = add(move(comma, 122), move(comma, 312)), 434
    G["hyphen"] = box(44, 222, 292, 222 + 68), 336
    G["endash"] = box(30, 226, 502, 226 + 60), 532
    G["emdash"] = box(30, 226, 902, 226 + 60), 932
    G["underscore"] = box(0, -130, 460, -130 + 56), 460
    G["slash"] = slant(20, -60, 306, CAP + 30, 70), 396
    G["backslash"] = slant(306, -60, 20, CAP + 30, 70), 396
    G["bar"] = box(140, DESC, 140 + 62, ASC), 342
    par = d("M296 790 C150 690 74 506 74 280 C74 54 150 -130 296 -230 L318 -190 C220 -90 166 80 166 280 "
            "C166 480 220 650 318 750 Z")
    G["parenleft"] = par, 344
    G["parenright"] = move(par, 344, 0, -1, 1), 344
    brk = add(stem(96, 74, -220, 780), box(96, 780 - T, 300, 780), box(96, -220, 300, -220 + T))
    G["bracketleft"] = brk, 336
    G["bracketright"] = move(brk, 336, 0, -1, 1), 336
    brc = add(d("M330 780 C200 780 150 730 150 620 L150 420 C150 350 120 312 40 306 L40 254 C120 248 150 210 150 140 "
                "L150 -60 C150 -170 200 -220 330 -220 L330 -164 C256 -164 228 -136 228 -58 L228 140 "
                "C228 214 200 258 142 280 C200 302 228 346 228 420 L228 618 C228 696 256 724 330 724 Z"))
    G["braceleft"] = brc, 366
    G["braceright"] = move(brc, 366, 0, -1, 1), 366
    G["plus"] = add(box(50, 327, 522, 391), box(254, 123, 318, 595)), FIG
    G["minus"] = box(50, 327, 522, 391), FIG
    G["equal"] = add(box(50, 226, 522, 288), box(50, 430, 522, 492)), FIG
    lt = poly((520, 112), (520, 184), (142, 359), (520, 534), (520, 606), (52, 390), (52, 328))
    G["less"] = lt, FIG
    G["greater"] = move(lt, FIG, 0, -1, 1), FIG
    x = add(poly((86, 184), (130, 140), (486, 534), (442, 578)), poly((130, 578), (86, 534), (442, 140), (486, 184)))
    G["multiply"] = x, FIG
    G["divide"] = add(box(50, 327, 522, 391), diamond(286, 540, 66), diamond(286, 178, 66)), FIG
    G["asciitilde"] = d("M54 300 L54 372 C98 420 142 440 190 440 C290 440 324 348 398 348 C442 348 480 372 518 416 "
                        "L518 342 C476 296 434 276 386 276 C284 276 250 368 178 368 C132 368 94 344 54 300 Z"), FIG
    G["asciicircum"] = poly((54, 320), (128, 320), (286, 640), (444, 320), (518, 320), (318, 714), (254, 714)), FIG
    star = poly((-30, 0), (30, 0), (46, 190), (0, 226), (-46, 190))
    arms = []
    for c, s in ((1, 0), (.309, .951), (-.809, .588), (-.809, -.588), (.309, -.951)):
        p = pathops.Path()
        star.draw(TransformPen(p.getPen(), (c, s, -s, c, 236, 520)))
        arms.append(p)
    G["asterisk"] = add(*arms), 472
    G["numbersign"] = add(slant(130, 0, 240, CAP, 64), slant(360, 0, 470, CAP, 64), box(36, 440, 608, 500),
                          box(16, 212, 588, 272)), 624
    pc = ring(34, 330, 354, CAP + OV, 70, 50)
    G["percent"] = add(pc, turn(pc, 820, CAP), slant(196, 0, 556, CAP, 66)), 820
    G["ampersand"] = add(sub(stroke([(700, 420), (668, 200), (520, 20), (278, 20), (140, 20), (92, 100), (92, 190),
                                 (92, 380), (442, 380), (442, 560), (442, 650), (390, 696), (312, 696),
                                 (230, 696), (184, 646), (184, 566), (184, 400), (440, 200), (706, -24)],
                                [54, 62, 92, 80, 58, 82, 104]),
                             box(560, -200, 900, 0)), move(hang(666, 60, 0, .1, l=66, r=48), 0, 446)), 780
    outer = sub(ring(40, -170, 890, 700, 62, 54), poly((620, 40), (900, 40), (900, -200), (620, -200)))
    G["at"] = add(outer, ring(262, 72, 610, 470, 76, 56),
                  d("M566 468 L648 468 L624 190 C620 132 640 104 684 104 C764 104 828 180 828 300 L886 290 "
                    "C886 130 794 44 672 44 C590 44 546 86 548 160 Z")), 930
    G["grave"] = move(MARKS["gravecomb"], 170), 340
    s, w = G["S"]
    G["dollar"] = add(move(s, -5, 0), box(258, CAP - 40, 314, CAP + 90), box(258, -96, 314, 60)), FIG
    G["Euro"] = add(move(G["C"][0], 62, 0, .82, 1), box(20, 404, 440, 458), box(20, 262, 420, 316)), FIG
    G["uni20BA"] = add(stem(176, 90, 0, CAP), head(176, 90, CAP),
                       d("M176 0 L230 0 C420 0 528 116 528 306 L440 306 C436 150 366 74 262 66 L176 66 Z"),
                       poly((60, 276), (60, 338), (420, 500), (420, 438)), poly((60, 416), (60, 478), (420, 640), (420, 578))), FIG
    G["sterling"] = add(d("M150 60 C196 120 206 190 190 300 C160 440 150 480 150 540 C150 660 230 726 350 726 "
                          "C412 726 462 710 500 680 L500 534 L432 640 C406 654 380 660 350 660 C284 660 244 620 244 540 "
                          "C244 470 280 400 280 280 C280 180 256 120 210 60 Z"), box(56, 330, 420, 386), box(60, 0, 500, 70),
                        poly((516, 0), (516, 180), (500, 180), (440, 70), (440, 0))), FIG
    G["yen"] = add(move(G["Y"][0], -26, 0, .95, 1), box(110, 210, 462, 258), box(110, 316, 462, 364)), FIG
    gl = poly((250, 60), (306, 100), (150, 270), (306, 440), (250, 480), (52, 300), (52, 240))
    G["guilsinglleft"] = gl, 340
    G["guilsinglright"] = move(gl, 340, 0, -1, 1), 340
    G["guillemotleft"] = add(gl, move(gl, 220)), 560
    G["guillemotright"] = move(G["guillemotleft"][0], 560, 0, -1, 1), 560
    G["degree"] = ring(50, 420, 356, CAP + OV, 62, 56), 406


# Marks are drawn around x = 0 for a lowercase letter: above ones over XH, below ones under 0.
def marks():
    up = CAP - 80
    dia = poly((-120, up), (-66, up), (0, up + 82), (66, up), (120, up), (34, up + 140), (-34, up + 140))
    return {
        "gravecomb": poly((-120, up + 140), (-22, up + 140), (62, up - 4), (12, up - 4)),
        "acutecomb": poly((120, up + 140), (22, up + 140), (-62, up - 4), (-12, up - 4)),
        "circumflex": dia,
        "caron": move(dia, 0, 2 * up + 140, 1, -1),
        "tilde": move(d("M-142 0 L-142 50 C-112 96 -80 114 -44 114 C4 114 28 58 70 58 C96 58 118 74 142 108 L142 56 "
                        "C114 12 84 -6 48 -6 C0 -6 -24 50 -64 50 C-92 50 -116 32 -142 0 Z"), 0, up + 14),
        "macron": box(-126, up + 24, 126, up + 82),
        "breve": d(f"M-124 {up + 136} C-120 {up + 34} -72 {up - 14} 0 {up - 14} C72 {up - 14} 120 {up + 34} 124 {up + 136} "
                   f"L62 {up + 136} C56 {up + 84} 36 {up + 56} 0 {up + 56} C-36 {up + 56} -56 {up + 84} -62 {up + 136} Z"),
        "dotabove": diamond(0, 710, 70),
        "dieresis": add(diamond(-94, 710, 66), diamond(94, 710, 66)),
        "ring": ring(-86, up - 26, 86, up + 146, 46, 44),
        "dblacute": add(poly((12, up + 140), (-72, up + 140), (-134, up - 4), (-88, up - 4)),
                        poly((158, up + 140), (74, up + 140), (12, up - 4), (58, up - 4))),
        "hook": d(f"M-58 {up + 118} C-34 {up + 140} -8 {up + 150} 20 {up + 150} C64 {up + 150} 90 {up + 126} 90 {up + 88} "
                  f"C90 {up + 34} 34 {up + 34} 34 {up - 10} L-20 {up - 10} C-20 {up + 58} 30 {up + 54} 30 {up + 86} "
                  f"C30 {up + 98} 20 {up + 104} 4 {up + 104} C-14 {up + 104} -32 {up + 96} -46 {up + 82} Z"),
        "dotbelow": diamond(0, -122, 66),
        "cedilla": d("M-26 20 L38 20 L20 -44 C78 -48 110 -80 110 -128 C110 -194 56 -234 -22 -234 C-56 -234 -86 -228 -110 -216 "
                     "L-96 -168 C-74 -178 -50 -184 -26 -184 C18 -184 42 -164 42 -132 C42 -98 10 -84 -54 -84 Z"),
        "commabelow": poly((-44, -76), (60, -76), (4, -244), (-46, -226)),
        "ogonek": d("M28 6 C-40 -40 -66 -86 -66 -136 C-66 -194 -26 -230 36 -230 C62 -230 86 -224 106 -212 L96 -166 "
                    "C82 -174 68 -178 54 -178 C24 -178 8 -160 8 -128 C8 -88 36 -46 90 6 Z"),
        "macronbelow": box(-126, -150, 126, -94),
        "horn": d("M-40 -86 L-40 -30 C16 -24 40 2 36 60 L104 60 C110 -36 62 -84 -40 -86 Z"),
    }


MARKS = marks()
COMBINING = {
    0x300: "gravecomb", 0x301: "acutecomb", 0x302: "circumflex", 0x303: "tilde", 0x304: "macron", 0x306: "breve",
    0x307: "dotabove", 0x308: "dieresis", 0x309: "hook", 0x30A: "ring", 0x30B: "dblacute", 0x30C: "caron",
    0x31B: "horn", 0x323: "dotbelow", 0x326: "commabelow", 0x327: "cedilla", 0x328: "ogonek", 0x331: "macronbelow",
}
BELOW = {"dotbelow", "cedilla", "commabelow", "ogonek", "macronbelow"}
# Where a mark's middle goes when it is not the middle of the letter.
AXIS = {"a": 232, "d": 400, "h": 118, "b": 118, "k": 118, "l": 125, "i": 121, "dotlessi": 121, "dotlessj": 131, "j": 131,
        "t": 150, "E": 320, "F": 320, "L": 130, "J": 202, "R": 320, "P": 320, "B": 320, "D": 330, "r": 214, "f": 220, "g": 262, "y": 270,
        "G": 392, "C": 392, "c": 276}
FOOT_AXIS = {"a": 372, "e": 330, "A": 588, "E": 470, "i": 125, "I": 130, "u": 440, "U": 350, "l": 125, "L": 320, "d": 280,
             "h": 280, "b": 300, "k": 310, "r": 118, "t": 226, "R": 370, "f": 131}


def composed():
    """Every accented Latin letter whose base and marks are drawn here."""
    names = {ch: ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"}
    out = {}
    for cp in [*range(0xC0, 0x250), *range(0x1E00, 0x1F00)]:
        nfd = unicodedata.normalize("NFD", chr(cp))
        base, combining = nfd[0], [ord(c) for c in nfd[1:]]
        if not combining or base not in names or any(c not in COMBINING for c in combining):
            continue
        name = names[base]
        kinds = [COMBINING[c] for c in combining]
        if base in "ij" and any(k not in BELOW for k in kinds):
            name = "dotless" + base
        shape, adv = G[name]
        top = 0
        for kind in kinds:
            mark = MARKS[kind]
            if chr(cp) in "ďľťĽ":                    # a caron beside a tall letter is an apostrophe
                px = {"ď": 566, "ľ": 244, "ť": 346, "Ľ": 330}[chr(cp)]
                shape = add(shape, move(poly((-34, ASC), (46, ASC), (2, 560), (-34, 560)), px + 20))
                adv += {"ď": 84, "ľ": 72, "ť": 56, "Ľ": 0}[chr(cp)]
                continue
            if chr(cp) == "ģ":                       # its comma turns over and goes on top
                shape = add(shape, move(turn(MARKS["commabelow"], 0, 0), AXIS["g"], 500))
                continue
            if kind == "horn":
                x1 = {"o": 440, "u": 474, "O": 640, "U": 612}[base]
                shape = add(shape, move(mark, x1 + 30, (XH if base in "ou" else CAP) + 24))
                continue
            if kind in BELOW:
                if kind == "cedilla" and base in "GKLNRgklnr":
                    mark = MARKS["commabelow"]        # Latvian letters: named cedilla, drawn as a comma
                axis = FOOT_AXIS.get(name if len(name) == 1 else name[-1], adv / 2 if base not in "cCsS" else adv / 2 + 6)
                shape = add(shape, move(mark, axis, DESC if base in "gpqyj" and kind != "ogonek" else 0))
                continue
            tall = base.isupper() or base in "bdfhklt"
            lift = (CAP if base.isupper() else ASC) - XH - 6 if tall else 0
            shape = add(shape, move(mark, AXIS.get(name, adv / 2), lift + top))
            b = mark.bounds
            top += b[3] - b[1] + 26
        out[cp] = (shape, adv)
    return out


SPECIAL = {  # letters that are not a base and a mark
    0xC6: "AE", 0xE6: "ae", 0x152: "OE", 0x153: "oe", 0xD8: "Oslash", 0xF8: "oslash", 0xDF: "germandbls",
    0xD0: "Eth", 0x110: "Eth", 0x111: "dcroat", 0x141: "Lslash", 0x142: "lslash", 0x126: "Hbar", 0x127: "hbar",
    0xDE: "Thorn", 0xFE: "thorn", 0xF0: "eth", 0x166: "Tbar", 0x167: "tbar", 0x131: "dotlessi", 0x237: "dotlessj",
}


def special():
    G["AE"] = add(poly((40, 0), (110, 0), (420, 640), (420, CAP), (370, CAP)), box(190, 206, 480, 206 + T),
                  move(G["E"][0], 330), lean(40, 70, .48)), 924
    G["ae"] = add(clip(G["a"][0], 0, -50, 404, 700), move(G["e"][0], 278)), 790
    G["OE"] = add(clip(ring(44, 0, 710, CAP, C + 10, T), 0, -50, 440, 800), move(G["E"][0], 336)), 930
    G["oe"] = add(G["o"][0], move(G["e"][0], 370)), 882
    G["Oslash"] = add(G["O"][0], slant(100, -40, 590, CAP + 40, 64)), 754
    G["oslash"] = add(G["o"][0], slant(66, -46, 420, XH + 46, 62)), 548
    G["germandbls"] = add(d("M74 0 L74 566 C74 700 158 778 288 778 C406 778 482 716 482 622 C482 544 430 502 392 466 "
                            "C356 432 366 406 420 368 C494 316 536 266 536 176 C536 60 462 -12 344 -12 C306 -12 276 -6 250 6 "
                            "L250 140 L314 58 C404 48 448 92 448 160 C448 222 410 258 350 302 C262 366 254 434 324 498 "
                            "C368 538 394 566 394 618 C394 676 354 710 288 710 C204 710 160 656 160 560 L160 0 Z"),
                          foot(74, S, r=0)), 578
    G["Eth"] = add(G["D"][0], box(20, 340, 360, 340 + T)), 706
    G["dcroat"] = add(G["d"][0], box(300, 630, 556, 630 + 50)), 556
    G["Lslash"] = add(G["L"][0], poly((14, 262), (14, 332), (330, 486), (330, 416))), 562
    G["lslash"] = add(G["l"][0], poly((14, 304), (14, 370), (236, 484), (236, 418))), 250
    G["Hbar"] = add(G["H"][0], box(20, 530, 688, 530 + 52)), G["H"][1]
    G["hbar"] = add(G["h"][0], box(16, 630, 290, 630 + 50)), G["h"][1]
    G["Thorn"] = add(stem(82, C, 0, CAP), foot(82, C), head(82, C, CAP), box(82, 560 - T, 334, 560), box(82, 146, 334, 146 + T),
                     clip(ring(100, 146, 560, 560, C + 2, T), 326, 100, 700, 800)), 600
    G["thorn"] = add(G["p"][0], stem(74, S, DESC, ASC), head(74, S, ASC, r=0)), 556
    G["eth"] = add(ring(42, -OV, 506, 470, S + 4, 60),
                   d("M506 230 C506 480 380 690 170 790 L134 738 C300 650 400 480 414 260 Z"),
                   poly((130, 590), (150, 544), (430, 690), (410, 736))), 548
    G["Tbar"] = add(G["T"][0], box(150, 340, 482, 340 + 54)), 632
    G["tbar"] = add(G["t"][0], box(26, 270, 310, 270 + 50)), 362


NAMES = {  # the drawn ASCII and general punctuation
    " ": None, "!": "exclam", '"': "quotedbl", "#": "numbersign", "$": "dollar", "%": "percent", "&": "ampersand",
    "'": "quotesingle", "(": "parenleft", ")": "parenright", "*": "asterisk", "+": "plus", ",": "comma", "-": "hyphen",
    ".": "period", "/": "slash", ":": "colon", ";": "semicolon", "<": "less", "=": "equal", ">": "greater",
    "?": "question", "@": "at", "[": "bracketleft", "\\": "backslash", "]": "bracketright", "^": "asciicircum",
    "_": "underscore", "`": "grave", "{": "braceleft", "|": "bar", "}": "braceright", "~": "asciitilde",
    "¡": "exclamdown", "¿": "questiondown", "«": "guillemotleft", "»": "guillemotright", "·": "periodcentered",
    "×": "multiply", "÷": "divide", "°": "degree", "£": "sterling", "¥": "yen", "€": "Euro", "₺": "uni20BA",
    "–": "endash", "—": "emdash", "‘": "quoteleft", "’": "quoteright", "‚": "quotesinglbase", "“": "quotedblleft",
    "”": "quotedblright", "„": "quotedblbase", "…": "ellipsis", "•": "bullet", "‹": "guilsinglleft",
    "›": "guilsinglright", "−": "minus", "\u2010": "hyphen", "\u2011": "hyphen", "\u00ad": "hyphen",
}
NAMES.update(zip("0123456789", "zero one two three four five six seven eight nine".split()))


# --- the font ---------------------------------------------------------------------------

def glyf(shape):
    shape = pathops.Path(shape)
    shape.simplify(fix_winding=True, keep_starting_points=False)
    pen = TTGlyphPen(None)
    # TrueType outer contours run clockwise; pathops makes them counter-clockwise.
    shape.draw(Cu2QuPen(pen, 0.6, reverse_direction=True))
    return pen.glyph()


# Pairs whose shapes leave a hole between them: (left letters, right letters, units).
KERN = [
    ("AÀÁÂÃÄÅĂĀĄ", "VWYTÝŸŤŢȚ", -70), ("VWYÝŸ", "AÀÁÂÃÄÅĂĀĄ", -70), ("TŤŢȚ", "AÀÁÂÃÄÅĂĀĄ", -64),
    ("TŤŢȚ", "aceoqsuyrmnpgzdöôóòüûúùşéèêëâáàçğ", -58), ("VYÝŸ", "aceoqdgsöôóòşéèêëâáàçğu", -48),
    ("W", "aceoqdgsöôóòşéèêëâáàçğu", -30), ("P", "AÀÁÂÃÄÅĂĀĄ", -72), ("PTVWYF", ".,…", -96),
    ("LĹŁ", "TVWYÝŸ", -64), ("LĹŁA", "’”\"'", -80), ("F", "aeoAÀÁÂÃÄÅöâ", -34), ("vwy", ".,…", -56), ("r", ".,…", -58),
    ("AÀÁÂÃÄÅ", "vwy", -34), ("RK", "TVWYvwy", -24), ("’", "sşS", -40),
]


def build(out):
    source = os.path.join(FONTS, "NotoSans-Regular.ttf")
    lowercase()
    capitals()
    figures()
    punctuation()
    special()
    ours = {ord(ch): G[name] for ch, name in NAMES.items() if name}
    ours.update({ord(ch): G[ch] for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"})
    ours.update({cp: G[name] for cp, name in SPECIAL.items()})
    ours.update(composed())
    ours[0x20] = ours[0xA0] = (pathops.Path(), 250)

    font = TTFont(source)
    before = set(font.getBestCmap())
    opts = subset.Options(hinting=False, layout_features=["kern", "mark", "mkmk", "ccmp", "locl"], notdef_outline=True,
                          name_IDs=["*"], legacy_kern=False)
    sub_ = subset.Subsetter(opts)
    sub_.populate(unicodes=[cp for cp in font.getBestCmap() if cp not in ours])
    sub_.subset(font)

    order = font.getGlyphOrder()
    glyphs, hmtx = font["glyf"], font["hmtx"]
    names, new = {}, {}
    for cp in sorted(ours):
        shape, adv = ours[cp]
        g = glyf(shape)
        name = f"kilim.{cp:04X}"
        new[name] = (g, round(adv))
        names[cp] = name
    font.setGlyphOrder(order + list(new))
    for name, (g, adv) in new.items():
        glyphs[name] = g
        g.recalcBounds(glyphs)
        hmtx[name] = (adv, getattr(g, "xMin", 0) if g.numberOfContours else 0)
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap.update({cp: n for cp, n in names.items() if cp <= 0xFFFF})
    kerning(font, names)
    missing = before - set(font.getBestCmap())
    assert not missing, f"Noto Sans has these and the new font does not: {sorted(map(hex, missing))}"

    for rec in list(font["name"].names):
        font["name"].removeNames(nameID=rec.nameID)
    for nid, text in {
        0: "Copyright 2026 The kilim authors (https://github.com/Tuntii/kilim). Greek, Cyrillic and symbols: "
           "Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic)",
        1: FAMILY, 2: "Regular", 3: f"{VERSION};KilimSerif-Regular", 4: FAMILY, 5: f"Version {VERSION}",
        6: "KilimSerif-Regular",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        14: "https://openfontlicense.org",
    }.items():
        font["name"].setName(text, nid, 3, 1, 0x409)
        font["name"].setName(text, nid, 1, 0, 0)
    font["head"].fontRevision = float(VERSION)
    # Fixed dates: the same source gives the same file.
    font["head"].created = font["head"].modified = 3849984000
    font.recalcTimestamp = False
    o = font["OS/2"]
    o.panose.bSerifStyle = 11      # triangle serifs
    o.achVendID = "KILM"
    o.xAvgCharWidth = round(sum(a for a, _ in hmtx.metrics.values()) / len(hmtx.metrics))
    font.save(out)
    return font


def kerning(font, names):
    pairs = {}
    for left, right, value in KERN:
        for a in left:
            for b in right:
                if ord(a) in names and ord(b) in names:
                    pairs.setdefault((names[ord(a)], names[ord(b)]), value)
    builder = PairPosBuilder(font, None)
    for (a, b), value in sorted(pairs.items()):
        v = ValueRecord()
        v.XAdvance = value
        builder.addGlyphPair(None, a, v, b, None)
    lookup = builder.build()
    gpos = font["GPOS"].table
    gpos.LookupList.Lookup.append(lookup)
    gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
    index = gpos.LookupList.LookupCount - 1
    kern = [r.Feature for r in gpos.FeatureList.FeatureRecord if r.FeatureTag == "kern"]
    assert kern, "Noto Sans has a kern feature to join"
    for f in {id(f): f for f in kern}.values():
        f.LookupListIndex.append(index)
        f.LookupCount = len(f.LookupListIndex)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FONTS, "KilimSerif-Regular.ttf")
    f = build(path)
    print(f"{path}: {os.path.getsize(path) // 1024} KB, {len(f.getBestCmap())} characters")
