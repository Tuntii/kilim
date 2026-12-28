"""Draws Kilim Mono, the monospace sibling of Kilim Sans: assets/fonts/KilimMono-{Regular,Bold}.ttf.

    pip install fonttools skia-pathops
    python scripts/build_mono.py

Every character is 600 wide. Most letters are Kilim Sans's own drawings (build_font.py),
made with stems as much thicker as the letter is then narrowed, so that a stem is as heavy
as the weight says. Those that a cell of 600 asks another shape of are drawn here. Signs
that Kilim Sans has from Noto Sans are taken from its files, narrowed where they must be.
No Greek and no Cyrillic. Vertical metrics are Kilim Sans's: a line is as high in both.
"""
import os
from functools import lru_cache

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from build_font import (ASC, CAP, DESC, FONTS, NAMES, OV, SPECIAL, TOUCHING, VERSION, WEIGHTS, XH, Drawing, add, box,
                        clip, composed, disc, flip, glyf, limb, move, poly, stroke, sub, turn)

FAMILY = "Kilim Mono"
W = 600
EDGE = 10     # the least room beside an accented letter

OWN = {"i", "l", "j", "m", "r", "I", "one", "dotlessi", "dotlessj", "lslash"}      # drawn below, from nothing
# As wide as in Kilim Sans, in the middle of the cell.
KEEP = {"period", "comma", "colon", "semicolon", "periodcentered", "bullet", "exclam", "exclamdown", "quotesingle",
        "quotedbl", "quoteleft", "quoteright", "quotedblleft", "quotedblright", "quotesinglbase", "quotedblbase",
        "parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright", "bar", "hyphen", "grave",
        "degree", "guilsinglleft", "guilsinglright", "asterisk", "slash", "backslash"}
# How wide the ink of a letter is; 480 for the others.
ROOM = {"J": 400, **dict.fromkeys("AVvXxYyTKkZz", 540), **dict.fromkeys("csea", 470),
        **dict.fromkeys(["f", "t", "tbar", "E", "F", "L"], 440),
        **dict.fromkeys(["w", "W", "M", "at", "percent", "AE", "ae", "OE", "oe", "ellipsis"], 560)}
# Stems of letters with more strokes than fit side by side, against the weight's.
THIN = {"w": .9, "W": .84, "M": .92, "N": .88, "at": .86, "percent": .9, "AE": .88, "ae": .84, "OE": .88, "oe": .84}
# Taken from Kilim Sans's files.
SIGNS = [*range(0xA1, 0x180), *map(ord, "Əə‒―†‡‰′″⁄™№℃℉ℓΩ₹₽₴₩₫₿⅓⅔⅛⅜⅝⅞⁰ⁱ⁴⁵⁶⁷⁸⁹ⁿ₀₁₂₃₄₅₆₇₈₉")]


class Mono:
    """One weight, as Drawing: G (name -> shape, advance), M (the marks) and axis are what composed() asks for."""

    def __init__(self, w):
        self.w = w
        base = self.drawing(1, 1)
        self.g, self.s, self.dot, self.soft, self.M = base.g, base.s, base.dot, base.soft, base.M
        self.G, self.at = {}, {}
        for name in base.G:
            if name not in OWN:
                self.fit(name)
        self.own()

    @lru_cache(None)
    def drawing(self, k, thin):
        """Kilim Sans with stems that are thin times the weight's once x is scaled by k."""
        w = self.w
        # pathops cannot join the shapes at every stem width: one a hair beside it does.
        for nudge in (0, .15, -.15, .3, -.3, .5, -.5, .8, -.8, 1.2):
            try:
                return Drawing(**{**w, "s": w["s"] * thin / k + nudge, "c": w["c"] * thin / k + nudge}, g=w["s"] - 88)
            except pathops.PathOpsError:
                pass
        raise SystemExit(f"no drawing at {k}, {thin}")

    def fit(self, name):
        D, k = self.drawing(1, 1), 1
        if name == "underscore":      # these two join into a line
            self.G[name] = box(0, -132, W, -132 + self.w["t"] * .8), W
            return
        if name == "emdash":
            _, y0, _, y1 = D.G["endash"][0].bounds
            self.G[name] = box(0, y0, W, y1), W
            return
        if name not in KEEP:
            # A thicker stem makes the letter wider: until the scale is the one it was drawn for.
            for _ in range(12):
                q = round(k * 50) / 50
                D = self.drawing(q, THIN.get(name, 1))
                x0, _, x1, _ = D.G[name][0].bounds
                k = ROOM.get(name, 480) / (x1 - x0)
                if abs(k - q) <= .011:
                    break
            else:
                raise SystemExit(f"{name}: no scale fits")
        x0, _, x1, _ = D.G[name][0].bounds
        dx = W / 2 - k * (x0 + x1) / 2
        self.G[name] = move(D.G[name][0], dx, 0, k, 1), W
        self.at[name] = D, k, dx

    def own(self):
        s, t, c, h, g = self.w["s"], self.w["t"], self.w["c"], self.w["h"], self.g
        G, x, dot = self.G, 312, self.dot * 1.06
        i = add(box(x - s / 2, 0, x + s / 2, XH), box(118, XH - t, x, XH), box(84, 0, 540, t))
        G["dotlessi"] = i, W
        G["i"] = add(i, disc(x - 6, 706, dot)), W
        el = add(box(x - s / 2, 0, x + s / 2, ASC), box(118, ASC - t, x, ASC), box(84, 0, 540, t))
        G["l"] = el, W
        G["lslash"] = add(el, poly((150, 300), (150, 300 + t * .84), (474, 450 + t * .84), (474, 450))), W
        x, gb = 372, DESC - 4 + t / 2
        j = add(box(x - s / 2, 0, x + s / 2, XH), box(150, XH - t, x, XH),
                clip(stroke((x, 1), s, ((x, gb), (x - 160, gb), t), ((x - 200, gb), (x - 240, gb + 8), (x - 290, gb + 34), t)), x0=108))
        G["dotlessj"] = j, W
        G["j"] = add(j, disc(x - 6, 706, dot)), W
        G["I"] = add(box(300 - c / 2, 0, 300 + c / 2, CAP), box(92, 0, 508, h), box(92, CAP - h, 508, CAP)), W
        x = 316
        G["one"] = add(box(x - s / 2, 0, x + s / 2, CAP), box(96, 0, 536, t),
                       poly((x, CAP), (x, CAP - 100 - g * .7), (112, CAP - 196 - g * .7), (112, CAP - 104))), W
        G["zero"] = add(G["zero"][0], stroke((300, 300), s * .92, (None, (300, 414), s * .92))), W
        # M's V ends above the baseline: at small sizes three feet in 600 are one blot.
        half = add(box(48, 0, 48 + c * .88 - g * .27, CAP), limb(300 - c * .46, 290, c * .75 - g * .27, 48, CAP, c * .85 - g * .33))
        G["M"] = add(half, flip(half, W)), W

        self.m_and_r()

    def m_and_r(self):
        """Narrowed, n's round shoulder is a point and r's short arm a long bar: both are drawn for the cell."""
        w, g, top = self.w, self.g, XH + OV
        s, t = w["s"] * (.9 - g * .0008), w["t"] * (.86 - g * .0012)
        x0, deep = 44 - g * .15, 150 + g * .2
        x2 = W - x0 - s
        x1 = (x0 + x2) / 2

        def leg(x, to):
            """From the stem at x over to a leg at to."""
            a, y = x + s + (to - x - s) * .52, top - deep
            return add(stroke((x + s * .6, top - deep * .86), t * .55,
                              ((x + s * .66, top - deep * .42), (a - (a - x - s * .6) * .55, top - t / 2), (a, top - t / 2), t),
                              ((to + s / 2, top - t / 2), (to + s / 2, y), s)),
                       box(to, 0, to + s, y + 1))
        self.G["m"] = add(box(x0, 0, x0 + s, XH), leg(x0, x1), leg(x1, x2)), W

        s, t = w["s"], w["t"]
        x, end, y = 170 - g * .4, 500 + g * .2, top - t / 2
        arm = end - x - s
        self.G["r"] = add(box(x, 0, x + s, XH), clip(stroke(
            (x + s * .62, top - 196), t * .52, ((x + s * .7, top - 96), (x + s + arm * .22, y), (x + s + arm * .62, y), t),
            ((x + s + arm * .8, y), (end - 10, y - 4), (end + 30, y - 16), t * 1.05)), x1=end)), W

    def axis(self, base, below):
        own = {"l": 312, "I": 300, "i": 312, "j": 372, "m": 300, "r": 214 if below else 320}
        if base in own:
            return own[base]
        D, k, dx = self.at[base]
        return D.axis(base, below) * k + dx


def inside(shape):
    """shape in the cell: narrowed when it is wider, else moved no more than it must be."""
    x0, _, x1, _ = shape.bounds
    k = min(1, (W - 2 * EDGE) / (x1 - x0))
    return move(shape, max(EDGE, min(x0, W - EDGE - k * (x1 - x0))) - k * x0, 0, k, 1)


def build(style):
    D = Mono(WEIGHTS[style])
    sans = TTFont(os.path.join(FONTS, f"KilimSans-{style}.ttf"))
    glyphs = {".notdef": glyf(sub(box(60, 0, 540, CAP), box(120, 60, 480, CAP - 60))), "space": glyf(pathops.Path())}
    cmap = {0x20: "space", 0xA0: "space"}
    for name, (shape, _) in D.G.items():
        glyphs["kilim." + name] = glyf(shape, D.soft)
    for cp, name in {**{ord(ch): n for ch, n in NAMES.items()}, **SPECIAL}.items():
        cmap[cp] = "kilim." + name

    r = D.dot * .8
    tick = poly((-r * .5, ASC), (r * .9, ASC), (r * .3, 556), (-r * .5, 556))
    pieces = {**D.M, "apostrophe": tick, "commaabove": move(turn(D.M["commabelow"], 0, 0), 0, 526)}
    # Beside d's and l's stem, and beside t.
    beside = {"ď": D.G["d"][0].bounds[2] + 44 + r * .5, "ľ": 312 + D.s / 2 + 44 + r * .5, "ť": 520}
    for cp, (base, _, marks) in composed(D).items():
        if chr(cp) in beside:
            marks = [("apostrophe", beside[chr(cp)], 0)]
        if base in ("dotlessi", "dotlessj"):     # over the stem, not over the cell's middle
            marks = [(kind, D.axis(base[-1], False), y) for kind, _, y in marks]
        shapes = [move(pieces[kind], x, y) for kind, x, y in marks]
        if not (TOUCHING | {"apostrophe"}) & {kind for kind, _, _ in marks}:
            shapes = [inside(shape) for shape in shapes]
        cmap[cp] = f"kilim.{cp:04X}"
        glyphs[cmap[cp]] = glyf(inside(add(D.G[base][0], *shapes)), D.soft)

    drawn, theirs = sans.getGlyphSet(), sans.getBestCmap()
    for cp in SIGNS:
        if cp in cmap or cp == 0xAD:
            continue
        shape = pathops.Path()
        drawn[theirs[cp]].draw(shape.getPen(glyphSet=drawn))
        shape.simplify(fix_winding=True)
        x0, _, x1, _ = shape.bounds
        k = min(1, 540 / (x1 - x0))
        cmap[cp] = f"kilim.{cp:04X}"
        glyphs[cmap[cp]] = glyf(move(shape, W / 2 - k * (x0 + x1) / 2, 0, k, 1))

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    line, os2, bold = sans["hhea"], sans["OS/2"], style == "Bold"
    for name, glyph in glyphs.items():
        if glyph.numberOfContours:
            assert glyph.xMin >= 0 and glyph.xMax <= W, f"{name} reaches out of its cell: {glyph.xMin} to {glyph.xMax}"
    fb.setupHorizontalMetrics({n: (W, g.xMin if g.numberOfContours else 0) for n, g in glyphs.items()})
    fb.setupHorizontalHeader(ascent=line.ascent, descent=line.descent)
    fb.setupNameTable({
        "copyright": "Copyright 2026 The kilim authors (https://github.com/Tuntii/kilim). Some signs: "
                     "Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic)",
        "familyName": FAMILY, "styleName": style, "uniqueFontIdentifier": f"{VERSION};KilimMono-{style}",
        "fullName": f"{FAMILY} {style}" if bold else FAMILY, "version": f"Version {VERSION}", "psName": f"KilimMono-{style}",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    fb.setupOS2(version=4, usWeightClass=os2.usWeightClass, fsSelection=os2.fsSelection, xAvgCharWidth=W, achVendID="KILM",
                sTypoAscender=os2.sTypoAscender, sTypoDescender=os2.sTypoDescender, sTypoLineGap=os2.sTypoLineGap,
                usWinAscent=os2.usWinAscent, usWinDescent=os2.usWinDescent, sxHeight=XH, sCapHeight=CAP, fsType=0)
    fb.font["OS/2"].panose.bFamilyType, fb.font["OS/2"].panose.bProportion = 2, 9
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    fb.setupPost(isFixedPitch=1, underlinePosition=-100, underlineThickness=50, keepGlyphNames=False)
    # Fixed dates: the same source gives the same file.
    fb.updateHead(macStyle=int(bold), fontRevision=float(VERSION), created=3849984000, modified=3849984000)
    fb.font.recalcTimestamp = False
    fb.font["gasp"] = sans["gasp"]
    out = os.path.join(FONTS, f"KilimMono-{style}.ttf")
    fb.save(out)
    print(f"{out}: {os.path.getsize(out) // 1024} KB, {len(cmap)} characters")


if __name__ == "__main__":
    for style in WEIGHTS:
        build(style)
