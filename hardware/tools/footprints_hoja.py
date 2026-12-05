"""Footprints of hardware/lib/pod.pretty drawn from the land pattern of the manufacturer's datasheet.

For parts whose LCSC/EasyEDA footprint does not match the datasheet (or has none) and that the official
KiCad libraries do not have, plus the dock pads (our own design) and a visual-only footprint for the LiPo cell
(Celda_603040_3D: no pads, only its 3D model). Each footprint cites the document,
page and figure its numbers come from, and stays "Verificado: no" until someone compares it in KiCad or
against the manufacturer's own footprint. The LC29H is built from the numeric pad table extracted from
Quectel's official footprint (hardware/tools/datos/, written by altium_pads.py).
Coordinates in mm, origin at the package centre, Y down, as seen from the top (KiCad's convention).

Standard library only (Python 3.9 or newer).

    python3 hardware/tools/footprints_hoja.py          # writes the .kicad_mod files
    python3 hardware/tools/footprints_hoja.py --check  # fails if a file is out of date (CI)
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "lib" / "pod.pretty"
DATA = Path(__file__).resolve().parent / "datos"
MODELS = "${KIPRJMOD}/../lib/pod.3dshapes"
HEADER = "Generado por hardware/tools/footprints_hoja.py: no editar a mano"


@dataclass
class Pad:
    number: str
    shape: str  # rect, roundrect, circle, custom
    x: float
    y: float
    w: float
    h: float
    layers: tuple = ("F.Cu", "F.Paste", "F.Mask")
    poly: list = field(default_factory=list)  # custom: outline relative to (x, y)
    mask_margin: float | None = None
    drill: float | None = None  # through-hole (thermal via)
    rratio: float = 0.0


@dataclass
class Footprint:
    name: str
    descr: str
    tags: str
    pads: list
    body: tuple  # (half width, half height) of the package, for F.Fab
    courtyard: tuple | None  # (half width, half height); None: no courtyard (visual-only footprint)
    pin1: tuple | None  # silk dot (x, y), or None when ``silk`` draws the pin 1 mark
    attr: str = "smd"
    model: str = ""
    model_rotate: float = 0
    fab_texts: list = field(default_factory=list)  # (text, x, y, size)
    comments: list = field(default_factory=list)  # Cmts.User: ("circle", x, y, r) or ("text", s, x, y)
    keepouts: list = field(default_factory=list)  # (name, layers, allowed, [(x, y), ...]); pours never allowed
    body_y: float = 0  # centre of the body and of the courtyard, when not at the origin
    courtyard_y: float = 0
    courtyard_x: float = 0  # centre of the courtyard along x, when not at the origin
    ref_at: tuple | None = None  # (x, y) of the reference on F.SilkS, when not above the courtyard
    silk: list = field(default_factory=list)  # F.SilkS lines: (x0, y0, x1, y1, width)
    ref_hidden: bool = False  # reference hidden on F.Fab instead of F.SilkS (visual-only footprint)


def n(v: float) -> str:
    text = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def font(size: float) -> str:
    return f"(effects (font (size {n(size)} {n(size)}) (thickness {n(size * 0.15)})))"


def render(fp: Footprint) -> str:
    out = [f'(footprint "{fp.name}"', "\t(version 20240108)", '\t(generator "pcbnew")', '\t(generator_version "8.0")',
           '\t(layer "F.Cu")', f'\t(descr "{fp.descr}")', f'\t(tags "{fp.tags}")']
    bw, bh = fp.body
    cw, ch = fp.courtyard if fp.courtyard else fp.body
    rx, ry = fp.ref_at if fp.ref_at else (0, fp.courtyard_y - ch - 0.6)
    if fp.ref_hidden:
        out.append(f'\t(property "Reference" "REF**" (at {n(rx)} {n(ry)} 0) (layer "F.Fab") (hide yes) {font(0.8)})')
    else:
        out.append(f'\t(property "Reference" "REF**" (at {n(rx)} {n(ry)} 0) (layer "F.SilkS") {font(0.8)})')
    out.append(f'\t(property "Value" "{fp.name}" (at 0 {n(fp.courtyard_y + ch + 0.6)} 0) (layer "F.Fab") {font(0.4)})')
    out.append(f'\t(property "Description" "{HEADER}" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) {font(1)})')
    out.append(f"\t(attr {fp.attr})")
    outlines = [("F.Fab", (bw, bh), 0, fp.body_y, 0.1)]
    if fp.courtyard:
        outlines.append(("F.CrtYd", (cw, ch), fp.courtyard_x, fp.courtyard_y, 0.05))
    for layer, (hw, hh), cx, cy, width in outlines:
        out.append(f'\t(fp_rect (start {n(cx - hw)} {n(cy - hh)}) (end {n(cx + hw)} {n(cy + hh)}) '
                   f'(stroke (width {n(width)}) (type solid)) (fill none) (layer "{layer}"))')
    if fp.pin1:
        px, py = fp.pin1
        out.append(f'\t(fp_circle (center {n(px)} {n(py)}) (end {n(px + 0.1)} {n(py)}) '
                   f'(stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))')
    for x0, y0, x1, y1, width in fp.silk:
        out.append(f'\t(fp_line (start {n(x0)} {n(y0)}) (end {n(x1)} {n(y1)}) '
                   f'(stroke (width {n(width)}) (type solid)) (layer "F.SilkS"))')
    out.append(f'\t(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") {font(min(0.5, bw * 0.6))})')
    for text, x, y, size in fp.fab_texts:
        out.append(f'\t(fp_text user "{text}" (at {n(x)} {n(y)} 0) (layer "F.Fab") {font(size)})')
    for c in fp.comments:
        if c[0] == "circle":
            _, x, y, r = c
            out.append(f'\t(fp_circle (center {n(x)} {n(y)}) (end {n(x + r)} {n(y)}) '
                       f'(stroke (width 0.1) (type dash)) (fill none) (layer "Cmts.User"))')
        elif c[0] == "line":
            _, x0, y0, x1, y1 = c
            out.append(f'\t(fp_line (start {n(x0)} {n(y0)}) (end {n(x1)} {n(y1)}) '
                       f'(stroke (width 0.05) (type dash)) (layer "Cmts.User"))')
        else:
            _, s, x, y = c
            out.append(f'\t(fp_text user "{s}" (at {n(x)} {n(y)} 0) (layer "Cmts.User") {font(0.5)})')
    for p in fp.pads:
        layers = " ".join(f'"{layer}"' for layer in p.layers)
        kind = "thru_hole" if p.drill else "smd"
        line = f'\t(pad "{p.number}" {kind} {p.shape} (at {n(p.x)} {n(p.y)}) (size {n(p.w)} {n(p.h)})'
        if p.drill:
            line += f" (drill {n(p.drill)})"
        line += f" (layers {layers})"
        if p.shape == "roundrect":
            line += f" (roundrect_rratio {n(p.rratio)})"
        if p.mask_margin is not None:
            line += f" (solder_mask_margin {n(p.mask_margin)})"
        if p.drill:
            line += " (zone_connect 2)"
        if p.shape == "custom":
            pts = " ".join(f"(xy {n(x)} {n(y)})" for x, y in p.poly)
            line += (" (options (clearance outline) (anchor rect))"
                     f" (primitives (gr_poly (pts {pts}) (width 0) (fill yes)))")
        out.append(line + ")")
    for name, layers, allowed, pts in fp.keepouts:
        xy = " ".join(f"(xy {n(x)} {n(y)})" for x, y in pts)
        rule = {kind: "allowed" if kind in allowed else "not_allowed" for kind in ("tracks", "vias", "pads")}
        zone_layers = " ".join(f'"{layer}"' for layer in layers)
        out.append(f'\t(zone (net 0) (net_name "") (layers {zone_layers}) (name "{name}") (hatch edge 0.5) '
                   "(connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no) "
                   f"(keepout (tracks {rule['tracks']}) (vias {rule['vias']}) (pads {rule['pads']}) (copperpour not_allowed) "
                   f"(footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts {xy})))")
    if fp.model:
        out.append(f'\t(model "{MODELS}/{fp.model}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) '
                   f"(rotate (xyz 0 0 {n(fp.model_rotate)})))")
    out.append(")")
    return "\n".join(out) + "\n"


def aperture(x, y, w, h, rratio=0.0) -> Pad:
    """Paste-only aperture (unnumbered pad), when the stencil differs from the copper."""
    return Pad("", "roundrect" if rratio else "rect", x, y, w, h, ("F.Paste",), rratio=rratio)


# ---------------------------------------------------------------------------
# u-blox BMD-340 (nRF52840 module, 15.0 x 10.2 x 1.9 mm, 68 pads). Data sheet UBX-19033353 R13,
# section 5.2, figure 12 "Recommended PCB land pads" (p.23), numbered as figure 2 "Pin assignment (Top
# view)" (p.9); both drawn with the antenna to the left. Square pads of 0.50 x 0.50 mm on a 0.55 mm grid
# (rows 1.10 apart, the inner ones offset half a step), origin at the centre of the 15.0 x 10.2 body: the
# figure's dimensions are 15.00, 7.50, 6.85, 5.95, 4.85, 4.30 and 2.85 across, and 10.20, 5.10, 4.40,
# 3.85, 3.50, 3.30, 1.65 and 1.10 down. The pad centres were also read from the vector drawing of figure
# 12 (all 68 within 0.005 mm of these). RF KEEPOUT (hatched in figure 12): from the module's antenna edge
# (x = -7.50) to x = -3.10 (the "4.40" dimension), over the full height of the hatch (+/-7.50), on every
# copper layer; the module goes at the board edge with the antenna facing out (section 6.1, figure 16:
# 4.4 mm without copper along the board edge). Paste equal to the copper (no stencil data in the sheet).
BMD340_ROWS = [  # (y, first x, step, pads left to right), Y down as seen from the top
    (-4.40, -2.85, 1.10, ["45", "43", "41", "39", "37", "35", "33", "31", "30"]),
    (-3.50, -2.30, 1.10, ["44", "42", "40", "38", "36", "34", "32"]),
    (-2.60, -1.75, 1.10, ["60", "59", "58", "57", "56"]),
    (-1.65, -2.85, 0, ["46"]),
    (1.65, -2.85, 0, ["47"]),
    (2.60, -1.75, 1.10, ["48", "49", "50", "51", "52"]),
    (3.50, -2.30, 1.10, ["2", "4", "6", "8", "10", "12", "14"]),
    (4.40, -2.85, 1.10, ["1", "3", "5", "7", "9", "11", "13", "15", "16"]),
]
BMD340_COLS = [  # (x, first y, step, pads top to bottom)
    (6.85, -3.85, 1.10, ["68", "67", "66", "65", "64", "63", "62", "61"]),
    (5.95, -3.30, 1.10, ["29", "27", "25", "23", "21", "19", "17"]),
    (5.05, -2.75, 1.10, ["28", "26", "24", "22", "20", "18"]),
    (4.15, -1.10, 1.10, ["55", "54", "53"]),
]


def bmd340() -> Footprint:
    pads = []
    for y, x0, step, nums in BMD340_ROWS:
        pads += [Pad(num, "rect", x0 + step * i, y, 0.5, 0.5) for i, num in enumerate(nums)]
    for x, y0, step, nums in BMD340_COLS:
        pads += [Pad(num, "rect", x, y0 + step * i, 0.5, 0.5) for i, num in enumerate(nums)]
    numbers = sorted(int(p.number) for p in pads)
    if numbers != list(range(1, 69)):
        raise ValueError("BMD-340: los pads tienen que ser 1 a 68, una vez cada uno")
    # The hatch ends at x = -3.10, exactly the outer edge of the module's own GND pads 1, 45, 46 and 47: the
    # keep-out (pads not allowed) stops 0.05 mm short of them, at -3.15.
    keepout = [(-7.5, -7.5), (-3.15, -7.5), (-3.15, 7.5), (-7.5, 7.5)]
    return Footprint(
        "u-blox_BMD-340_15.0x10.2mm",
        "u-blox BMD-340 (nRF52840), dibujado desde la hoja UBX-19033353 R13, figura 12 (p.23) y figura 2 (p.9): "
        "68 pads de 0,5 x 0,5 mm, keep-out de la antena PCB en todas las capas de cobre. Módulo al borde de la placa, "
        "antena hacia afuera (sección 6.1). Verificar",
        "u-blox BMD-340 nRF52840 BLE module", pads, (7.5, 5.1), (7.75, 5.35), (-3.45, 4.95),
        keepouts=[("BMD340_ANTENA", ("*.Cu",), (), keepout)], model="u-blox_BMD-340_15.0x10.2mm.step",
        comments=[("line", -7.5, -7.5, -7.5, 7.5), ("text", "Borde de la placa: antena hacia afuera", -5.3, -8.1),
                  ("text", "RF KEEPOUT (UBX-19033353 fig. 12)", -5.3, 0)])


# TI TPS25947 / TPS259470A (RPW0010A, VQFN-HR-10, 2 x 2 mm). SLVSFC9C, PDF p.73 "Example board layout"
# (4225183/A 08/2019): IN/OUT 0.30 x 2.40 at x = -/+0.25; side pads 0.60 x 0.25 at (-/+0.90, -/+0.225);
# corner L pads: arm |x| 0.60-1.20, |y| 0.55-0.85 and leg |x| 0.60-0.85, |y| 0.55-1.20; NSMD, mask 0.05.
# Pins (p.5, table 5-1): 1 EN/UVLO, 2 OVLO, 3 AUXOFF, 4 FLT, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER.
def rpw0010a() -> Footprint:
    # Corner L pads, outline as magnitudes (|x|, |y|) mirrored to each corner. Copper from p.73; the
    # stencil (p.74, 0.1 mm) pulls the outer arm edge and the inner leg edge in by 0.025 (93 %).
    copper_l = [(1.20, 0.55), (0.60, 0.55), (0.60, 1.20), (0.85, 1.20), (0.85, 0.85), (1.20, 0.85)]
    paste_l = [(1.20, 0.55), (0.60, 0.55), (0.60, 1.20), (0.825, 1.20), (0.825, 0.825), (1.20, 0.825)]

    def corner(number, sx, sy, outline, anchor, layers, margin):
        ax, ay = sx * anchor[0], sy * anchor[1]
        poly = [(sx * x - ax, sy * y - ay) for x, y in outline]
        return Pad(number, "custom", ax, ay, 0.2, 0.2, layers, poly=poly, mask_margin=margin)

    copper = ("F.Cu", "F.Mask")
    corners = {"1": (-1, -1), "4": (-1, 1), "7": (1, 1), "10": (1, -1)}
    pads = [corner(num, sx, sy, copper_l, (0.725, 0.70), copper, 0.05) for num, (sx, sy) in corners.items()]
    pads += [Pad(num, "rect", x, y, 0.60, 0.25, mask_margin=0.05)
             for num, x, y in (("2", -0.90, -0.225), ("3", -0.90, 0.225), ("8", 0.90, 0.225), ("9", 0.90, -0.225))]
    pads += [Pad("5", "rect", -0.25, 0, 0.30, 2.40, copper, mask_margin=0.05),
             Pad("6", "rect", 0.25, 0, 0.30, 2.40, copper, mask_margin=0.05)]
    # Paste: IN/OUT as two 0.28 x 1.06 segments at y = -/+0.63 (82 %), corners as the reduced L.
    pads += [aperture(x, y, 0.28, 1.06) for x in (-0.25, 0.25) for y in (-0.63, 0.63)]
    pads += [corner("", sx, sy, paste_l, (0.7125, 0.6875), ("F.Paste",), None) for sx, sy in corners.values()]
    return Footprint(
        "Texas_RPW0010A_VQFN-HR-10_2x2mm_P0.45mm",
        "TI VQFN-HR-10 RPW0010A (TPS259470A), dibujado desde la hoja SLVSFC9C p.73-74 (4225183/A): "
        "pasta de TI (82 % IN/OUT, 93 % esquinas, sin el radio de 0,05 mm). Verificar",
        "VQFN-HR RPW0010A TPS25947 TPS259470", pads, (1.0, 1.0), (1.45, 1.45), (-1.45, -1.35),
        model="VQFN-10_L2.0-W2.0-P0.45-TL.wrl")


# TI TPS63900 (DSK0010A, WSON-10 2.5 x 2.5 mm). SLVSET3D, PDF p.38 "Example board layout" (4218903/C):
# pads 0.60 x 0.25 at x = -/+1.15, pitch 0.5; exposed pad 1.20 x 2.00 with 4 optional Ø0.2 vias at
# (0, -/+0.75) and (-/+0.35, 0); NSMD, mask up to 0.07. p.39 stencil (0.125 mm): pins 0.6 x 0.25,
# exposed pad as two 1.13 x 0.89 apertures (84 %). Pins (p.3, table 5-1): 1 EN, 2 SEL, 3 CFG1, 4 CFG2,
# 5 CFG3, 6 VOUT, 7 LX2, 8 GND, 9 LX1, 10 VIN, thermal pad to GND.
def dsk0010a() -> Footprint:
    pads = []
    for i in range(5):
        y = -1.0 + 0.5 * i
        pads.append(Pad(str(i + 1), "rect", -1.15, y, 0.60, 0.25, mask_margin=0.05))
        pads.append(Pad(str(10 - i), "rect", 1.15, y, 0.60, 0.25, mask_margin=0.05))
    pads.append(Pad("11", "rect", 0, 0, 1.20, 2.00, ("F.Cu", "F.Mask"), mask_margin=0.05))
    pads += [aperture(0, y, 1.13, 0.89) for y in EP_PASTE_Y]
    pads += [Pad("11", "circle", x, y, 0.5, 0.5, ("*.Cu",), drill=0.2) for x, y in ((0, -0.75), (-0.35, 0), (0.35, 0), (0, 0.75))]
    return Footprint(
        "Texas_DSK0010A_WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm_ThermalVias",
        "TI WSON-10 DSK0010A (TPS63900), dibujado desde la hoja SLVSET3D p.38-39 (4218903/C), "
        "con las 4 vías del pad expuesto. Verificar",
        "WSON DSK0010A TPS63900", pads, (1.25, 1.25), (1.7, 1.5), (-1.65, -1.45),
        model="WSON-10_L2.5-W2.5-W0.50-TL-EP.wrl")


EP_PASTE_Y = (-0.545, 0.545)  # centres of the two 1.13 x 0.89 apertures (p.39, measured)


# TI BQ25180 (YBG0008, DSBGA-8, 1.59 x 1.04 mm, 0.4 mm pitch). SLUSE99C p.52 "Package outline" (4229296/A):
# body D 1.57-1.61 x E 1.02-1.06, balls Ø0.23-0.27. p.53 "Example board layout": 8X Ø0.23 copper, non solder
# mask defined (preferred), mask opening at most 0.05 larger all around. p.54 "Example stencil design":
# 8X 0.25 square apertures with R0.05 corners on a 0.1 mm stencil. Drawn rotated 90° from TI's top view
# (rows A-D along x, column 1 at +y), as the EasyEDA footprint it replaces (pads of 0.184, paste equal to
# the copper: area ratio 0.46). Mask 0.035 around the pad: 0.10 mm of mask web between balls.
YBG_BALLS = {"A1": (-0.6, 0.2), "A2": (-0.6, -0.2), "B1": (-0.2, 0.2), "B2": (-0.2, -0.2),
             "C1": (0.2, 0.2), "C2": (0.2, -0.2), "D1": (0.6, 0.2), "D2": (0.6, -0.2)}


def ybg0008() -> Footprint:
    pads = [Pad(ball, "circle", x, y, 0.23, 0.23, ("F.Cu", "F.Mask"), mask_margin=0.035) for ball, (x, y) in YBG_BALLS.items()]
    pads += [aperture(x, y, 0.25, 0.25, rratio=0.2) for x, y in YBG_BALLS.values()]
    return Footprint(
        "Texas_YBG0008_DSBGA-8_1.6x1.04mm_P0.4mm",
        "TI DSBGA-8 YBG0008 (BQ25180), dibujado desde la hoja SLUSE99C p.52-54 (4229296/A): cobre Ø0,23 NSMD, "
        "pasta cuadrada de 0,25 con radio 0,05 para un stencil de 0,1 mm. Verificar",
        "DSBGA YBG0008 BQ25180", pads, (0.8, 0.52), (0.85, 0.57), (-0.95, 0.45),
        model="DSBGA-8_L1.6-W0.9-H0.5-R2-C4-P0.40-BL.wrl")


# Spring contacts of the contact insert (B-909): five Same Sky CPG-03-SMT-TR pogo pins (J601 to J605) on the
# bottom side, one per signal, chosen on 29/11/2026. Since 14/11/2026 the five hard-gold pins are sealed in an
# insert of the bottom lid (ADR 0105); each pogo presses on the inner end of one of them. Data sheet rev. 1.02
# (01/05/2026), "Mechanical drawing" (p.2): flange Ø2.00, body Ø1.50 and 2.00 high, plunger Ø1.00, free height
# 3.30, working height 2.50 (2.20 at full compression), recommended pad Ø2.20 (DigiKey lists Ø2.00). Pad Ø2.10 here:
# 0.05 mm of fillet around the Ø2.00 flange, and 0.2 mm to the SYS track that runs between J602 and J603 on L6
# (with Ø2.20 it was 0.16 mm, and the GND vias beside it leave no room to move it). No stencil data in the
# sheet: paste equal to the pad. They come with a pick-up cap (Ø1.90 x 4.40, p.2), removed after reflow. 1 A, 50 mΩ
# at working height, 25-65 gf at mid stroke, 10,000 cycles, 10 µin gold. Placed at board x = 18 to 32 (3.5 mm
# pitch), y = 7, left to right seen from the patch side: D+, D-, GND, DETECT, VBUS (docs/hardware/
# pod-v0-ubicacion-y-carcasa.md, section 6). The dock's leaf contacts keep the make order GND first, DETECT last.
def cpg03() -> Footprint:
    return Footprint(
        "SameSky_CPG-03-SMT-TR_Pogo_D2.1mm",
        "Pogo pin SMD Same Sky CPG-03-SMT-TR (ex CUI), dibujado desde su hoja rev. 1.02 p.2: pad redondo de 2,10 (la hoja pide 2,20 y DigiKey 2,00), "
        "brida de 2,00, cuerpo de 1,50, altura libre 3,30 y de trabajo 2,50. Trae una tapa de pick and place que se "
        "saca después del reflujo. Verificar",
        "pogo pin CPG-03-SMT-TR Same Sky resorte contacto base", [Pad("1", "circle", 0, 0, 2.1, 2.1)],
        (1.0, 1.0), (1.25, 1.25), None, model="SameSky_CPG-03-SMT-TR.step",
        comments=[("circle", 0, 0, 0.75), ("text", "Cuerpo Ø1,5; émbolo Ø1,0", 0, 1.8)])


# Quectel LC29H (AA, EA and the rest of the series), LCC-24, 12.2 x 16.0 mm (H2.7 mm in Quectel's part).
# From Quectel's official footprint, "LC29H(AA,AI,BA,CA,DA,EA,TI) Footprint&Part V1.4" (2026-07-03, Altium
# PcbDoc), through the numeric table datos/Quectel_LC29H_Footprint_V1.4.csv (altium_pads.py; the vendor file
# is not committed). Pads 2.5 x 0.8 obround ("round" in Altium) at x = -/+6.10, pitch 1.1, pin 1 at
# y = -7.0, 3.0 mm gap between pins 7/8 and 17/18; solder mask 0.05 mm per pad (manual in the pad), paste
# equal to the copper (rule of 0). Courtyard: Quectel's 15.1 x 16.4 mm boundary (Mechanical 5); silkscreen
# as Quectel's: body top and bottom edges, corner ticks and the pin 1 triangle outside the body. The same
# land pattern as the Hardware Design V1.3 and V1.4, figure 19 (p.47 and p.46), from which it was first drawn;
# 3 mm from other parts (section 5.3).
LC29H_TABLE = DATA / "Quectel_LC29H_Footprint_V1.4.csv"
LC29H_SILK = [(-6.1, -8.0, 6.1, -8.0), (-6.1, 8.0, 6.1, 8.0),
              (-6.1, -7.75, -6.1, -8.0), (6.1, -7.75, 6.1, -8.0), (-6.1, 8.0, -6.1, 7.75), (6.1, 8.0, 6.1, 7.75),
              (-8.1035, -6.6465, -8.1035, -7.3536), (-8.1035, -7.3536, -7.75, -7.0), (-8.1035, -6.6465, -7.75, -7.0)]


def vendor_pads(path: Path) -> list:
    """Pads from a table written by altium_pads.py (top-layer SMD, "round" = obround, paste = copper)."""
    shapes = {"round": "oval", "rect": "rect"}
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if not line.startswith("#")]
    pads = []
    for row in csv.DictReader(lines):
        if row["layer"] != "top" or float(row["hole_mm"]) or float(row["rotation_deg"]) or float(row["paste_margin_mm"]):
            raise ValueError(f"{path.name}: pad {row['pad']} fuera de lo soportado")
        pads.append(Pad(row["pad"], shapes[row["shape"]], float(row["x_mm"]), float(row["y_mm"]),
                        float(row["w_mm"]), float(row["h_mm"]), mask_margin=float(row["mask_margin_mm"])))
    return pads


def lc29h() -> Footprint:
    return Footprint(
        "Quectel_LC29H_LCC-24_12.2x16.0mm_P1.1mm",
        "Quectel LC29H (todas las variantes), desde el footprint oficial de Quectel (Footprint&Part V1.4, "
        "2026-07-03): pads ovalados de 2,5 x 0,8 mm, paso 1,1, máscara de 0,05 mm. Verificado",
        "Quectel LC29H GNSS L1 L5 LCC", vendor_pads(LC29H_TABLE), (6.1, 8.0), (7.55, 8.2), None,
        model="GPSM-SMD_24P-L16.0-W12.2-P1.10-TL.wrl", model_rotate=270,
        silk=[(*line, 0.1) for line in LC29H_SILK],
        comments=[("text", "3 mm libres a otras partes (Quectel 5.3)", 0, 8.85)])


# Qorvo DWM3000 (13.0 x 22.7 mm, 24 pads). Data sheet Rev B (May 2021), figure 14 "land pattern"
# (p.22), figure 13 (p.21) and section 6.1, figure 10 (p.19); the bottom-row offset (pin 8 centre to the
# bottom row, 2.30 mm) from Qorvo's land pattern drawing on forum.qorvo.com ("DWS3000 Land Pattern").
# Pads 2.45 x 1.00, pitch 1.40, side rows 0.20 inside the long edges, bottom row 0.20 inside the bottom
# edge. The antenna part (9.775 mm beyond the ground boundary, 12.925 mm above the bottom edge) has no
# metal on any layer; Qorvo also asks for about 10 mm without metal on each side of it (figure 10).
def dwm3000() -> Footprint:
    side = [-6.15 + 1.4 * i for i in range(8)]  # pins 1-8, top down
    pads = [Pad(str(i + 1), "rect", -6.30, y, 2.45, 1.00) for i, y in enumerate(side)]
    pads += [Pad(str(9 + i), "rect", -4.9 + 1.4 * i, 5.95, 1.00, 2.45) for i in range(8)]
    pads += [Pad(str(24 - i), "rect", 6.30, y, 2.45, 1.00) for i, y in enumerate(side)]
    bottom, top = 6.15, 6.15 - 22.7
    ground = bottom - 12.925
    return Footprint(
        "Qorvo_DWM3000",
        "Qorvo DWM3000, dibujado desde la hoja Rev B (figuras 13 y 14) y el land pattern del foro de Qorvo, "
        "con el keep-out de la antena en todas las capas. Verificar",
        "Qorvo DWM3000 UWB", pads, (6.5, 11.35), (7.55, 12.125), (-7.9, -6.15),
        body_y=-5.2, courtyard_y=-4.675, keepouts=[("DWM3000_ANTENA", ("*.Cu",), (), [(-6.5, top), (6.5, top), (6.5, ground), (-6.5, ground)])],
        comments=[("line", -16.5, ground, 16.5, ground),
                  ("text", "Sin metal a los lados de la antena: unos 10 mm (Qorvo 6.1)", 0, top - 1),
                  ("text", "Límite de tierra", 0, ground + 0.6)])


# Analog Devices ADXL372 (CC-16-4, LGA-16, 3.25 x 3.00 x 1.06 mm). Data sheet Rev. B, figure 54
# "Recommended PWB land pattern" (p.55) and figure 55 (outline, p.56): side lands 0.925 x 0.30 at
# x = -/+1.2875 (pins 1-5 down the left, 9-13 up the right), top and bottom lands 0.30 x 0.80 at
# y = -/+1.275 (6-8 left to right along the bottom, 14-16 right to left along the top), pitch 0.5.
def adxl372() -> Footprint:
    rows = [-1.0 + 0.5 * i for i in range(5)]
    pads = [Pad(str(1 + i), "rect", -1.2875, y, 0.925, 0.30) for i, y in enumerate(rows)]
    pads += [Pad(str(6 + i), "rect", -0.5 + 0.5 * i, 1.275, 0.30, 0.80) for i in range(3)]
    pads += [Pad(str(13 - i), "rect", 1.2875, y, 0.925, 0.30) for i, y in enumerate(rows)]
    pads += [Pad(str(16 - i), "rect", -0.5 + 0.5 * i, -1.275, 0.30, 0.80) for i in range(3)]
    return Footprint(
        "Analog_CC-16-4_LGA-16_3.25x3mm_P0.5mm",
        "ADI LGA-16 CC-16-4 (ADXL372), dibujado desde la hoja Rev. B, figura 54 (p.55). Verificar",
        "LGA-16 CC-16-4 ADXL372", pads, (1.625, 1.5), (2.0, 1.95), (-1.95, -1.45),
        model="LGA-16_L3.3-W3.0-H1.1-P0.50-TL.wrl")


# Qualcomm RF360 B39162B8389P810 (dual-band L1 + L5 SAW, 1.4 x 1.1 mm, 5 pads). Data sheet p.5, figure 2
# "Land pattern" (thru view, numbered like the top view on the same page): five lands 0.30 x 0.375,
# pad 1 (IN) at (-0.50, 0), 5 and 4 (GND, OUT) along the top, 2 and 3 (GND) along the bottom, rows at
# y = -/+0.2875 (from the printed 0.1 to the body edge). No mask or stencil data: mask 0.05, paste = copper.
def b8389() -> Footprint:
    lands = {"1": (-0.5, 0), "5": (0, -0.2875), "4": (0.5, -0.2875), "2": (0, 0.2875), "3": (0.5, 0.2875)}
    pads = [Pad(num, "rect", x, y, 0.30, 0.375, mask_margin=0.05) for num, (x, y) in lands.items()]
    return Footprint(
        "Qualcomm_B39162B8389P810_1.4x1.1mm",
        "SAW L1 + L5 Qualcomm RF360 B39162B8389P810, dibujado desde la hoja (p.5, figura 2). Verificar",
        "SAW GNSS L1 L5 B8389", pads, (0.7, 0.55), (0.95, 0.85), (-0.95, -0.4),
        model="FILTER-SMD_5P-L1.4-W1.1_RSFPXXXXD.wrl")


# Infineon BGA525N6 (PG-TSNP-6-10, 1.1 x 0.7 mm). Data sheet v1.2, figure 4 "Footprint recommendation"
# (PDF p.13): six 0.25 x 0.25 copper lands at 0.4 pitch, rows at y = -/+0.2, Ø0.25 paste apertures;
# NSMD mask openings of about 0.35 (measured on the figure, with an optional mask dam). Top view with
# pin 1 at the lower left: 1 GND, 2 VCC, 3 AO along the bottom, 4 CTRL2, 5 AI, 6 CTRL1 along the top.
def bga525n6() -> Footprint:
    lands = {"1": (-0.4, 0.2), "2": (0, 0.2), "3": (0.4, 0.2), "4": (0.4, -0.2), "5": (0, -0.2), "6": (-0.4, -0.2)}
    pads = [Pad(num, "rect", x, y, 0.25, 0.25, ("F.Cu", "F.Mask"), mask_margin=0.05) for num, (x, y) in lands.items()]
    pads += [Pad("", "circle", x, y, 0.25, 0.25, ("F.Paste",)) for x, y in lands.values()]
    return Footprint(
        "Infineon_PG-TSNP-6-10_1.1x0.7mm_P0.4mm",
        "Infineon PG-TSNP-6-10 (BGA525N6), dibujado desde la hoja v1.2, figura 4 (PDF p.13). Verificar",
        "TSNP-6 BGA525N6 LNA GNSS", pads, (0.55, 0.35), (0.8, 0.6), (-0.7, 0.55),
        model="TSNP-6_L1.1-W0.7-H0.4-P0.40-BL.wrl")


# Taoglas GVLB258.A (passive stacked L1 + L5 patch, 25 x 25 x 8.12 mm, one Ø0.8 pin). Data sheet
# SPE-21-8-082-H: section 3 "Mechanical Drawing" (p.6: 25 x 25 base, 18 x 18 top element with the
# chamfered corner at the top right, pin 2.5 +/- 0.3 mm from the centre towards the bottom of the front
# view, Ø0.8 +/- 0.1), 4.2 "Antenna Footprint" (p.9: plated hole Ø1.0, top pad Ø1.2, bottom pad Ø2.2) and
# 4.3 "Copper Clearance" (p.10: Ø3.0 without copper on the top and every other layer, Ø3.5 on the
# bottom). Checked on 02/12/2026 against Taoglas' "GVLB258.A v1.0" DXF (pin 2.5 mm from the centre, hole
# Ø1.0, pads Ø1.2 / Ø2.2, cutouts Ø3.0 / Ø3.5, 25 x 25 outline with R3.8 corners) and their STEP (pin Ø0.8
# 2.4 mm long, 4.0 mm base, 18 x 18 top element 4.12 mm high and shifted 1.5 mm from the centre towards
# the pin, so the shoulder is 5.0 mm wide away from the pin, 2.0 mm on the pin side and 3.5 mm on the
# sides). The vendor files are not committed (unknown license). Origin at the pin. The clearances are keep-outs
# for pours, tracks and vias (the pin's own pad stays allowed). The feed leaves on B.Cu from the Ø2.2 pad
# (the ceramic covers the top and its ground), so the bottom one has to let that one track through: KiCad
# keep-outs cannot filter by net, so on B.Cu only tracks are allowed and the RF_50 rules keep other nets
# 0.5 mm from the feed (hardware/README.md).
GVLB258_PIN_Y = 2.5  # pin below the centre of the body, front view (section 3)


def gvlb258() -> Footprint:
    def circle(r, steps=24):
        return [(r * math.cos(2 * math.pi * k / steps), r * math.sin(2 * math.pi * k / steps)) for k in range(steps)]
    # Ø1.3 instead of the sheet's Ø1.2: 0.15 mm of ring around the Ø1.0 hole, PCBWay's minimum in
    # pod-v0.kicad_dru (with Ø1.2 the board DRC fails); it stays well inside the Ø3.0 clearance.
    pads = [Pad("1", "circle", 0, 0, 1.3, 1.3, ("*.Cu", "*.Mask"), drill=1.0),
            Pad("1", "circle", 0, 0, 2.2, 2.2, ("B.Cu", "B.Mask"))]
    cy = -GVLB258_PIN_Y
    return Footprint(
        "Taoglas_GVLB258.A_25x25mm",
        "Patch pasivo L1 + L5 Taoglas GVLB258.A, dibujado desde la hoja SPE-21-8-082-H (secciones 3, 4.2 y 4.3). "
        "Pin, pads y despejes verificados contra el DXF v1.0 de Taoglas (02/12/2026). "
        "Pide un plano de tierra de 70 x 70 mm; el ajuste sobre una tierra chica se mide en el banco",
        "antena patch GNSS L1 L5 Taoglas GVLB258", pads, (12.5, 12.5), (12.75, 12.75), None,
        attr="through_hole", body_y=cy, courtyard_y=cy, model="Taoglas_GVLB258.A_25x25mm.step",
        keepouts=[("GVLB258_DESPEJE_SUP", ("F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu"), ("pads",), circle(1.5)),
                  ("GVLB258_DESPEJE_INF", ("B.Cu",), ("pads", "tracks"), circle(1.75))],
        fab_texts=[("Elemento 18 x 18, 1,5 hacia el pin", 0, cy - 7.5, 0.6)],
        comments=[("text", "Esquina chaflanada arriba a la derecha (sección 3)", 0, cy - 10.5),
                  ("text", "Pin a 2,5 mm del centro (DXF de Taoglas v1.0)", 0, 1.5),
                  ("text", "Plano de tierra recomendado 70 x 70 mm", 0, cy + 9),
                  ("text", "Alimentación por B.Cu desde el pad de 2,2 mm; nunca DC", 0, cy + 10)])


# KYOCERA AVX M620720 (ISM 868/915 MHz ceramic chip antenna, 6.00 x 2.00 x 1.08 mm, pins 1 Feed, 2 Dummy,
# 3 Ground). Data sheet TDS-ANT-0048 rev. 4 (p.2 "Antenna Dimensions", p.5 "Board Layout", an image only) and,
# since 04/12/2026, AVX's DXF of the demo board M620720-01 (M620720-01_Layout_D-01.dxf, public download on
# kyocera-avx.com; not committed, its license is unknown). Every number below matches that DXF within 0.1 mm.
# Drawing frame: board edge at the top, x along the edge from the feed end of the antenna (pin 1 on the left),
# y down from the antenna's outer edge. In the DXF the body spans y 0 to 2.0; copper of pins 1 and 3 from -0.1 to
# 2.1 and of pin 2 from 0 to 2.0; here the three pads are 2.1 deep (y 0 to 2.1: pins 1 and 3 are 0.1 mm shorter on the edge side, pin 2 0.1 mm longer inward): pin 1
# x -0.1 to 1.0, pin 2 2.45 to 3.55, pin 3 5.0 to 6.1. The copper arm of pin 3 (copper only, under the mask) runs
# along the edge to x 14.4, 0.8 wide as in the DXF (there y -0.1 to 0.7; here 0 to 0.8, so the copper keeps
# 0.3 mm to the board edge), where the tuning capacitor P1 (0402, pads 13.9-14.4 and 14.9-15.4, y -0.1 to 0.7)
# goes to the ground beyond the cut-out. The 50 ohm feed leaves pin 1 straight inward, about 1 mm from the ground
# on its feed-end side (DXF: a 1.1 mm line, x -0.1 to 1.0, with the ground at x -1.1), with the shunt P2 (0402,
# pads -1.6 to -1.1 and -0.6 to -0.1, y 2.4 to 3.2) on its outer side to that ground. No metal on any layer from
# x -1.1 to 14.9 and from the edge to y 10.65 (the DXF's bottom metal; its top metal steps in to x -0.6 below
# y 8.2 next to the feed; here it is the full rectangle). AVX puts the copper 0.2 mm from the board edge (0.3 to
# the body); here 0.3 mm (PCBWay's copper-to-edge minimum, pod-v0.kicad_dru), so the keep-out is 10.95 mm deep.
# The DXF opens the mask of pins 1 and 3 at 1.0 x 2.0 (inside the copper, over the body) and of pin 2 at
# 1.1 x 2.0; here the opening follows the copper.
# Footprint frame = the drawing, NOT mirrored: origin at the centre of the body, board edge on the -y side
# (y = -1.35) and pin 1 (feed) on the -x end at rotation 0. On the pod's bottom edge it goes rotated 180 deg
# (pin 1 on the right, the arm and P1 to the left). The courtyard covers the body and the three pads only, so
# the 0402 courtyards of P1 (C314) and P2 (C313) at their drawing places do not overlap it; the arm is
# copper of pad 3 outside the courtyard. P1, P2 and the feed are drawn on Cmts.User.
M620720_EDGE = 0.3  # copper of the antenna to the board edge (AVX's DXF: 0.2)


def m620720() -> Footprint:
    def fx(xd):  # drawing x (from the feed end) to footprint x
        return xd - 3.0

    def fy(yd):  # drawing y (down from the antenna's outer edge) to footprint y
        return yd - 1.05

    pads = [Pad("1", "rect", fx(0.45), 0, 1.1, 2.1), Pad("2", "rect", 0, 0, 1.1, 2.1), Pad("3", "rect", fx(5.55), 0, 1.1, 2.1)]
    # The arm of pin 3: copper only, under the solder mask as in AVX's drawing (no paste); P1's own pad opens it.
    ax, ay = fx(6.1) + 0.2, fy(0.4)
    arm = [(fx(6.0) - ax, fy(0.0) - ay), (fx(14.4) - ax, fy(0.0) - ay), (fx(14.4) - ax, fy(0.8) - ay),
           (fx(6.0) - ax, fy(0.8) - ay)]
    pads.append(Pad("3", "custom", ax, ay, 0.4, 0.8, ("F.Cu",), poly=arm))
    edge = fy(-M620720_EDGE)
    keepout = [(fx(-1.1), edge), (fx(14.9), edge), (fx(14.9), fy(10.65)), (fx(-1.1), fy(10.65))]
    crt_top, crt_bottom = fy(-0.25), fy(2.3)  # pads + 0.25 toward the edge; 2.3 stays clear of P2 (from 2.33)
    return Footprint(
        "KyoceraAVX_M620720_6.0x2.0mm",
        "Antena chip ISM 868/915 MHz KYOCERA AVX M620720, verificada contra el DXF de la placa de evaluación de AVX "
        "(M620720-01_Layout_D-01, 04/12/2026; hoja TDS-ANT-0048 rev. 4), en la misma orientación que el dibujo (borde de "
        "la placa arriba, pin 1 a la izquierda; en el borde de abajo del pod va girada 180°): pads, brazo del pin 3 "
        "de 0,8 mm hasta P1 y despeje de 16,0 x 10,95 mm en todas las capas (solo la alimentación de 50 ohm y los pads "
        "de P1 y P2 entran). Cobre a 0,3 mm del borde (AVX: 0,2)",
        "antena chip LoRa 868 915 MHz KYOCERA AVX M620720", pads, (3.0, 1.0), (3.35, (crt_bottom - crt_top) / 2),
        (fx(-0.5), 0), courtyard_y=(crt_top + crt_bottom) / 2, ref_at=(0, fy(3.9)),
        model="KyoceraAVX_M620720_6.0x2.0mm.step",
        keepouts=[("M620720_DESPEJE", ("*.Cu",), ("tracks", "pads"), keepout)],
        comments=[("line", fx(-1.1), edge, fx(14.9), edge),
                  ("text", "Borde de la placa (0,3 mm del cobre)", fx(6.9), edge - 0.6),
                  ("line", fx(13.9), fy(0.0), fx(15.4), fy(0.0)), ("line", fx(13.9), fy(0.8), fx(15.4), fy(0.8)),
                  ("text", "P1 (C314) a GND", fx(14.65), fy(1.4)),
                  ("line", fx(-1.6), fy(2.4), fx(-0.1), fy(2.4)), ("line", fx(-1.6), fy(3.2), fx(-0.1), fy(3.2)),
                  ("text", "P2 (C313)", fx(-0.85), fy(3.9)),
                  ("line", fx(0.45), fy(2.1), fx(0.45), fy(10.65)),
                  ("text", "Alimentación de 50 ohm (L1)", fx(4.5), fy(6.0)),
                  ("text", "Sin metal en ninguna capa (DXF de AVX, placa M620720-01)", fx(6.9), fy(9.0))])


# LiPo cell 603040 (30 x 40 x 6 mm pouch), visual only: the cell is not soldered to the board (its cable goes to
# J101) and is not in the schematic. It sits 1.0 mm under the bottom face at board x 12-42, y 14-54
# (docs/hardware/pod-v0-ubicacion-y-carcasa.md; CELDA in carcasa/generar_carcasa.py), so on the board this
# footprint (BT1) goes on the bottom side at (27; 34), locked. No pads, no copper, silkscreen or courtyard: only
# the body outline on F.Fab and the 3D model (hardware/tools/modelos_3d.py). Not in the schematic (board_only),
# the BOM or the pick and place, so it changes no fabrication output and no DRC parity.
def celda603040() -> Footprint:
    return Footprint(
        "Celda_603040_3D",
        "Celda LiPo 603040 (30 x 40 x 6 mm) solo para la vista 3D y el STEP de la placa: va a 1,0 mm de la cara de "
        "abajo, fuera de la placa. Sin pads ni cobre, serigrafía o courtyard; fuera del esquemático, la BOM y el pick "
        "and place",
        "celda LiPo 603040 bateria 3D", [], (15.0, 20.0), None, None,
        attr="board_only exclude_from_pos_files exclude_from_bom allow_missing_courtyard",
        model="Celda_603040_3D.step", ref_hidden=True, ref_at=(0, 0))


FOOTPRINTS = [bmd340, rpw0010a, dsk0010a, ybg0008, cpg03, lc29h, dwm3000, adxl372, b8389, bga525n6, gvlb258, m620720, celda603040]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="no escribe: falla si algún archivo cambiaría")
    args = parser.parse_args()
    stale = []
    for build in FOOTPRINTS:
        fp = build()
        path = LIB / f"{fp.name}.kicad_mod"
        text = render(fp)
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(path.name)
            if not args.check:
                path.write_text(text, encoding="utf-8")
    if args.check and stale:
        print("Desactualizados (correr footprints_hoja.py):", ", ".join(stale))
        return 1
    print("Footprints al día." if args.check else f"Escritos: {len(stale)} archivos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
