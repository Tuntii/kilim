"""Turns the frames examples/readme_media.iyi writes into the README's pictures.

    python3 scripts/readme_media.py <frames dir> [assets/readme]

showcase.png: the light and dark showcase side by side.
motion.gif, scroll.gif: the clips, at half the 2x frames' size, with a pointer drawn
where the clip moved it; frames that do not change are merged into one longer frame.
Needs Pillow.
"""

import os
import sys

from PIL import Image, ImageChops, ImageDraw

# A plain arrow pointer, 14 x 20 at 1x: black outline, white fill.
ARROW = [(0, 0), (0, 15), (4, 11), (7, 18), (9, 17), (6, 10), (11, 10)]


def pointer(img, x, y, scale):
    if x < 0 or y < 0:
        return img
    d = ImageDraw.Draw(img)
    pts = [(x + px * scale, y + py * scale) for px, py in ARROW]
    d.polygon(pts, fill=(255, 255, 255), outline=(17, 17, 17))
    return img


def frames(src, name):
    files = sorted(f for f in os.listdir(src) if f.startswith(name + "-") and f.endswith(".bmp"))
    spots = []
    log = os.path.join(src, name + "-pointer.txt")
    if os.path.exists(log):
        with open(log) as f:
            spots = [tuple(float(v) for v in line.split()) for line in f if line.strip()]
    return files, spots


def clip(src, name, out, scale=0.5, ms=33, step=1, colors=128):
    files, spots = frames(src, name)
    shots = []
    for i, fn in enumerate(files):
        if i % step:
            continue
        im = Image.open(os.path.join(src, fn)).convert("RGB")
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        if i < len(spots):
            # The clip's pointer is in logical units; the frames are at 2x, shown at scale.
            x, y = spots[i]
            im = pointer(im, x * 2 * scale, y * 2 * scale, 1.0)
        shots.append(im)
    # One frame for a run of equal ones, shown for as long as the run.
    merged, times = [], []
    for im in shots:
        if merged and ImageChops.difference(im, merged[-1]).getbbox() is None:
            times[-1] += ms * step
        else:
            merged.append(im)
            times.append(ms * step)
    times[-1] += 1200
    pal = [im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for im in merged]
    pal[0].save(out, save_all=True, append_images=pal[1:], duration=times, loop=0, optimize=True, disposal=1)
    print(f"{out}: {len(merged)} frames of {len(shots)}, {os.path.getsize(out) // 1024} KB")


def showcase(src, out, scale=0.5):
    light = Image.open(os.path.join(src, "showcase-light.bmp")).convert("RGB")
    dark = Image.open(os.path.join(src, "showcase-dark.bmp")).convert("RGB")
    w, h = round(light.width * scale), round(light.height * scale)
    light = light.resize((w, h), Image.LANCZOS)
    dark = dark.resize((w, h), Image.LANCZOS)
    both = Image.new("RGB", (w * 2, h), (255, 255, 255))
    both.paste(light, (0, 0))
    both.paste(dark, (w, 0))
    both.save(out, optimize=True)
    print(f"{out}: {both.width}x{both.height}, {os.path.getsize(out) // 1024} KB")


def main():
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else "assets/readme"
    os.makedirs(dst, exist_ok=True)
    showcase(src, os.path.join(dst, "showcase.png"))
    clip(src, "motion", os.path.join(dst, "motion.gif"))
    # Scrolling changes every pixel of the list each frame: half the frames, fewer colours.
    clip(src, "scroll", os.path.join(dst, "scroll.gif"), step=2, colors=48)


if __name__ == "__main__":
    main()
