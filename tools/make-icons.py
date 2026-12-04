#!/usr/bin/env python3
"""Generate the PNG app icons from the same geometry as icon.svg.

The site ships an SVG icon, which is fine for a favicon but not enough for a
home-screen install or an Android launcher: those want real raster sizes, and a
maskable variant whose artwork survives an aggressive circular crop.

    python3 tools/make-icons.py

Writes icon-192.png, icon-512.png and icon-maskable-512.png next to icon.svg.
Requires Pillow.
"""

from pathlib import Path

from PIL import Image, ImageDraw

BACKGROUND = "#111719"
FOREGROUND = "#b8e5c8"

# The hexagon from icon.svg, in the 192x192 coordinate system that file uses.
HEXAGON = [(96, 33), (151, 65), (151, 128), (96, 160), (41, 128), (41, 65)]
# The two interior strokes: a "Y" made of the top spokes and the centre drop.
TOP_SPOKES = [(41, 65), (96, 97), (151, 65)]
CENTRE_DROP = [(96, 97), (96, 160)]

SUPERSAMPLE = 4
ROOT = Path(__file__).resolve().parent.parent


def _points(points, canvas, inset):
    """Scale 192-unit coordinates onto a canvas, optionally shrinking inward."""
    scale = canvas / 192.0 * inset
    centre = canvas / 2.0
    return [((x - 96) * scale + centre, (y - 96) * scale + centre) for x, y in points]


def _trim(points, units):
    """Pull the ends of an open polyline inward, in 192-unit space.

    A diagonal stroke that ends exactly on a vertex pokes its corners out past
    the hexagon outline, which reads as a spike. Stopping half a stroke width
    short puts the spoke inside the outline instead.
    """
    import math

    def move(origin, towards):
        dx, dy = towards[0] - origin[0], towards[1] - origin[1]
        length = math.hypot(dx, dy)
        return (origin[0] + dx / length * units, origin[1] + dy / length * units)

    trimmed = list(points)
    trimmed[0] = move(points[0], points[1])
    trimmed[-1] = move(points[-1], points[-2])
    return trimmed


def draw_icon(size, maskable=False):
    canvas = size * SUPERSAMPLE
    image = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    if maskable:
        # Maskable icons are cropped to a shape the platform chooses, so the
        # background must bleed to the edges and the artwork must sit inside the
        # safe zone (the inner 80% circle, diameter-wise).
        draw.rectangle([0, 0, canvas, canvas], fill=BACKGROUND)
        inset = 0.60
    else:
        radius = int(round(44 * canvas / 192.0))
        draw.rounded_rectangle([0, 0, canvas - 1, canvas - 1], radius=radius, fill=BACKGROUND)
        inset = 1.0

    width = max(1, int(round(5 * canvas / 192.0 * inset)))
    # Drawn as a stroked polygon rather than a closed polyline: closing a
    # polylines with joint="curve" leaves a spike at the seam vertex.
    draw.polygon(_points(HEXAGON, canvas, inset), outline=FOREGROUND, width=width)
    draw.line(_points(_trim(TOP_SPOKES, 3), canvas, inset), fill=FOREGROUND, width=width, joint="curve")
    draw.line(_points(_trim(CENTRE_DROP, 3), canvas, inset), fill=FOREGROUND, width=width)

    return image.resize((size, size), Image.LANCZOS)


def main():
    targets = [
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-maskable-512.png", 512, True),
    ]
    for name, size, maskable in targets:
        path = ROOT / name
        draw_icon(size, maskable=maskable).save(path, "PNG", optimize=True)
        print(f"{path.name}: {size}x{size}{' maskable' if maskable else ''} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
