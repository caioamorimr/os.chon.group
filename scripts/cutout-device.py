#!/usr/bin/env python3
"""Turn a product photo into a transparent device image for the site.

The site expects `public/devices/<variant-id>.webp`, with the device roughly
centred on a transparent square canvas. This script removes a light, neutral
background, drops the leftover shadow/edge lines, keeps the main object and
writes an optimised WebP.

It needs Pillow (`python3 -m pip install pillow`). Examples:

    python3 scripts/cutout-device.py photo.png public/devices/mxq-4k.webp
    python3 scripts/cutout-device.py --size 700 photo.png h10.webp

Input files that already have transparency are trimmed and padded only.
"""

from __future__ import annotations

import argparse
import os
from collections import deque

from PIL import Image, ImageFilter


def _is_light_neutral(r: int, g: int, b: int, threshold: int, saturation: int) -> bool:
    return min(r, g, b) >= threshold and (max(r, g, b) - min(r, g, b)) <= saturation


def _flood_from_edge(mask: list[list[bool]], starts: list[tuple[int, int]], w: int, h: int) -> list[list[bool]]:
    seen = [[False] * w for _ in range(h)]
    queue: deque[tuple[int, int]] = deque()
    for x, y in starts:
        if mask[y][x] and not seen[y][x]:
            seen[y][x] = True
            queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and mask[ny][nx] and not seen[ny][nx]:
                seen[ny][nx] = True
                queue.append((nx, ny))
    return seen


def _largest_component(mask: list[list[bool]], w: int, h: int) -> list[tuple[int, int]]:
    seen = [[False] * w for _ in range(h)]
    best: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or seen[y][x]:
                continue
            seen[y][x] = True
            queue: deque[tuple[int, int]] = deque([(x, y)])
            cells: list[tuple[int, int]] = []
            while queue:
                cx, cy = queue.popleft()
                cells.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and mask[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        queue.append((nx, ny))
            if len(cells) > len(best):
                best = cells
    return best


def cutout(src: str, dst: str, threshold: int = 218, saturation: int = 18, padding: float = 0.07, size: int | None = None) -> tuple[int, int]:
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    px = im.load()
    alpha = im.getchannel("A")
    has_alpha = alpha.getextrema()[0] < 250

    if has_alpha:
        opaque = [[alpha.getpixel((x, y)) > 40 for x in range(w)] for y in range(h)]
    else:
        # background = light neutral pixels reachable from the image border
        candidate = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                r, g, b, _ = px[x, y]
                candidate[y][x] = _is_light_neutral(r, g, b, threshold, saturation)
        starts = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
        starts += [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
        background = _flood_from_edge(candidate, starts, w, h)
        opaque = [[not background[y][x] for x in range(w)] for y in range(h)]

    # shadows and stray light lines often touch the silhouette edge; drop them,
    # but keep enclosed highlights such as a logo printed on the device
    light = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not opaque[y][x]:
                continue
            r, g, b, _ = px[x, y]
            light[y][x] = _is_light_neutral(r, g, b, 105, 34)
    starts = []
    for y in range(h):
        for x in range(w):
            if not light[y][x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= w or ny >= h or not opaque[ny][nx]:
                    starts.append((x, y))
                    break
    hanging = _flood_from_edge(light, starts, w, h)
    clean = [[opaque[y][x] and not hanging[y][x] for x in range(w)] for y in range(h)]
    keep = _largest_component(clean, w, h)

    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for x, y in keep:
        mp[x, y] = 255
    mask = mask.filter(ImageFilter.GaussianBlur(0.6))
    im.putalpha(mask)

    bbox = im.getbbox()
    if not bbox:
        raise SystemExit(f"{src}: no object found after removing the background")
    im = im.crop(bbox)

    side = max(im.size)
    pad = round(side * padding)
    canvas = Image.new("RGBA", (side + 2 * pad, side + 2 * pad), (0, 0, 0, 0))
    canvas.paste(im, ((canvas.width - im.width) // 2, (canvas.height - im.height) // 2), im)

    if size and max(canvas.size) > size:
        canvas.thumbnail((size, size), Image.LANCZOS)

    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    canvas.save(dst, "WEBP", quality=94, method=6)
    return canvas.size


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", help="source photo (PNG, JPG or WebP)")
    parser.add_argument("output", nargs="?", help="destination .webp (default: input name with .webp)")
    parser.add_argument("--threshold", type=int, default=218, help="minimum channel value of the background (default: 218)")
    parser.add_argument("--saturation", type=int, default=18, help="maximum channel spread of the background (default: 18)")
    parser.add_argument("--padding", type=float, default=0.07, help="padding around the object, as a fraction of its size (default: 0.07)")
    parser.add_argument("--size", type=int, help="maximum output side in pixels")
    args = parser.parse_args()

    output = args.output or os.path.splitext(args.input)[0] + ".webp"
    width, height = cutout(args.input, output, args.threshold, args.saturation, args.padding, args.size)
    print(f"{output}: {width}x{height}")


if __name__ == "__main__":
    main()
