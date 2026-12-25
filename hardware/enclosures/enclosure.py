#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate Room Companion desktop enclosure STLs and optional CAD previews."""

import argparse
from dataclasses import dataclass
from functools import lru_cache
from math import atan, degrees, radians, tan
from pathlib import Path

import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

# XY lies in the screen plane, +Y is up, +Z is toward the back.
# The dimensions below are in each vendor STEP's original coordinates.
@dataclass(frozen=True)
class Panel:
    name: str
    width: float
    height: float
    active: tuple[float, float]
    step_center_x: float
    step_glass_z: float
    usb: tuple[float, float, float]  # Receptacle mouth center and outward axis +X
    buttons: tuple[tuple[float, float, float], ...]  # Button centers at the outward face
    power: tuple[float, float, float]  # Center of slider travel
    power_position: float  # Paddle offset from mid-travel in the vendor STEP
    module: tuple[float, float, float]  # Portrait LCD module behind the glass: half width, bottom, top
    landscape_flip: bool  # Turn the board over in landscape so its control edge faces up
    tall_edges: tuple[tuple[float, float], tuple[float, float]]  # Portrait x and rear z of the deepest parts by each long edge


PANELS = (
    Panel(
        "ONX2432G028", 56, 78.6, (43.2, 57.6), -2.8, -7.295, (34.625, -0.15, 1.598),
        ((9.25, -24.75, 0.968), (15.1, -24.75, 0.968)), (22.65, -24.938, 0.718), 0.75,
        (25.0, -37.4, 31.8), True, ((-24.73, 15.3), (24.21, 15.8)),
    ),
    Panel(
        "ONX3248G035", 61, 92.44, (48.96, 73.44), 0.22, -7.213, (39, 0, 1.58),
        ((21.15, 27, 0.95), (29.15, 27, 0.95)), (24, -27.3, 0.7), -0.75,
        (27.25, -43.73, 39.22), False, ((-26.95, 15.2), (26.46, 15.7)),
    ),
)
GLASS_Z = 0.19  # Front of the cover glass, just behind the bezel face
GLASS_STACK = 0.93  # Cover glass and its bonded inset layer in the vendor STEP
TAPE = 0.25
# The tape ledge runs around all four edges of the glass.
LEDGE_Z = GLASS_Z + GLASS_STACK + TAPE
SEAT_GAP = 0.5  # Glass pocket clearance per edge
FOOT_RELIEF = 0.3  # Extra clearance in the first layers against elephant's foot
TILT = 23  # The 12 degree case raised 10 mm at the front
WALL = 1.65
LID = 2.8
EPS = 0.04
# Slope of the back cover: extra depth per mm toward the bottom, keyed by
# (portrait, audio). The steeper portrait backs keep the 23 degree cases at
# least as hard to tip backward as the earlier 12 degree ones.
TAPER = {(True, False): 0.30, (True, True): 0.36, (False, False): 0.29, (False, True): 0.29}
# Right-angle USB-C plug envelope, measured from the receptacle mouth.
PLUG_NECK = 6.0  # Neck, up to 13 x 6 mm: a thicker one bears on the display flex
PLUG_REACH = 16.0  # Far side of the plug body
PLUG_BODY = 10.0  # Body thickness, centred on the receptacle
PLUG_GAP = 0.6


def block(x, y, z, w, h, d):
    return cq.Solid.makeBox(w, h, d, cq.Vector(x - w / 2, y - h / 2, z))


def rounded(x, y, z, w, h, d, r):
    return (
        cq.Workplane("XY", origin=(x, y, z))
        .sketch().rect(w, h).vertices().fillet(r).finalize()
        .extrude(d).val()
    )


def hole(x, y, z, diameter, depth):
    return cq.Solid.makeCylinder(diameter / 2, depth, cq.Vector(x, y, z))


def section(x, width, points):
    """Extrude a YZ profile in +X."""
    return cq.Workplane("YZ", origin=(x, 0, 0)).polyline(points).close().extrude(width).val()


def board_turn(panel, portrait):
    """Rotation of the vendor board about Z, in degrees, inside the case."""
    if portrait:
        return -90
    return 180 if panel.landscape_flip else 0


def make_controls(panel, portrait, case_width, top, floor):
    """Captive plungers and a fork that slides over the original power tab."""
    apertures, assembled, endpoints = [], [], []
    turn = board_turn(panel, portrait)
    flip = -1 if turn == 180 else 1
    printable = {}
    for index, position in enumerate((*panel.buttons, panel.power)):
        slider = index == len(panel.buttons)
        x, y, z = position
        x -= panel.step_center_x
        z += GLASS_Z - panel.step_glass_z
        direction = 1 if y > 0 else -1
        # Work in board coordinates; flip maps them to the case in landscape.
        underside = not portrait and direction * flip < 0
        face = direction * case_width / 2 if portrait else flip * (floor(z) if underside else top)
        reach = direction * (face - y)
        # Controls on the top edge of a landscape case rest on the board by
        # gravity. The glass can sit up to SEAT_GAP lower than nominal, so
        # they stand well proud and can sink that far and still be pressed.
        on_top = not portrait and not underside
        sink = 0.2 + SEAT_GAP + 0.3 if on_top else 0.45
        tip = reach - 1.05 if underside else reach + (2.0 if on_top else 0.85)
        # Underside flanges stay clear of the sloping floor across their width.
        shoulder = reach - WALL - (0.5 + 2.8 * (floor(1) - floor(0)) if underside else 0.35)

        def place(shape, shift=0):
            placed = shape.rotate((0, 0, 0), (1, 0, 0), -90 * direction).translate(
                (x + shift, y, z)
            )
            if turn:
                placed = placed.rotate((0, 0, 0), (0, 0, 1), turn)
            return placed

        if slider:
            opening = block(0, 0, -EPS, 8.3, 4.0, reach + 8)
            if underside:
                opening = opening.fuse(block(0, 0, reach - 1.7, 9.6, 5.2, 6))
            else:
                # Stand proud of the wall, with a ridge across the travel
                # for the thumb to push against.
                tip = reach + (2.2 if on_top else 1.7)
            stem = block(0, 0, -0.65, 5.8, 3.4, tip + 0.65)
            flange = block(0, 0, shoulder - 1.1, 6.2, 5.6, 1.1)
            fork = block(0, 0, -0.7, 1.8, 3.6, 0.98)
            if underside:
                # Shallow grip grooves keep the recessed end off the desk.
                grooves = [
                    block(0, offset, tip - 0.23, 3.9, 0.42, 0.4)
                    for offset in (-0.8, 0, 0.8)
                ]
                cap = stem.fuse(flange).cut(fork, *grooves).clean()
            else:
                ridge = block(0, 0, tip - EPS, 1.4, 3.4, 1.1 + EPS)
                cap = stem.fuse(flange, ridge).cut(fork).clean()
            printable["power-slider"] = cap
            assembled.append(place(cap, panel.power_position))
            endpoints.extend(place(cap, shift) for shift in (-1.05, 1.05))
            if on_top:
                endpoints.extend(place(cap.translate((0, 0, -sink)), shift) for shift in (-1.05, 1.05))
        else:
            opening = hole(0, 0, -EPS, 4.8, reach + 8)
            if underside:
                opening = opening.fuse(hole(0, 0, reach - 1.7, 5.55, 6))
            cap = hole(0, 0, 0.2, 4.2, tip - 0.2).fuse(
                hole(0, 0, shoulder - 0.9, 5.4, 0.9)
            ).clean()
            printable["button"] = cap
            assembled.append(place(cap))
            endpoints.append(place(cap.translate((0, 0, -sink))))
        apertures.append(place(opening))
    return apertures, assembled, endpoints, printable


def make_case(panel, portrait, audio):
    width, height = (panel.width, panel.height) if portrait else (panel.height, panel.width)
    case_width = width + 4.6
    top = height / 2 + 2.7
    slope = tan(radians(TILT))
    taper = TAPER[portrait, audio]
    max_depth = 70
    span = case_width + 2

    usb_x, usb_y, usb_z = panel.usb
    usb_x -= panel.step_center_x
    usb_z += GLASS_Z - panel.step_glass_z
    plug_back = usb_z + PLUG_BODY / 2
    if portrait:
        # The front edge rests on the desk. The base rises toward the back,
        # so it is deep enough to keep the back of the plug body clear.
        mouth = -usb_x
        bottom = min(mouth - PLUG_REACH - PLUG_GAP - plug_back * slope, -height / 2 - 2.7)
    else:
        # Keep the sloping floor clear of the deepest parts on the lower edge.
        edge, depth = panel.tall_edges[1] if panel.landscape_flip else panel.tall_edges[0]
        edge = -edge if panel.landscape_flip else edge
        bottom = min(-height / 2 - 2.7, edge - WALL - 0.4 - depth * slope)
    low = bottom - 1
    mic_z = 15.3 if portrait else 17.0
    top_depth = mic_z + 7.7 if audio else 20

    def floor(z):
        return bottom + z * slope

    def rear(y):
        return top_depth + (top - y) * taper

    def above_floor(lift):
        return section(-span / 2, span, [
            (floor(0) + lift, 0), (top + 1, 0),
            (top + 1, max_depth), (floor(max_depth) + lift, max_depth),
        ])

    def rear_limit(offset):
        return section(-span / 2, span, [
            (low, -1), (top + 1, -1),
            (top + 1, rear(top + 1) + offset), (low, rear(low) + offset),
        ])

    def on_cover(shape, y):
        return shape.rotate((0, 0, 0), (1, 0, 0), -degrees(atan(taper))).translate(
            (0, y, rear(y))
        )

    if portrait:
        # The reversible plug can point toward either side. Its lead leaves
        # through the matching side notch; both notches open to the underside.
        body_x = usb_x + (PLUG_NECK + PLUG_REACH) / 2
        neck = block(usb_x + (1 + PLUG_NECK) / 2, usb_y, usb_z - 3.0, PLUG_NECK - 1, 13, 6.0)
        gauges, usb_reliefs = [], []
        notch_top = mouth - PLUG_NECK + 0.5
        notch_low = usb_z - PLUG_BODY / 2 - 0.6
        for side in (1, -1):
            plug = block(body_x, usb_y + 9 * side, usb_z - PLUG_BODY / 2, PLUG_REACH - PLUG_NECK, 34, PLUG_BODY)
            lead = cq.Solid.makeCylinder(
                2.6, case_width / 2 + 2 - side * usb_y - 26,
                cq.Vector(usb_y + 26 * side, -body_x, usb_z), cq.Vector(side, 0, 0),
            )
            gauges.append(neck.fuse(plug).rotate((0, 0, 0), (0, 0, 1), -90).fuse(lead))
            usb_reliefs.append(block(
                side * case_width / 2, (notch_top + low - 2) / 2, notch_low,
                2 * WALL + 2, notch_top - low + 2, PLUG_BODY + 1.2,
            ))
        # Open the floor under the plug so it can be fitted from below.
        bay_front, bay_back = LEDGE_Z + 1.4, plug_back + 0.6
        bay_top = floor(bay_back) + WALL + 0.2
        bay = block(0, (low - 2 + bay_top) / 2, bay_front,
                    case_width - 2 * WALL, bay_top - low + 2, bay_back - bay_front)
        usb_reliefs.append(bay)
        desk = section(-span / 2, span, [
            (low - 20, -1), (floor(-1), -1), (floor(max_depth), max_depth), (low - 20, max_depth),
        ])
        if any(gauge.intersect(desk).Volume() > 0.01 for gauge in gauges):
            raise ValueError("The USB-C plug reaches below the desk")
    else:
        # On the 3.5-inch panel the glass limits the width of the plug neck.
        if panel.name == "ONX3248G035":
            gauge = block(usb_x + 3.5, usb_y, usb_z - 2.75, 4, 12.5, 5.5).fuse(
                block(usb_x + 19, usb_y, usb_z - 5, 27, 18, 10)
            )
        else:
            gauge = block(usb_x + 17, usb_y, usb_z - 5, 31, 18, 10)
        start, end = usb_x + 1, case_width / 2 + 2
        relief = block((start + end) / 2, usb_y, usb_z - 6, end - start, 21, 12)
        if panel.landscape_flip:
            # The plug enters from the other side of the turned board.
            gauge, relief = (shape.rotate((0, 0, 0), (0, 0, 1), 180) for shape in (gauge, relief))
        gauges, usb_reliefs = [gauge], [relief]

    outline = rounded(0, (top + low) / 2, 0, case_width, top - low, max_depth, 3.6)
    outer = outline.intersect(above_floor(0)).intersect(rear_limit(LID))
    interior = rounded(
        0, (top + low) / 2, LEDGE_Z + 1.4,
        case_width - 2 * WALL, top - low - 2 * WALL, max_depth, 2.1,
    ).intersect(above_floor(WALL))

    split = rear_limit(0)
    body = outer.intersect(split)
    cover = outer.cut(split)
    # The glass drops in from the front onto a tape ledge around all four
    # edges. The ledge stops short of the LCD module and its folded flex.
    seat = rounded(0, 0, -EPS, width + 2 * SEAT_GAP, height + 2 * SEAT_GAP,
                   LEDGE_Z + EPS, 2.5 + SEAT_GAP)
    relief_gap = SEAT_GAP + FOOT_RELIEF
    relief = rounded(0, 0, -EPS, width + 2 * relief_gap, height + 2 * relief_gap,
                     0.35 + EPS, 2.5 + relief_gap)
    module_half, module_bottom, module_top = panel.module
    window_bottom, window_top = module_bottom - 0.9, module_top + 0.5
    window_width = 2 * (module_half + 0.5)
    if portrait:
        window = rounded(0, (window_bottom + window_top) / 2, LEDGE_Z - EPS,
                         window_width, window_top - window_bottom, 3.5, 1.5)
    else:
        flip = -1 if panel.landscape_flip else 1
        window = rounded(-flip * (window_bottom + window_top) / 2, 0, LEDGE_Z - EPS,
                         window_top - window_bottom, window_width, 3.5, 1.5)
    apertures, controls, endpoints, controls_for_print = make_controls(
        panel, portrait, case_width, top, floor
    )
    # Screw into the cover's tabs from the sides. The shell stays clear so
    # the glass can pass through the rear opening during assembly.
    fastener_rows = (bottom + 22, top - 16)
    tabs, through, pilot = [], [], []
    for y in fastener_rows:
        for side in (-1, 1):
            x = side * case_width / 2
            z = rear(y) - 4
            tab = block(x - side * (WALL + 2.7), y, z - 2.8, 4.8, 7.5, 9)
            tabs.append(tab.intersect(interior).intersect(outer))
            start = cq.Vector(x + side * EPS, y, z)
            direction = cq.Vector(-side, 0, 0)
            through.append(cq.Solid.makeCylinder(1.15, WALL + 0.24, start, direction))
            pilot.append(cq.Solid.makeCylinder(0.85, 5.7, start, direction))
    body = body.cut(interior, seat, relief, window, *usb_reliefs, *apertures, *through)
    cover = cover.fuse(*tabs).cut(*usb_reliefs, *pilot)

    vent_rows = [top - 8 - i * 3.6 for i in range(2 if audio and not portrait else 3)]
    if not audio:
        # Start the lower vents clear of the base, which rises toward the back.
        low_vent = bottom + 21
        while floor(rear(low_vent) + LID) + WALL + 4 > low_vent:
            low_vent += 0.5
        vent_rows += [low_vent + i * 3.6 for i in range(3)]
    vents = [on_cover(rounded(0, 0, -EPS, 31, 1.9, LID + 1, 0.9), y) for y in vent_rows]
    cover = cover.cut(*vents)

    internals = {}
    if audio:
        # The mic lies inside the top wall, just behind the tape ledge and
        # above the main board, facing up.
        mic_ports = [
            cq.Solid.makeCylinder(
                0.8, WALL + 2 * EPS,
                cq.Vector(mic_x + x, top - WALL - EPS, mic_z + z),
                cq.Vector(0, 1, 0),
            )
            for mic_x in (-20, 20) for x in (-2.8, 0, 2.8) for z in (-2.8, 0, 2.8)
        ]
        roof = top - WALL
        # Open-backed channels support the bare PCB at two stations away
        # from the microphones and the central ribbon connector.
        guide_front = mic_z - 4.4
        guide_end = mic_z + 5.5
        guides = []
        for x in (-12, 12):
            rib = block(x, roof - 2.25, guide_front - 1.4, 3.4, 4.5 + EPS, guide_end - guide_front + 1.4)
            slot = block(x, roof - 2.35, guide_front, 3.4 + 2 * EPS, 2.3, guide_end - guide_front + EPS)
            mouth_cut = block(x, roof - 2.35, guide_end - 0.8, 3.4 + 2 * EPS, 2.7, 0.8 + EPS)
            guides.append(rib.cut(slot, mouth_cut))
        # The side fences center the board without bearing on its components.
        fences = [
            block(x, roof - 1.75, guide_front, 1.2, 3.5 + EPS, guide_end - guide_front)
            for x in (-24.8, 24.8)
        ]
        body = body.fuse(*guides, *fences).cut(*mic_ports)

        # Two stops on the closed cover keep the board in the channels.
        stops = [
            block(x, roof - 2.35, guide_end + 0.3, 3.4, 2.5, 8).intersect(outer)
            for x in (-12, 12)
        ]
        cover = cover.fuse(*stops).cut(*vents)
        board_space = block(0, roof - 2.35, guide_front + 0.1, 47.8, 1.8, 9.8)
        internals["mic"] = board_space
        for part in (body, cover, *controls):
            if part.intersect(board_space).Volume() > 0.05:
                raise ValueError("Microphone PCB pocket is obstructed")
        # The Nextion BOX Speaker's tabs are on a 36.6 mm pitch. Its own
        # 31 x 28 x 14.8 mm acoustic box faces the grille with a thin foam gasket.
        # In landscape it sits high enough to clear the sloping floor.
        speaker_y = mouth + 19 if portrait else bottom + 34
        grill = [
            on_cover(hole(x, y, -EPS, 2.2, LID + 1), speaker_y)
            for x in range(-10, 11, 4) for y in range(-10, 11, 4)
            if x * x + y * y < 135
        ]
        speaker_tabs = [-18.3, 18.3]
        cover = cover.fuse(*(
            on_cover(hole(x, 0, -6.5, 6.0, 6.5 + EPS), speaker_y) for x in speaker_tabs
        )).cut(
            *grill, *(on_cover(hole(x, 0, -6.5 - EPS, 1.7, 5.9), speaker_y) for x in speaker_tabs),
        )
        speaker = on_cover(block(0, 0, -15.8, 28, 31, 14.8), speaker_y)
        internals["speaker"] = speaker
        for part in (body, cover, *gauges):
            if part.intersect(speaker).Volume() > 0.05:
                raise ValueError("Speaker space is obstructed")

    parts = (body.clean(), cover.clean())
    for index, control in enumerate((*controls, *endpoints)):
        if any(part.intersect(control).Volume() > 0.05 for part in parts):
            raise ValueError(f"Printed control position {index + 1} intersects the enclosure")
    return parts, gauges, controls, controls_for_print, internals


def export(parts, gauges, controls, controls_for_print, internals, panel, portrait, audio, output, previews):
    orientation = "portrait" if portrait else "landscape"
    trim = "audio" if audio else "plain"
    stem = f"{panel.name.lower()}-{orientation}-{trim}"
    body, cover = parts
    # Print the canted rear face flat on the build plate.
    printable = {
        "bezel": body,
        "back": cover.rotate((0, 0, 0), (1, 0, 0), 180 + degrees(atan(TAPER[portrait, audio]))),
    }
    printable.update(controls_for_print)
    for name, part in printable.items():
        if len(part.Solids()) != 1 or not part.isValid():
            raise ValueError(f"{stem}-{name} must be one valid solid")
        part = part.translate((0, 0, -part.BoundingBox().zmin))
        prefix = f"{panel.name.lower()}-{orientation}" if name in controls_for_print else stem
        cq.exporters.export(part, str(output / "stl" / f"{prefix}-{name}.stl"), tolerance=0.06)
    if panel.name == "ONX3248G035" and portrait and audio:
        # Retain the orientation and detail of the production guide so the
        # coupon tests the same printed channels and end fences.
        top = panel.height / 2 + 2.7
        coupon = body.intersect(block(0, top - 2.9, 9.4, 53, 6, 12.5))
        coupon = coupon.translate((0, 0, -9.4))
        cq.exporters.export(coupon, str(output / "stl" / "mic-guide-fit-coupon.stl"), tolerance=0.06)
    if previews:
        from render import render_case
        render_case(panel, portrait, audio, parts, controls, gauges, internals,
                    output / "renders" / f"{stem}.png")


@lru_cache(maxsize=2)
def read_board(path):
    return cq.importers.importStep(str(path)).val()


def clearance(shape, board):
    distance = BRepExtrema_DistShapeShape()
    distance.LoadS1(shape.wrapped)
    distance.LoadS2(board.wrapped)
    distance.SetMultiThread(True)
    distance.Perform()
    return distance.Value()


def place_board(panel, portrait, step_directory):
    board = read_board(step_directory / f"{panel.name}.stp")
    board = board.translate((-panel.step_center_x, 0, GLASS_Z - panel.step_glass_z))
    turn = board_turn(panel, portrait)
    return board.rotate((0, 0, 0), (0, 0, 1), turn) if turn else board


def verify_fit(panel, portrait, parts, controls, gauges, internals, step_directory):
    board = place_board(panel, portrait, step_directory)
    for name in ("mic", "speaker"):
        if name in internals and clearance(internals[name], board) < 0.5:
            raise ValueError(f"The {name} is within 0.5 mm of the reference board")
    for part in parts:
        if clearance(part, board) < 0.02:
            raise ValueError(f"{type(part).__name__} touches the reference board")
    for gauge in gauges:
        if any(part.intersect(gauge).Volume() > 0.05 for part in (*parts, *controls)):
            raise ValueError("Case obstructs the nominal USB-C plug")
        if clearance(gauge, board) < 0.02:
            raise ValueError("The nominal USB-C overmold crosses the reference board")
    for control in controls:
        if clearance(control, board) < 0.015:
            raise ValueError("Printed control touches the board at rest")
    for i, part in enumerate(parts):
        for other in parts[i + 1:]:
            if part.intersect(other).Volume() > 0.05:
                raise ValueError("Case parts interfere when assembled")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--model", choices=[panel.name for panel in PANELS])
    parser.add_argument("--orientation", choices=["portrait", "landscape"])
    parser.add_argument("--trim", choices=["audio", "plain"])
    parser.add_argument("--previews", action="store_true")
    parser.add_argument("--check-step", type=Path, metavar="DIRECTORY",
                        help="check fit using <model>.stp from OpenNextion")
    args = parser.parse_args()
    (args.output / "stl").mkdir(parents=True, exist_ok=True)
    if args.previews:
        (args.output / "renders").mkdir(parents=True, exist_ok=True)
    for panel in PANELS:
        if args.model and args.model != panel.name:
            continue
        for orientation in ("portrait", "landscape"):
            for trim in ("plain", "audio"):
                if args.orientation and args.orientation != orientation:
                    continue
                if args.trim and args.trim != trim:
                    continue
                print(panel.name, orientation, trim, flush=True)
                portrait = orientation == "portrait"
                audio = trim == "audio"
                parts, gauges, controls, controls_for_print, internals = make_case(panel, portrait, audio)
                if args.check_step:
                    verify_fit(panel, portrait, parts, controls, gauges, internals, args.check_step)
                export(parts, gauges, controls, controls_for_print, internals, panel, portrait, audio,
                       args.output, args.previews)


if __name__ == "__main__":
    main()
