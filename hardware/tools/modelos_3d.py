"""Own 3D models (STEP) of hardware/lib/pod.3dshapes for the parts that have no usable public model (B-909).

Simple shapes drawn from the numbers of each datasheet, only to see the board complete in KiCad's 3D viewer and to
export the board to mechanical CAD (housing): body, terminations and the marks needed to check the orientation.
No vendor 3D or CAD file is copied (their licenses are unknown); the dimensions and their sources are next to each
model below and in hardware/lib/README.md.

Frame of every model = KiCad's footprint frame, so the footprint carries it with offset 0 and rotation 0: origin at
the footprint origin, X to the right, Y UP (KiCad's footprint Y goes down: footprint y = -model y), Z up from the
board surface, in mm. KiCad mirrors the models of bottom-side footprints by itself, so those are drawn as if on top.

Needs CadQuery (not in CI; the STEP files are committed):

    uv run -q --no-project --with cadquery python hardware/tools/modelos_3d.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parents[1] / "lib" / "pod.3dshapes"

# Colours (RGB 0-1)
CERAMIC = (0.86, 0.84, 0.78)
SILVER = (0.60, 0.61, 0.64)
GOLD = (0.85, 0.68, 0.25)
BAR_BLUE = (0.05, 0.12, 0.45)
MODULE_PCB = (0.06, 0.18, 0.30)
COPPER_TRACE = (0.78, 0.58, 0.30)
POUCH = (0.62, 0.63, 0.66)
KAPTON = (0.85, 0.55, 0.10)


def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cylinder(x, y, z0, z1, d) -> cq.Workplane:
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


# ---------------------------------------------------------------------------
# Taoglas GVLB258.A (AE201): stacked passive L1 + L5 patch. Data sheet SPE-21-8-082-H, section 3 (25 x 25 base,
# 18 x 18 upper element with its chamfered corner at the top right of the front view, 8.12 +/- 0.4 mm total, pin
# Ø0.8 2.5 mm from the centre towards the bottom of the front view) and the measures read on 02/12/2026 and
# 05/12/2026 from Taoglas' STEP and DXF v1.0 (not committed): base 4.00 mm high with R3.8 corners, upper element
# 4.12 mm high and shifted 1.5 mm from the centre towards the pin, silver top electrode 15.7 x 15.7 x 0.1, pin 2.4 mm
# long below the base (it goes through the 1.6 mm board; it is cut to length before mounting). Origin at the pin
# (the footprint's origin): body centre at footprint y -2.5 (model y +2.5), element centre at model y +1.0.
def gvlb258() -> cq.Assembly:
    base_y, elem_y = 2.5, 1.0
    base = (cq.Workplane("XY").center(0, base_y).rect(25.0, 25.0).extrude(4.0)
            .edges("|Z").fillet(3.8))
    elem_pts = [(-9.0, -9.0), (9.0, -9.0), (9.0, 6.5), (6.5, 9.0), (-9.0, 9.0)]  # chamfer at the top right
    elem = (cq.Workplane("XY").workplane(offset=4.0).center(0, elem_y).polyline(elem_pts).close().extrude(4.12))
    top_pts = [(-7.85, -7.85), (7.85, -7.85), (7.85, 4.85), (4.85, 7.85), (-7.85, 7.85)]
    top = cq.Workplane("XY").workplane(offset=8.12).center(0, elem_y).polyline(top_pts).close().extrude(0.1)
    pin = cylinder(0, 0, -2.4, 0.0, 0.8)
    assy = cq.Assembly(name="GVLB258.A")
    assy.add(base, name="base", color=cq.Color(*CERAMIC))
    assy.add(elem, name="elemento", color=cq.Color(*CERAMIC))
    assy.add(top, name="electrodo", color=cq.Color(*SILVER))
    assy.add(pin, name="pin", color=cq.Color(*SILVER))
    return assy


# ---------------------------------------------------------------------------
# u-blox BMD-340 (U301): nRF52840 module, 15.0 x 10.2 x 1.9 mm (data sheet UBX-19033353 R13, section 7 and figure 12),
# PCB antenna at the -x end (the footprint's RF keep-out, x -7.5 to -3.1), shield can over the rest. The split of the
# 1.9 mm between substrate and can and the can outline are not in the sheet: substrate 0.9 mm, can 1.0 mm, inset
# 0.2 mm from the edges, from x -2.9 (just past the keep-out) to 7.3. Antenna drawn as a copper meander on the
# substrate (not to scale).
def bmd340() -> cq.Assembly:
    pcb_t = 0.9
    pcb = box(-7.5, 7.5, -5.1, 5.1, 0.0, pcb_t)
    can = box(-2.9, 7.3, -4.9, 4.9, pcb_t, 1.9)
    trace = box(-7.2, -6.9, -4.0, 4.0, pcb_t, pcb_t + 0.03)
    for i, x in enumerate((-6.4, -5.6, -4.8)):
        trace = trace.union(box(x, x + 0.3, -4.0, 4.0, pcb_t, pcb_t + 0.03))
        y = 3.7 if i % 2 == 0 else -4.0
        trace = trace.union(box(x - 0.8, x + 0.3, y, y + 0.3, pcb_t, pcb_t + 0.03))
    assy = cq.Assembly(name="BMD-340")
    assy.add(pcb, name="sustrato", color=cq.Color(*MODULE_PCB))
    assy.add(can, name="blindaje", color=cq.Color(*SILVER))
    assy.add(trace, name="antena", color=cq.Color(*COPPER_TRACE))
    return assy


# ---------------------------------------------------------------------------
# KYOCERA AVX M620720 (AE301): ceramic chip antenna 6.00 x 2.00 x 1.08 mm (TDS-ANT-0048 rev. 4, p.2), white body,
# three terminations under the chip (pin 1 feed at the -x end, pin 2 in the middle, pin 3 ground at the +x end), and
# the printed bar on top at the pin 1 end: 0.65 x 1.66 mm, as AVX's M620720-01 gerbers draw it (layer
# 6-ANTENNA_OUTLINE, read 04/12/2026; docs/hardware/pod-v0.md). Footprint frame: body from drawing y 0 to 2.0, that is
# footprint y -1.05 to 0.95 (model y -0.95 to 1.05), x -3 to 3; terminations under the pads (drawing x 0-0.9,
# 2.5-3.5 and 5.1-6.0). The end terminations wrap the end faces; the middle one wraps the sides 0.3 mm up.
def m620720() -> cq.Assembly:
    y0, y1, h, t = -0.95, 1.05, 1.08, 0.02
    body = box(-3.0, 3.0, y0, y1, 0.0, h)
    feed = box(-3.0 - t, -2.1, y0 - t, y1 + t, 0.0, 0.3).union(box(-3.0 - t, -2.9, y0 - t, y1 + t, 0.0, h))
    mid = box(-0.5, 0.5, y0 - t, y1 + t, 0.0, 0.3)
    ground = box(2.1, 3.0 + t, y0 - t, y1 + t, 0.0, 0.3).union(box(2.9, 3.0 + t, y0 - t, y1 + t, 0.0, h))
    yc = (y0 + y1) / 2
    bar = box(-2.85, -2.20, yc - 0.83, yc + 0.83, h, h + 0.01)
    assy = cq.Assembly(name="M620720")
    assy.add(body, name="ceramica", color=cq.Color(*CERAMIC))
    assy.add(feed, name="pin1_alimentacion", color=cq.Color(*GOLD))
    assy.add(mid, name="pin2", color=cq.Color(*GOLD))
    assy.add(ground, name="pin3_tierra", color=cq.Color(*GOLD))
    assy.add(bar, name="barra_pin1", color=cq.Color(*BAR_BLUE))
    return assy


# ---------------------------------------------------------------------------
# Same Sky CPG-03-SMT-TR (J601 to J605): SMD pogo pin, data sheet rev. 1.02 p.2: flange Ø2.00, body Ø1.50 up to
# 2.00 mm, plunger Ø1.00, free height 3.30 (working height 2.50, 2.20 at full compression). Drawn at the free height
# (as soldered, before the housing presses it). Flange thickness not in the sheet: 0.3 mm. On the bottom side (KiCad
# mirrors it).
def cpg03() -> cq.Assembly:
    flange = cylinder(0, 0, 0.0, 0.3, 2.0)
    body = cylinder(0, 0, 0.3, 2.0, 1.5)
    plunger = cylinder(0, 0, 2.0, 3.3, 1.0).faces(">Z").edges().fillet(0.35)
    assy = cq.Assembly(name="CPG-03-SMT-TR")
    assy.add(flange.union(body), name="cuerpo", color=cq.Color(*GOLD))
    assy.add(plunger, name="embolo", color=cq.Color(*GOLD))
    return assy


# ---------------------------------------------------------------------------
# LiPo cell 603040 (BT1, visual only: it is not on the board, it lies 1.0 mm under the bottom face): 30 x 40 x 6 mm
# pouch at board x 12-42, y 14-54 (docs/hardware/pod-v0-ubicacion-y-carcasa.md, "Celda de 30 x 40 mm"; CELDA and
# Z_PISO in hardware/pod-v0/carcasa/generar_carcasa.py). Footprint Celda_603040_3D, on the bottom side at the centre
# of the cell (27; 34): the model goes from 1.0 to 7.0 mm (KiCad mirrors it under the board). PCM end (with its
# tape) at board y = 54, the end next to J101: footprint +y, model -y.
def celda603040() -> cq.Assembly:
    pouch = box(-15.0, 15.0, -20.0, 20.0, 1.0, 7.0).edges("|Y").fillet(1.5)
    tape = box(-14.0, 14.0, -20.05, -16.5, 2.0, 6.05)
    assy = cq.Assembly(name="LiPo_603040")
    assy.add(pouch, name="sobre", color=cq.Color(*POUCH))
    assy.add(tape, name="pcm", color=cq.Color(*KAPTON))
    return assy


MODELS = {
    "Taoglas_GVLB258.A_25x25mm.step": gvlb258,
    "u-blox_BMD-340_15.0x10.2mm.step": bmd340,
    "KyoceraAVX_M620720_6.0x2.0mm.step": m620720,
    "SameSky_CPG-03-SMT-TR.step": cpg03,
    "Celda_603040_3D.step": celda603040,
}


def main() -> int:
    for name, build in MODELS.items():
        path = OUT / name
        build().export(str(path))
        # Fixed header date and no host path, so re-running the generator does not change the files.
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"FILE_NAME\('[^']*','[^']*'", f"FILE_NAME('{name}','2026-12-05T00:00:00'", text, count=1)
        path.write_text(text, encoding="utf-8")
        print(f"{path.name}: {path.stat().st_size // 1024} KiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
