#!/usr/bin/env python3
"""Silkscreen footprint of the ORC crest (hardware/lib/pod.pretty/Logo_ORC_escudo.kicad_mod), from the club's SVG.

The source is assets/clubs/orc/escudo.svg (the club's own logo, ADR 0097). Silkscreen is one colour, so the
crest is redrawn as ink / no ink: what is white or orange in the logo (the outer ring, the band and the letters
O and C) is ink, what is black (the two fields and the R on the band) is bare board. The SVG's thin strokes are
left out (they only outline those areas). One simplification, for PCBWay's minimum silkscreen width (0.15 mm):
the R is drawn at R_SCALE of its size around its own centre (0.8 mm tall), because at full size the band
next to its lower right corner is only 0.12 mm wide.

How: the filled paths are rasterised in painter's order on a grid of PIXEL_MM, the ink is checked for features
and gaps thinner than MIN_MM (it fails if there are any), its outlines are traced along the pixel edges and
simplified, and each hole is joined to its outline with a zero-width cut (as KiCad's own image converter does),
because a footprint polygon has a single outline. The result has only filled F.SilkS polygons, no pads, copper
or courtyard, and the attributes board_only, exclude_from_pos_files and exclude_from_bom: on the board
(``LOGO1``, bottom side) it changes nothing but the silkscreen Gerber.

Standard library only (Python 3.9 or newer).

    python3 hardware/tools/serigrafia_logo.py          # writes the .kicad_mod
    python3 hardware/tools/serigrafia_logo.py --check  # fails if the file is out of date (CI)
"""

from __future__ import annotations

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG = ROOT / "assets" / "clubs" / "orc" / "escudo.svg"
OUT = ROOT / "hardware" / "lib" / "pod.pretty" / "Logo_ORC_escudo.kicad_mod"
NAME = "Logo_ORC_escudo"
HEADER = "Generado por hardware/tools/serigrafia_logo.py desde assets/clubs/orc/escudo.svg: no editar a mano"

HEIGHT_MM = 7.0  # height of the crest's outline (its width follows, about 6.3 mm)
PIXEL_MM = 0.01  # raster step
MIN_MM = 0.15  # PCBWay: minimum silkscreen line width, for ink and for the gaps between ink
R_SCALE = 0.9  # the R, scaled around its centre so the band around it stays >= MIN_MM (0.18 mm)
SIMPLIFY_PX = 0.5  # outline simplification tolerance (pixels)

# Filled paths of escudo.svg, in drawing order, and whether each one is ink on the silkscreen.
WHITE, BLACK, ORANGE = "rgb(100%,100%,100%)", "rgb(13.699341%,12.199402%,12.5%)", "rgb(94.508362%,53.33252%,16.470337%)"
INK = {WHITE: True, ORANGE: True, BLACK: False}
R_PATH = 7  # index of the R among the SVG's paths (black, on the band)
BAND_PATH = 4  # index of the band (orange)


def n(v: float) -> str:
    text = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


# --- SVG -----------------------------------------------------------------------------------------------------

def bezier(p0, p1, p2, p3, steps=16):
    out = []
    for k in range(1, steps + 1):
        t = k / steps
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def parse_path(d: str) -> list:
    """Subpaths of an SVG path with absolute M, L, C and Z only (what escudo.svg uses), as closed point lists."""
    tokens = re.findall(r"[MLCZmlcz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    subpaths, current, i, cmd = [], [], 0, None
    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            if tok.islower():
                raise ValueError(f"comando relativo no soportado: {tok}")
            cmd = tok
            i += 1
            if cmd == "Z":
                if current:
                    subpaths.append(current)
                current = []
            continue
        nums = []
        need = {"M": 2, "L": 2, "C": 6}[cmd]
        for _ in range(need):
            nums.append(float(tokens[i]))
            i += 1
        if cmd == "M":
            if len(current) > 1:
                subpaths.append(current)
            current = [(nums[0], nums[1])]
            cmd = "L"
        elif cmd == "L":
            current.append((nums[0], nums[1]))
        else:
            current += bezier(current[-1], (nums[0], nums[1]), (nums[2], nums[3]), (nums[4], nums[5]))
    if len(current) > 1:
        subpaths.append(current)
    return subpaths


def segment_distance(p, a, b) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    length2 = (bx - ax) ** 2 + (by - ay) ** 2
    t = 0.0 if not length2 else max(0.0, min(1.0, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / length2))
    return math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay))


def band_around_r(paths: list, scale: float) -> float:
    """Narrowest ink (mm) between the R and the edges of the band."""
    band = paths[0][1][0]
    r = paths[1][1]
    return scale * min(segment_distance(p, band[k], band[(k + 1) % len(band)])
                       for sp in r for p in sp for k in range(len(band)))


def filled_paths(only=None) -> list:
    """(ink, subpaths) for each filled path of the SVG, in drawing order (strokes and transforms left out)."""
    out = []
    paths = list(ET.parse(SVG).iter("{http://www.w3.org/2000/svg}path"))
    for index, path in enumerate(paths):
        if only is not None and index not in only:
            continue
        style = path.get("style", "").replace(" ", "")
        fill = re.search(r"fill:([^;]+)", style).group(1)
        if fill == "none":
            continue
        if path.get("transform"):
            raise ValueError("un relleno con transform: revisar el SVG")
        subpaths = parse_path(path.get("d"))
        if index == R_PATH:
            if fill != BLACK:
                raise ValueError("la R no está donde se esperaba en el SVG")
            xs = [x for sp in subpaths for x, _ in sp]
            ys = [y for sp in subpaths for _, y in sp]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            subpaths = [[(cx + (x - cx) * R_SCALE, cy + (y - cy) * R_SCALE) for x, y in sp] for sp in subpaths]
        out.append((INK[fill], subpaths))
    return out


# --- raster --------------------------------------------------------------------------------------------------

def rasterise(paths: list):
    """Ink grid (rows of 0/1) of the paths painted in order with the even-odd rule; returns grid and scale."""
    xs = [x for _, sps in paths for sp in sps for x, _ in sp]
    ys = [y for _, sps in paths for sp in sps for _, y in sp]
    x0, y0, y1 = min(xs), min(ys), max(ys)
    scale = HEIGHT_MM / (y1 - y0)  # mm per SVG unit
    width_px = int(math.ceil((max(xs) - x0) * scale / PIXEL_MM)) + 2
    height_px = int(math.ceil((y1 - y0) * scale / PIXEL_MM)) + 2
    grid = [bytearray(width_px) for _ in range(height_px)]
    for ink, subpaths in paths:
        edges = []
        for sp in subpaths:
            pts = [((x - x0) * scale / PIXEL_MM + 1, (y - y0) * scale / PIXEL_MM + 1) for x, y in sp]
            edges += [(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
        for j in range(height_px):
            yc = j + 0.5
            cuts = sorted(a[0] + (yc - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                          for a, b in edges if (a[1] <= yc) != (b[1] <= yc))
            row = grid[j]
            for k in range(0, len(cuts) - 1, 2):
                i0 = max(0, int(math.ceil(cuts[k] - 0.5)))
                i1 = min(width_px - 1, int(math.floor(cuts[k + 1] - 0.5)))
                for i in range(i0, i1 + 1):
                    row[i] = 1 if ink else 0
    return grid, width_px, height_px


def distance(mask, w, h):
    """Chamfer distance (in pixels, 3-4 weights) from every pixel to the nearest pixel outside ``mask``."""
    big = 10 ** 9
    d = [[0 if not mask[j][i] else big for i in range(w)] for j in range(h)]
    for j in range(h):
        row, up = d[j], d[j - 1] if j else None
        for i in range(w):
            if row[i]:
                v = row[i]
                if i:
                    v = min(v, row[i - 1] + 3)
                if up is not None:
                    v = min(v, up[i] + 3)
                    if i:
                        v = min(v, up[i - 1] + 4)
                    if i + 1 < w:
                        v = min(v, up[i + 1] + 4)
                row[i] = v
    for j in range(h - 1, -1, -1):
        row, down = d[j], d[j + 1] if j + 1 < h else None
        for i in range(w - 1, -1, -1):
            if row[i]:
                v = row[i]
                if i + 1 < w:
                    v = min(v, row[i + 1] + 3)
                if down is not None:
                    v = min(v, down[i] + 3)
                    if i + 1 < w:
                        v = min(v, down[i + 1] + 4)
                    if i:
                        v = min(v, down[i - 1] + 4)
                row[i] = v
    return [[v / 3 for v in row] for row in d]


def thin_parts(mask, w, h) -> float:
    """How far (mm) any part of ``mask`` thinner than MIN_MM reaches beyond what an opening with a disc of
    MIN_MM keeps. Convex corners lose less than the radius; a sliver or a narrow gap loses its whole length."""
    r = MIN_MM / 2 / PIXEL_MM
    inside = distance(mask, w, h)
    eroded = [[1 if inside[j][i] >= r else 0 for i in range(w)] for j in range(h)]
    to_eroded = distance([[0 if eroded[j][i] else 1 for i in range(w)] for j in range(h)], w, h)
    worst = 0.0
    for j in range(h):
        for i in range(w):
            if mask[j][i] and to_eroded[j][i] > r:
                worst = max(worst, (to_eroded[j][i] - r) * PIXEL_MM)
    return worst


# --- outlines ------------------------------------------------------------------------------------------------

def trace(grid, w, h) -> list:
    """Closed outlines along the pixel edges, with the ink on the right of the direction of travel (Y down)."""
    def ink(i, j):
        return 0 <= i < w and 0 <= j < h and grid[j][i]

    out = {}
    for j in range(h):
        for i in range(w):
            if not grid[j][i]:
                continue
            if not ink(i, j - 1):
                out.setdefault((i, j), []).append((i + 1, j))
            if not ink(i + 1, j):
                out.setdefault((i + 1, j), []).append((i + 1, j + 1))
            if not ink(i, j + 1):
                out.setdefault((i + 1, j + 1), []).append((i, j + 1))
            if not ink(i - 1, j):
                out.setdefault((i, j + 1), []).append((i, j))
    loops = []
    while out:
        start = next(iter(out))
        loop, here, heading = [start], start, None
        while True:
            options = out[here]
            if len(options) == 1 or heading is None:
                nxt = options[0]
            else:  # two ways out (pixels touching at a corner): turn right, hugging the ink
                def turn(p):
                    dx, dy = p[0] - here[0], p[1] - here[1]
                    return heading[0] * dy - heading[1] * dx  # > 0: right turn with Y down
                nxt = max(options, key=turn)
            options.remove(nxt)
            if not options:
                del out[here]
            heading = (nxt[0] - here[0], nxt[1] - here[1])
            here = nxt
            if here == start:
                break
            loop.append(here)
        loops.append(loop)
    return loops


def simplify(loop: list, tol: float) -> list:
    """Douglas-Peucker on a closed loop (split at its two farthest-apart points)."""
    def dp(pts):
        if len(pts) < 3:
            return pts
        (ax, ay), (bx, by) = pts[0], pts[-1]
        length = math.hypot(bx - ax, by - ay) or 1e-9
        best, index = -1.0, 0
        for k in range(1, len(pts) - 1):
            px, py = pts[k]
            dist = abs((bx - ax) * (ay - py) - (ax - px) * (by - ay)) / length
            if dist > best:
                best, index = dist, k
        if best <= tol:
            return [pts[0], pts[-1]]
        return dp(pts[:index + 1])[:-1] + dp(pts[index:])

    far = max(range(len(loop)), key=lambda k: (loop[k][0] - loop[0][0]) ** 2 + (loop[k][1] - loop[0][1]) ** 2)
    first = dp(loop[:far + 1])
    second = dp(loop[far:] + [loop[0]])
    return first[:-1] + second[:-1]


def area(loop: list) -> float:
    return sum(loop[k][0] * loop[(k + 1) % len(loop)][1] - loop[(k + 1) % len(loop)][0] * loop[k][1]
               for k in range(len(loop))) / 2


def inside(pt, loop) -> bool:
    x, y = pt
    hit = False
    for k in range(len(loop)):
        (ax, ay), (bx, by) = loop[k], loop[(k + 1) % len(loop)]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def join_holes(outer: list, holes: list) -> list:
    """One outline with its holes joined by zero-width cuts: from each hole's top point straight up to the
    nearest edge above it. Holes go from the top one down, so the cut of a lower hole can only meet the outline
    or a hole already joined to it."""
    poly = list(outer)
    for hole in sorted(holes, key=lambda h: min(p[1] for p in h)):
        top = min(range(len(hole)), key=lambda k: (hole[k][1], hole[k][0]))
        hx, hy = hole[top]
        best = None
        for k in range(len(poly)):
            (ax, ay), (bx, by) = poly[k], poly[(k + 1) % len(poly)]
            if ax == bx or not (min(ax, bx) <= hx < max(ax, bx)):
                continue
            y = ay + (hx - ax) * (by - ay) / (bx - ax)
            if y < hy and (best is None or y > best[0]):
                best = (y, k)
        if best is None:
            raise ValueError("un agujero sin borde arriba")
        y, k = best
        ring = hole[top:] + hole[:top] + [hole[top]]
        poly = poly[:k + 1] + [(hx, y)] + ring + [(hx, y)] + poly[k + 1:]
    return poly


def polygons(grid, w, h) -> list:
    # The midpoints of the pixel edges turn the staircases into slopes before simplifying.
    loops = [[((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(loop, loop[1:] + loop[:1])]
             for loop in trace(grid, w, h)]
    loops = [simplify(loop, SIMPLIFY_PX) for loop in loops]
    loops = [loop for loop in loops if len(loop) >= 3]
    # With the ink on the right and Y down, outlines run clockwise on screen (positive area) and holes the
    # other way.
    outers = [loop for loop in loops if area(loop) > 0]
    holes = [loop for loop in loops if area(loop) < 0]
    owned = {id(o): [] for o in outers}
    for hole in holes:
        probe = hole[0]
        parents = [o for o in outers if inside(probe, o)]
        if not parents:
            raise ValueError("un agujero fuera de todo contorno")
        owned[id(min(parents, key=area))].append(hole)
    out = []
    for o in outers:
        poly = join_holes(o, owned[id(o)])
        out.append([p for k, p in enumerate(poly) if p != poly[k - 1]])
    return out


# --- footprint -----------------------------------------------------------------------------------------------

def es(v: float) -> str:
    return n(round(v, 2)).replace(".", ",")


def font(size: float) -> str:
    return f"(effects (font (size {n(size)} {n(size)}) (thickness {n(size * 0.15)})))"


def build() -> tuple[str, dict]:
    paths = filled_paths()
    ys = [y for _, sps in paths for sp in sps for _, y in sp]
    neck = band_around_r(filled_paths((BAND_PATH, R_PATH)), HEIGHT_MM / (max(ys) - min(ys)))
    if neck < MIN_MM:
        raise ValueError(f"la banda junto a la R tiene {neck:.3f} mm (mínimo {MIN_MM})")
    grid, w, h = rasterise(paths)
    thin_ink = thin_parts(grid, w, h)
    gaps = [bytearray(1 - v for v in row) for row in grid]
    # Only the gaps inside the crest count: the board around it (reached from the border) is not a gap.
    todo = [(i, j) for j in range(h) for i in (0, w - 1)] + [(i, j) for i in range(w) for j in (0, h - 1)]
    while todo:
        i, j = todo.pop()
        if 0 <= i < w and 0 <= j < h and gaps[j][i]:
            gaps[j][i] = 0
            todo += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    thin_gap = thin_parts(gaps, w, h)
    # A convex corner reaches up to r(1/sin(a/2) - 1) past the opening (r = MIN_MM / 2): under MIN_MM for any
    # corner of 40 degrees or more. A sliver or a gap thinner than MIN_MM reaches its whole length.
    if thin_ink > MIN_MM or thin_gap > MIN_MM:
        raise ValueError(f"partes de menos de {MIN_MM} mm: tinta {thin_ink:.3f} mm, huecos {thin_gap:.3f} mm")
    polys = polygons(grid, w, h)
    cx, cy = w * PIXEL_MM / 2, h * PIXEL_MM / 2
    xs = [i for j in range(h) for i in range(w) if grid[j][i]]
    ys = [j for j in range(h) if any(grid[j])]
    width_mm = (max(xs) - min(xs) + 1) * PIXEL_MM
    height_mm = (max(ys) - min(ys) + 1) * PIXEL_MM
    out = [f'(footprint "{NAME}"', "\t(version 20240108)", '\t(generator "pcbnew")', '\t(generator_version "8.0")',
           '\t(layer "F.Cu")',
           f'\t(descr "Escudo de Olivos Rugby Club en serigrafía ({es(width_mm)} x {es(height_mm)} mm), '
           f'desde assets/clubs/orc/escudo.svg: blanco y naranja con tinta, negro sin tinta, R al {round(R_SCALE * 100)} %. '
           'Solo polígonos de serigrafía; sin pads, cobre ni courtyard; fuera del esquemático, la BOM y el pick and place")',
           '\t(tags "logo escudo ORC serigrafia")',
           f'\t(property "Reference" "REF**" (at 0 0 0) (layer "F.Fab") (hide yes) {font(0.8)})',
           f'\t(property "Value" "{NAME}" (at 0 {n(round(height_mm / 2 + 0.6, 2))} 0) (layer "F.Fab") (hide yes) {font(0.4)})',
           f'\t(property "Description" "{HEADER}" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) {font(1)})',
           "\t(attr board_only exclude_from_pos_files exclude_from_bom allow_missing_courtyard)"]
    points = 0
    for poly in sorted(polys, key=lambda p: (min(q[1] for q in p), min(q[0] for q in p))):
        pts = " ".join(f"(xy {n(round(x * PIXEL_MM - cx, 4))} {n(round(y * PIXEL_MM - cy, 4))})" for x, y in poly)
        points += len(poly)
        out.append(f'\t(fp_poly (pts {pts}) (stroke (width 0) (type solid)) (fill yes) (layer "F.SilkS"))')
    out.append(")")
    info = {"ancho_mm": round(width_mm, 2), "alto_mm": round(height_mm, 2), "poligonos": len(polys),
            "puntos": points, "banda_junto_a_la_r_mm": round(neck, 3), "tinta_fina_mm": round(thin_ink, 3), "hueco_fino_mm": round(thin_gap, 3)}
    return "\n".join(out) + "\n", info


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="no escribe: falla si el archivo cambiaría")
    args = parser.parse_args()
    text, info = build()
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else None
    if args.check:
        if current != text:
            print(f"Desactualizado (correr serigrafia_logo.py): {OUT.name}")
            return 1
        print("Logo al día.", info)
        return 0
    if current != text:
        OUT.write_text(text, encoding="utf-8")
        print("Escrito", OUT.name, info)
    else:
        print("Sin cambios", info)
    return 0


if __name__ == "__main__":
    sys.exit(main())
