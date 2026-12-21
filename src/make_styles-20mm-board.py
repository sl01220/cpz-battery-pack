#!/usr/bin/env python3
"""CardputerZero battery pack, v27 (smooth geometry: true rounded back edge instead of 0.1 mm steps, fine arcs everywhere; v26: seam lines removed: floor lip flush with the floor, one continuous wall face under the notch; v25: charger-floor lip in the same sloped style as the wall lips; v24: bottom lugs/tongues evenly spaced at -21 and +21; v23: battery rails removed from the plate; v22: small lips all round for the plate to rest on, plate's charger-side corner rounded; v21: battery stop ribs removed, round screw pads, sliver at the strip corner fixed; v20: strip corners rounded, middle rail removed, battery stops turned into ribs in the empty area; v19: plate strip ends below the LEGO holes as in plate-sketch.jpg, shell floor round the holes; v18: board ledge on the top wall removed, plain wall; v17: charger-side notch corner rounded inside, floor gap closed; v16: all inner walls to the empty area removed, plate follows the rounded outline; v15: inner wall between charger corner and battery removed; v14: charger side: no separate pins, two plain pegs printed on the shell; v13: collar recess widened to 6.5 after checking against the LDraw 2780 pin model; far-side holes are closed LEGO Technic pin holes for a standard 2L pin, 4.8 mm, half in the pack and half in the CPZ; solid plate, Type-C shaped socket opening, no lead hole; plain round pin holes, pins pushed in from behind; shell floor covers the charger).
Based on v6 (plate as in plate-sketch.jpg: slides under two lugs on the bottom wall, two screws at the top).
Based on v5. Two pieces + 4 pins.

Outline from the user's sketch (outline-sketch.jpg): the full CPZ back with a notch round the camera,
clipped on with all four Technic holes. New in v5: the charger board lies on the CPZ side with only its
USB-C socket showing, and every outside edge is rounded.

Back piece: outer skin, walls, four clips, room for battery and charger.
Plate: thin frame on the CPZ side, hooks into the bottom wall + two screws; holds the battery in.

Modelling coordinates ("back view"):
  X : left/right looking at the BACK of the CPZ, X = -42 is the charging-port side
  y : up, +27 = CPZ top edge
  w : distance behind the CPZ back face
Values marked ASSUMED depend on parts not measured yet.
"""
import math
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
import trimesh
import manifold3d as m3
from manifold3d import Manifold, CrossSection

RND = m3.JoinType.Round

HX, HY = 42.0, 27.0
RC = 3.5                            # corner radius seen from behind (limit: the battery's square corner)
STYLE = os.environ.get('STYLE', 'round')   # round | apple | m5
RN = 2.5                            # radius of the notch's outer corners
RN_IN = 1.5                         # radius of the notch's inner corners (limit: the camera's view)
RE = 2.5                            # rounding of the back edges (limit: the battery's end)
SKIN = 0.7
PLATE = 0.6
WALL = 0.8
BAT = (69.0, 39.0, 10.0)
BAT_CLR = (0.6, 0.6, 0.4)
BAT_IN = 0.9                        # battery kept this much further from the port-side wall (room for the rounding)
PCB = 1.2                           # charger board thickness                      ASSUMED
BRD = (25.0, 20.0)                  # charger board length, width: 5V2A Type-C module from the listing (USB-A left off)
PARTS_UNDER = 1.6                   # tallest part on the strip of board under the battery (8-pin chip)   ASSUMED
BRD_PARTS = 3.2                     # tallest part on the board (USB-C socket)     ASSUMED
USB_W = 8.9                         # socket width, centred on the board           ASSUMED
PINS = [(-36, 23), (-20, 23), (20, 23), (36, 23)]
NOTCH = 9.8                         # camera notch half width
PIN_HOLE = 4.95
PEG_D, PEG_L = 4.7, 6.0             # plain pegs on the charger side: same diameter as the old pin shaft, no ridge
HEAD = (8.0, 4.0, 0.6)
BEAM = 1.8                          # clip with its own roof: 0.6 web + 0.7 head slot + 0.5
TAB = 1.3                           # clip under the board: 0.6 web + 0.7 head slot, the board closes it
SCREWS = [(19.5, 15.8), (31.5, 15.8)]
TUBE = 8.4                          # outside of the tube a long pin runs in
CB_D, CB = 6.8, 2.2                 # recess for the long pin's head: diameter, depth below the outer face
NAIL_HEAD = (6.4, 1.2)   # M2 countersunk, from the CPZ side
PILOT = 1.7
LUG = 1.6                           # how far the two lugs stick out of the bottom wall
BACK = 1.4                          # far-side pin heads sit between the plate (0.6) and this level
PAD = 1.8                           # plate thickness round the screws
EXT_X1 = NOTCH + WALL + 0.3         # the plate's top extension: from here to the antenna-side wall
EXT_Y2 = 18.5                       # the plate's strip stops below the two LEGO holes, as in the user's sketch
# edge profile per style: EA = how far in from the side the edge starts on the back face, EB = how far down the side
EA, EB, EN = {'cpz': (3.0, 3.0, 2.0), 'round': (2.5, 2.5, 2.0), 'apple': (3.5, 3.5, 3.0), 'm5': (1.8, 1.8, 1.0)}[STYLE]
RN = max(RN, EA)
if STYLE == 'cpz':
    RC = 3.0                        # the CPZ's own corner radius, measured on M5's shell model
    RN = RN_IN = 0.4                # notch corners nearly square, like the CPZ's top band
    NCUT = 0.83                     # 45 degree cut in the notch's two inner corners
    # the CPZ's top band has square back edges and cut-off corners (measured on M5's model): antenna side copied exactly;
    # on the charger side only a 1.2 mm cut fits, because the charger board's corner sits there
    CHOP = [(-HX, -HY), (HX, -HY), (HX, 20.5), (40.0, 22.5), (40.0, 23.0), (39.0, 25.8), (36.0, HY), (-HX + 1.2, HY), (-HX, HY - 1.2)]
    # where the back edge is square instead of rounded: above the CPZ's shoulder line
    SQUARE = [(-50.0, 21.8), (-39.2, 11.0), (39.2, 11.0), (50.0, 21.8), (50.0, 60.0), (-50.0, 60.0)]
TABS_X = (-21.0, 21.0)              # evenly spread: at one quarter and three quarters of the bottom side              # plate hooks in the bottom wall

PK_X1 = -HX + WALL
PK_X2 = PK_X1 + BAT_IN + BAT[0] + BAT_CLR[0]
PK_Y1 = -HY + WALL
PK_Y2 = PK_Y1 + BAT[1] + BAT_CLR[1]
WALL_Y2 = PK_Y2 + WALL
X_END = PK_X2 + WALL
W_PCB = TAB + 0.05                           # underside of the board: it lies on two clips, parts facing away from the CPZ
W_B0 = W_PCB + PCB + PARTS_UNDER + 0.2       # underside of the battery: it sits over the board's chip (20 mm board)
W_BAT = W_B0 + BAT[2] + BAT_CLR[2]           # top of the battery space = inside of the skin
SKIN_IN = W_BAT
T = SKIN_IN + SKIN
DW = (T - 13.85) / 2                         # wall decorations stay centred on the taller walls
BR_X1, BR_X2 = -HX + 1.2, -HX + 1.2 + BRD[0]
BR_Y2 = HY - WALL - 0.3
BR_Y1 = BR_Y2 - BRD[1]
PORT_Y = (BR_Y1 + BR_Y2) / 2 + 0.5   # socket centre: +0.5 toward the top edge, from the user's fit photo 12-20 (board pressed to the wall)
PORT_CLR = 0.4                       # side clearance of the port opening (was 0.2): absorbs photo-measuring error
STACK_H = 6.6                        # both sockets stacked, measured with calipers 12-22 (user's photo)
PORT_VCLR = 0.3                      # clearance above and below the socket stack
PART_W = W_PCB + PCB + BRD_PARTS + 0.3       # highest point of the board's parts, with margin


def box(x1, x2, y1, y2, w1, w2):
    return Manifold.cube([x2 - x1, y2 - y1, w2 - w1]).translate([x1, y1, w1])


def cyl(x, y, w1, w2, d, d2=None, seg=96):
    return Manifold.cylinder(w2 - w1, d / 2, (d2 if d2 is not None else d) / 2, seg).translate([x, y, w1])


def hull(pts):
    return Manifold.hull_points(np.array(pts, dtype=np.float64))


def prism_x(x1, x2, yw):
    return hull([(x, y, w) for x in (x1, x2) for (y, w) in yw])


def ext(cs, w1, w2):
    return Manifold.extrude(cs, w2 - w1).translate([0, 0, w1])


_PSF = None


def terminus_runs(ch):
    """Runs of set pixels (row, first column, end column) of one Terminus 6x12 glyph, read from the console font file."""
    global _PSF
    import gzip, struct
    if _PSF is None:
        d = gzip.open('/usr/share/consolefonts/Uni2-Terminus12x6.psf.gz').read()
        assert d[:4] == b'\x72\xb5\x4a\x86', 'not a PSF2 font'
        _, hdr, flags, n, size, h, w = struct.unpack('<7I', d[4:32])
        table, uni, g = d[hdr + n * size:], {}, 0
        for seq in table.split(b'\xff')[:n]:                 # one entry per glyph: the characters it stands for
            for u in seq.split(b'\xfe')[0].decode('utf-8', 'ignore'):
                uni.setdefault(u, g)
            g += 1
        _PSF = (d, hdr, size, h, w, uni)
    d, hdr, size, h, w, uni = _PSF
    gl, bpr, runs = d[hdr + uni[ch] * size:hdr + (uni[ch] + 1) * size], (w + 7) // 8, []
    for r in range(h):
        bits = [(gl[r * bpr + c // 8] >> (7 - c % 8)) & 1 for c in range(w)] + [0]
        c0 = None
        for c, b in enumerate(bits):
            if b and c0 is None:
                c0 = c
            if not b and c0 is not None:
                runs.append((r, c0, c)); c0 = None
    return runs


def outline2d():
    """Sketch outline: CPZ back with the camera notch, all corners rounded."""
    cs = CrossSection.square([2 * (HX - RC), 2 * (HY - RC)], center=True).offset(RC, RND, 2.0, 128)
    if STYLE == 'cpz':
        cs ^= CrossSection([CHOP])
    cs -= CrossSection.square([2 * NOTCH, 40.0]).translate([-NOTCH, WALL_Y2])
    if STYLE == 'cpz':               # notch corners cut at 45 degrees, so the cut round the rim turns the corner with a slanted facet
        for sg in (1, -1):
            tri = [(sg * (NOTCH + 0.1), WALL_Y2 - 0.1), (sg * (NOTCH + 0.1), WALL_Y2 + NCUT), (sg * (NOTCH - NCUT), WALL_Y2 - 0.1)]
            cs += CrossSection([tri if sg > 0 else tri[::-1]])
    cs = cs.offset(RN_IN, RND, 2.0, 128).offset(-RN_IN, RND, 2.0, 128)       # inner corners
    return cs.offset(-RN, RND, 2.0, 128).offset(RN, RND, 2.0, 128).simplify(0.003)   # outer corners


def inset(cs, d):
    return cs.offset(-d, RND, 2.0, 128).simplify(0.003) if d > 0 else cs


_DOME = {}


def edge_body(a, b, EN=EN):
    """Body of revolution swept round the outline to shape the back edge: superellipse profile, exponent EN
    (2 = plain round, 3 = soft 'squircle' that starts gently, 1 = straight 45 degree chamfer)."""
    k = 1 if EN == 1 else 40
    pts = [[0.0, -1.0], [a, -1.0]] + [[a * (1 - (i / k) ** EN) ** (1 / EN), b * i / k] for i in range(k)] + [[0.0, b]]
    return Manifold.revolve(CrossSection([pts]), 128)


def facet_body(c):
    """Eight-sided pyramid for a straight 45 degree cut of size c: its faces lie square to the walls and to the 45 degree
    corners, so the cut turns a corner with flat facets instead of a rounded fan."""
    k = 1 / math.cos(math.pi / 8)
    pts = [[0.0, -1.0], [c * k, -1.0], [c * k, 0.0], [0.0, c]]
    return Manifold.revolve(CrossSection([pts]), 8).rotate([0, 0, 22.5])


def rounded_slab(o2, wall, w_lo, skin=None):
    """Outline extruded from w_lo, with the back edge shaped by edge_body.
    wall = 0 gives the outside; wall > 0 gives the space inside walls of that thickness and a skin of SKIN."""
    sk = 0 if wall == 0 else (SKIN if skin is None else skin)
    if sk not in _DOME:
        _DOME[sk] = ext(inset(o2, EA), -6.0, T - EB).minkowski_sum(edge_body(EA - sk, EB - sk))
    body = _DOME[sk]
    if STYLE == 'cpz':                                  # square edge on the top band
        body = body + ext(o2 ^ CrossSection([SQUARE]).translate([0, WALL if wall > 0 else 0]), -6.0, T - sk)   # one line for every inside surface, or thin fins are left between them
        # the camera notch's whole rim (bottom and both sides) gets one continuous 45 degree cut, 2 mm, mitred in the corners.
        # (bottom: deep enough for the camera to look over it.)  The strips let the cut run out through the top edge.
        CH = 2.0
        if ('ch', sk) not in _DOME:
            # built from an outline with no rounding at all: a small radius would grow into a visible curve when inset
            o2x = CrossSection.square([2 * HX, 2 * HY + 10], center=True) - CrossSection.square([2 * NOTCH, 40.0]).translate([-NOTCH, WALL_Y2])
            for sg in (1, -1):
                tri = [(sg * (NOTCH + 0.1), WALL_Y2 - 0.1), (sg * (NOTCH + 0.1), WALL_Y2 + NCUT), (sg * (NOTCH - NCUT), WALL_Y2 - 0.1)]
                o2x += CrossSection([tri if sg > 0 else tri[::-1]])
            core = o2x.offset(-CH, m3.JoinType.Miter, 4.0) ^ CrossSection.square([2 * NOTCH + 12, 36.0]).translate([-NOTCH - 6, 0.0])
            _DOME[('ch', sk)] = ext(core, -6.0, T - CH).minkowski_sum(facet_body(CH - sk))
        zone = box(-NOTCH - CH - 0.3, NOTCH + CH + 0.3, 4.0, 28.0, -7.0, T + 2)
        body = (body - zone) + (_DOME[('ch', sk)] ^ zone ^ ext(o2, -7.0, T + 2))
    if wall == 0:
        return body ^ box(-60, 60, -60, 60, w_lo, T + 1)
    return body ^ ext(inset(o2, wall), w_lo, T + 1)


def plate_region():
    """Plate outline: follows the shell's rounded outline, leaves out the charger floor, stops below the LEGO holes;
    the strip's two top corners are rounded (radius PR)."""
    o2 = outline2d()
    y2 = PK_Y2 - 0.25
    reg = inset(o2, WALL + 0.25) - CrossSection.square([HX, 2 * HY]).translate([-HX - NOTCH + 1.8, y2]) \
        - CrossSection.square([2 * HX, 2 * HY]).translate([-HX, EXT_Y2])
    PR = 2.5
    xa, xb = NOTCH + WALL + 0.25, HX - WALL - 0.25
    for xc, cx in ((xa, xa + PR), (xb - PR, xb - PR)):
        reg -= CrossSection.square([PR + 0.4, PR + 0.4]).translate([xc - 0.2, EXT_Y2 - PR]) \
            - CrossSection.circle(PR, 128).translate([cx, EXT_Y2 - PR])
    xl = -HX + WALL + 0.25                                    # top-left corner, by the charger floor (user tag)
    reg -= CrossSection.square([PR + 0.4, PR + 0.4]).translate([xl - 0.2, y2 - PR]) \
        - CrossSection.circle(PR, 128).translate([xl + PR, y2 - PR])
    return reg


LEDGE = 0.8                         # small lip on the shell walls that the plate's edge rests on


def ledge(p1, p2, inward):
    """Lip from p1 to p2 along a wall's inner face; 'inward' is the unit direction into the pack.
    Flat side towards the CPZ (the plate lies on it), 45-degree far side so it prints without supports."""
    ix, iy = inward
    pts = []
    for (x, y) in (p1, p2):
        for d, w in ((-0.1, PLATE + 0.05), (LEDGE, PLATE + 0.05), (LEDGE, PLATE + 0.3), (-0.1, PLATE + 0.3 + LEDGE + 0.1)):
            pts.append((x + ix * d, y + iy * d, w))
    return hull(pts)


def make_back():
    o2 = outline2d()
    b = rounded_slab(o2, 0, 0)
    inner = rounded_slab(o2, WALL, -2)
    # battery pocket: the wall may thin to 0.4 where the cell's square corner meets the rounded outer corner
    b -= box(PK_X1, PK_X2, PK_Y1, PK_Y2, -1, SKIN_IN) ^ rounded_slab(o2, 0.4, -2)
    cav = box(-HX, 0, WALL_Y2, HY, -1, SKIN_IN)                                      # charger corner
    cav += box(X_END, HX, -HY, HY, -1, SKIN_IN) + box(0, HX, WALL_Y2, HY, -1, SKIN_IN)   # antenna strip + far band (empty)
    b -= cav ^ inner
    # the board passes under the battery's top edge: open the wall between them up to the height of its parts
    b -= box(PK_X1, BR_X2 + 0.3, PK_Y2 - 0.01, WALL_Y2 + 0.01, -1, PART_W)
    b -= box(BR_X1 - 0.2, BR_X2 + 0.1, BR_Y1 - 0.4, BR_Y2 + 0.1, TAB, W_B0)          # the board's own space
    # no wall at all between the charger corner and the battery (user, v15): one open space above the board
    b -= box(PK_X1, -NOTCH - WALL, PK_Y2 - 0.01, WALL_Y2 + 0.01, TAB, SKIN_IN) ^ inner
    b -= box(-NOTCH - WALL - 2.5, -9.0, PK_Y2 - 2.5, WALL_Y2 + 2.5, TAB, SKIN_IN) ^ inner
    b -= box(-9.0, 0.0, PK_Y2 - 2.5, WALL_Y2 + 2.5, -1, SKIN_IN) ^ inner     # one continuous face under the notch (no seam line)   # wall follows the rounded notch corner here too
    # the only opening: the USB-C socket itself (0.2 mm clearance round it; the board edge stays hidden)
    uy = PORT_Y
    # Type-C shaped: rounded ends (socket shell 8.94 x 3.26, corner radius about 1.3), 0.2 mm clearance
    uw, uh, ur = USB_W + 2 * PORT_CLR, BRD_PARTS + 0.3, 1.45
    um = CrossSection.square([uw - 2 * ur, uh - 2 * ur], center=True).offset(ur, RND, 2.0, 128)
    if os.environ.get('OUT_PORT'):      # both sockets stacked directly (user, 12-20): ONE opening of twice the height, no filament between them
        um2 = CrossSection.square([uw - 2 * ur, STACK_H + 2 * PORT_VCLR - 2 * ur], center=True).offset(ur, RND, 2.0, 128)
        b -= Manifold.extrude(um2, 3.0).rotate([90, 0, 90]).translate([-HX - 1, uy, W_PCB + PCB + STACK_H / 2])
        print(f'port opening: one {uw:.2f} x {STACK_H + 2 * PORT_VCLR:.2f} hole, w {W_PCB + PCB - PORT_VCLR:.2f}..{W_PCB + PCB + STACK_H + PORT_VCLR:.2f}')
    else:
        b -= Manifold.extrude(um, 3.0).rotate([90, 0, 90]).translate([-HX - 1, uy, W_PCB + PCB + BRD_PARTS / 2 + 0.02])
    # (v18: no ledge/groove on the top wall; the board simply lies on the floor)
    # floor over the charger band (CPZ side), with the two pin holes in it; the board lies behind it -> print with supports
    L_, T_ = PK_X1 - 0.3, HY - WALL + 0.3
    flc = CrossSection([[(L_, PK_Y2 - 0.03), (-9.5, PK_Y2 - 0.03), (-7.3, PK_Y2 + 0.6), (-7.3, T_), (L_, T_)]]) \
        + (CrossSection.square([3.8, 3.6]).translate([PK_X1 - 0.3, PK_Y2 - 3.5]) - plate_region().offset(0.26, RND, 2.0, 128))
    b += ext(flc ^ inset(o2, 0.3), 0, TAB)                                     # follows the plate's rounded corner, runs into the notch wall
    # far side: shell floor round the two LEGO holes, like the charger side (the plate ends just below it)
    fl = CrossSection.square([HX - NOTCH - 0.6, HY - WALL + 0.3 - 15.0]).translate([NOTCH + 0.3, 15.0]) \
        - plate_region().offset(0.26, RND, 2.0, 128)
    b += ext(fl ^ inset(o2, 0.3), 0, TAB)                                      # its edge follows the plate's rounded corners
    # far side of the camera: a tube from the outer skin to the CPZ for each long pin (pushed in from the outside)
    for x, y in PINS:
        if x > 0:
            b += cyl(x, y, 0, T, TUBE) ^ rounded_slab(o2, 0.35, -1, skin=0.35)   # ends inside the skin's thickness
    # the plate also closes the antenna strip and reaches up beside the far clips: lower the inner walls it crosses
    # v16: no inner walls between the battery and the empty area at all; only the wall under the camera notch stays
    b -= box(PK_X2 - 0.01, X_END + 0.01, -HY, WALL_Y2 + 0.01, -1, SKIN_IN) ^ inner
    b -= box(NOTCH + WALL, HX, PK_Y2 - 0.01, WALL_Y2 + 0.01, -1, SKIN_IN) ^ inner
    b -= box(0.0, NOTCH + WALL + 2.5, PK_Y2 - 2.5, WALL_Y2 + 2.5, -1, SKIN_IN) ^ inner   # wall follows the rounded notch corner
    # screw bosses in the far top band
    for x, y in SCREWS:
        b += cyl(x, y, PAD + 0.05, SKIN_IN + 0.01, 4.6)
        b -= cyl(x, y, -1, 10.0, PILOT, seg=24)
    # two lugs on the bottom wall; the plate's edge slides under them (45-degree underside: prints without supports)
    for xc in TABS_X:
        b += prism_x(xc - 4.0, xc + 4.0, [(PK_Y1 - 0.1, 0), (PK_Y1 + LUG, 0), (PK_Y1 + LUG, 0.8), (PK_Y1 - 0.1, 0.9 + LUG)])
    # pin slots: shaft channel through the web, head pocket behind it, both open to the top edge
    for x, y in PINS:
        if x > 0:
            # Technic hole as in a LEGO beam: 6.2 x 0.8 recess for the pin's collar, 4.9 bore 6.2 long,
            # then a wider space where the pin's ridge snaps out. Closed at the back by the skin.
            b -= cyl(x, y, -1, 0.85, 6.5)
            b -= cyl(x, y, 0.79, 7.0, 4.9)
            b -= cyl(x, y, 7.0, SKIN_IN, 6.2)
    # lips for the plate to rest on, all round (not at the two lugs, the corners or the charger board)
    xr, xl, yb = HX - WALL, PK_X1, PK_Y1
    b += ledge((xr, -22.5), (xr, 15.5), (-1, 0)) + ledge((xl, -22.5), (xl, 9.3), (1, 0))
    cuts = sorted(TABS_X)
    xs = [-37.0, cuts[0] - 4.8, cuts[0] + 4.8, cuts[1] - 4.8, cuts[1] + 4.8, 37.0]
    for a_, b_ in zip(xs[::2], xs[1::2]):
        b += ledge((a_, yb), (b_, yb), (0, 1))
    # lip under the charger floor's edge: same sloped style as the wall lips, cut off at the floor's height (the board lies above)
    b += ledge((PK_X1 + 3.0, PK_Y2), (-NOTCH - 1.0, PK_Y2), (0, -1)) ^ box(-HX, HX, -HY, HY, 0, TAB)      # lip under the charger floor's edge
    for x, y in PINS:
        if x < 0:      # plain peg into the CPZ hole, small lead-in chamfer at the tip only
            b += cyl(x, y, -PEG_L + 0.5, 0.01, PEG_D) + cyl(x, y, -PEG_L, -PEG_L + 0.51, PEG_D - 1.0, PEG_D)
    if os.environ.get('BUILTIN_SUPPORTS'):   # off by default since 12-22: user adds supports in the slicer
        # built-in break-away supports under the two inner floors (user, 12-16): print with the slicer's supports OFF,
        # so nothing gets put in the 0.2 mm grooves of the back face. Thin walls standing on the skin, running towards
        # the open side (pull them out towards the battery), 0.25 air gap under the floor, a low tie bar at the base.
        G, TH, PITCH = 0.25, 0.5, 4.0
        foot = ((flc ^ inset(o2, 0.3)) + (fl ^ inset(o2, 0.3))).offset(-1.0, m3.JoinType.Miter, 4.0)   # 0.5 clear of the walls: not fused to them
        avoid = CrossSection()
        for x, y in PINS:
            if x > 0:
                avoid += CrossSection.circle(TUBE / 2 + 0.5, 64).translate([x, y])
        for x, y in SCREWS:
            avoid += CrossSection.circle(4.6 / 2 + 0.5, 64).translate([x, y])
        foot -= avoid
        x0, y0, x1, y1 = foot.bounds()
        strips = CrossSection()
        x = x0 + 1.0
        while x < x1 - 0.5:
            strips += CrossSection.square([TH, y1 - y0 + 2]).translate([x - TH / 2, y0 - 1])
            x += PITCH
        sup = ext(strips ^ foot, TAB + G, SKIN_IN + 0.01)
        for part in foot.decompose():                       # one tie bar along each floor, near the skin
            px0, py0, px1, py1 = part.bounds()
            if px1 - px0 > 3:
                bar = CrossSection.square([px1 - px0, TH]).translate([px0, (py0 + py1) / 2 - TH / 2]) ^ foot
                sup += ext(bar, SKIN_IN - 2.5, SKIN_IN + 0.01)
        sup = sup ^ inner
        sup = Manifold.batch_boolean([p for p in sup.decompose() if p.volume() > 0.5], m3.OpType.Add)   # drop slivers clipped at the walls
        b += sup
        b = max(b.decompose(), key=lambda d: d.volume())              # a zero-volume sliver where a wall meets the notch wall
        print(f'built-in supports: {sup.volume() / 1000:.3f} cm3, gap {G} under the floors')
    return b


def make_plate():
    o2 = outline2d()
    x1, x2, y1, y2 = PK_X1 + 0.25, PK_X2 - 0.25, PK_Y1 + 0.25, PK_Y2 - 0.25
    # the plate follows the shell's rounded outline everywhere (also round the camera-notch corner);
    # only the charger floor's rectangle is left out
    reg = plate_region()
    p = ext(reg, 0, PLATE)
    nx, ny, rib = 3, 2, 4.0                                   # windows over the battery
    wx = (x2 - x1 - rib * (nx + 1)) / nx
    wy = (y2 - y1 - rib * (ny + 1)) / ny
    for i in range(nx):
        for j in range(ny):
            a, c = x1 + rib + i * (wx + rib), y1 + rib + j * (wy + rib)
            pass                                              # solid plate: no windows (user, v10)
    # rails that carry the battery at its raised height (the top one stops short of the charger board)
    for j in ():                                              # v23: both battery rails removed (user tags)                                         # two rails only: the middle one is gone (user tag 5)
        yc = y1 + rib / 2 + j * (wy + rib)
        xa = BR_X2 + 0.6 if yc > BR_Y1 - 1.5 else x1 + 1.0
        p += box(xa, min(x2, HX - WALL - 1.3), yc - 0.5, yc + 0.5, PLATE - 0.01, W_B0 - 0.1)
    for x, y in SCREWS:                                       # thicker pads for the two countersunk screws
        p += cyl(x, y, 0, PAD, 6.0) ^ box(-HX, HX, -HY, EXT_Y2, -1, 5)      # full round pad (flat side removed, tags 6 and 7)
        p -= cyl(x, y, -1, PAD + 1, 2.3)
        p -= cyl(x, y, -0.01, 1.15, 4.3, 2.3)
    for x, y in PINS:                                         # plain round holes for the two far-side pins
        if x > 0:
            p -= cyl(x, y, -1, PAD + 1, TUBE + 0.4)
    for xc in TABS_X:                                         # tongues that go under the shell's lugs
        p -= box(xc - 4.3, xc + 4.3, -HY, PK_Y1 + LUG + 0.3, -1, PLATE + 1)
        p += prism_x(xc - 3.8, xc + 3.8, [(y1, LUG + 0.75), (y1, W_B0 - 0.1), (PK_Y1 + LUG + 2.0, W_B0 - 0.1),
                                          (PK_Y1 + LUG + 2.0, 0), (PK_Y1 + LUG + 1.0, 0)])
    return p


def make_nail(lay=True):
    """Long pin: head in the recess at the back, shaft through the pack, snap tip 8 mm into the CPZ. Printed lying down."""
    L = T - CB + 8.0
    n = Manifold.cylinder(L, 2.35, 2.35, 64)
    r0 = L - 0.8
    n += Manifold.cylinder(0.35, 2.35, 2.575, 64).translate([0, 0, r0])
    n += Manifold.cylinder(0.45, 2.575, 2.1, 64).translate([0, 0, r0 + 0.35])
    n -= box(-0.5, 0.5, -4, 4, L - 5.5, L + 1)
    n += Manifold.cylinder(NAIL_HEAD[1], NAIL_HEAD[0] / 2, NAIL_HEAD[0] / 2, 64).translate([0, 0, -NAIL_HEAD[1]])
    n ^= box(-10, 10, -2, 2, -5, L + 5)                  # flats: prints lying down, layers run along the pin
    if lay:
        return n.rotate([90, 0, 0]).rotate([0, 0, 90]).translate([0, 0, 2])
    return n.rotate([180, 0, 0]).translate([0, 0, T - CB])   # in place: head at the back, tip towards the CPZ


def to_trimesh(man):
    me = man.simplify(0.003).to_mesh()                 # merge points closer than 0.003 mm, still a closed solid
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts))


if __name__ == '__main__':
    back, plate = make_back(), make_plate()
    if STYLE == 'cpz':           # the CPZ's back graphic as a fine groove: panel line 4 mm in, with the tab at the bottom
        GD, GW = 0.2, 0.5
        # as in logo-sketch.jpg: the logo sits in a tab outside the panel line, the name inside the panel to its right;
        # logo + name are centred on the pack as a pair
        # tab exactly as on M5's shell (36 wide at the foot, 24 at the top, 6 tall); Optic logo centred in it;
        # the name small, inside the panel, to the right of the tab
        LOGO_X, LOGO_H, LOGO_Y = 0.0, 5.0, -20.5
        NAME_X = 18.3

        MIT = m3.JoinType.Miter
        # panel line: sharp corners, with 45 degree cuts under the notch and at the chopped corner (tagged pairs)
        nx, ny = NOTCH + 4.0, WALL_Y2 - 4.0
        panel = CrossSection([[(-38.0, -23.0), (38.0, -23.0), (38.0, 19.5), (34.5, 23.0), (nx, 23.0), (nx, ny + 2.5), (nx - 2.5, ny),
                               (-nx + 2.5, ny), (-nx, ny + 2.5), (-nx, 23.0), (-34.8, 23.0), (-34.8, 14.8), (-38.0, 11.6)]])   # last three: the line steps in round the Type-C symbol (tags 1-3)
        panel -= CrossSection([[(-18.0, -25.0), (18.0, -25.0), (18.0, -23.0), (12.0, -17.0), (-12.0, -17.0), (-18.0, -23.0)]])
        back -= ext(panel - panel.offset(-GW, MIT, 4.0), T - GD, T + 1)
        # the user's Optic logo in the tab (from ~/Optic logo/optic-white/optic-transparent.svg), 12.25 x 7 mm, sunk 0.2
        LOGO = [[(7.5, 57.5), (35, 30), (85, 30), (112.5, 57.5), (102.5, 57.5), (82.5, 37.5), (37.5, 37.5), (17.5, 57.5)],
                [(17.5, 62.5), (37.5, 82.5), (82.5, 82.5), (102.5, 62.5), (112.5, 62.5), (85, 90), (35, 90), (7.5, 62.5)],
                [(40, 57.5), (60, 37.5), (80, 57.5), (67.5, 57.5), (60, 50), (52.5, 57.5)],
                [(52.5, 62.5), (60, 70), (67.5, 62.5), (80, 62.5), (60, 82.5), (40, 62.5)]]
        # the same logo as a window through the plate, over the middle of the battery: 47 x 27 mm.
        # the four logo shapes are cut out; the scan-line bar through the middle (2.25 mm) keeps the inner pieces attached.
        kw, wx, wy = 0.45, PK_X1 + BAT_IN + (BAT[0] + BAT_CLR[0]) / 2, (PK_Y1 + PK_Y2) / 2
        W = lambda x, y: ((x - 60) * kw + wx, wy - (y - 60) * kw)
        cut = CrossSection()
        for poly in LOGO:
            cut += CrossSection([[W(x, y) for x, y in poly][::-1]])
        if os.environ.get('PLATE_WINDOW'): plate -= ext(cut, -1.0, 4.0)   # off: snapped easily on the test print (user, 12-16)
        if os.environ.get('PLATE_WINDOW'): print(f'plate window: {wx - 52.5 * kw:.1f} .. {wx + 52.5 * kw:.1f} wide, {wy - 30 * kw:.1f} .. {wy + 30 * kw:.1f} high; plate bodies {len(plate.decompose())}')
        k = LOGO_H / 60.0
        for poly in LOGO:
            pts = [((x - 60) * k + LOGO_X, LOGO_Y - (y - 60) * k) for x, y in poly][::-1]      # y flipped, so the order is reversed too
            back -= ext(CrossSection([pts]), T - GD, T + 1)
    if STYLE == 'cpz':           # label in BPreplay Bold (the rounded Optic UI font), sunk 0.2 like the logo
        from matplotlib.textpath import TextPath
        from matplotlib.font_manager import FontProperties
        FP = FontProperties(fname=os.path.join(HERE, 'fonts', 'Oxanium-Bold.ttf'))     # squared letters with cut corners (OFL licence)

        def text(txt, cap, x, y, right=False, fit=None):
            """Outline text with capitals `cap` mm tall, baseline at y, starting (or ending, if right) at x."""
            ref = TextPath((0, 0), 'H', size=100, prop=FP).get_extents()
            tp = TextPath((0, 0), txt, size=100, prop=FP)          # drawn large so the curves stay smooth, scaled down below
            sc = cap / ref.height
            polys = [p[:-1] if (p[0] == p[-1]).all() else p for p in tp.to_polygons()]
            cs = CrossSection([p.tolist() for p in polys if len(p) > 2], m3.FillRule.NonZero)   # letters' holes stay open
            b = cs.bounds()
            k = sc * (min(1.0, fit / ((b[2] - b[0]) * sc)) if fit else 1.0)
            cs = cs.translate([-b[0], 0]).scale([k, k])
            w = (b[2] - b[0]) * k
            return cs.translate([x - w if right else x, y]), w
        # hazard stripes on both side walls (tags 6-18): slanted bars, 0.25 deep, between y -19.5 and 11.5
        bars = CrossSection()
        for i in range(-2, 10):
            bars += CrossSection([[(-22.0 + 4.0 * i, 0.0), (-20.0 + 4.0 * i, 0.0), (-10.0 + 4.0 * i, 10.0), (-12.0 + 4.0 * i, 10.0)]])
        bars ^= CrossSection.square([31.0, 7.0]).translate([-19.5, 2.2 + DW])              # (y, w) on the wall
        slab = Manifold.extrude(bars, 1.25).rotate([90, 0, 90])
        back -= slab.translate([HX - 0.25, 0, 0])
        back -= Manifold.extrude(bars ^ CrossSection.square([20.0, 7.0]).translate([-19.5, 2.2 + DW]), 1.25).rotate([90, 0, 90]).translate([-HX - 1.0, 0, 0])
        # USB logo beside the Type-C opening (tag 18), drawn in (u, v): u runs to the right as you face the wall
        def seg(p, q_, wd=0.55):
            return (CrossSection.circle(wd / 2, 16).translate(p) + CrossSection.circle(wd / 2, 16).translate(q_)).hull()
        usb = seg((0.8, 0), (6.6, 0)) + CrossSection.circle(0.8, 32).translate([0.8, 0]) + CrossSection([[(6.3, -0.9), (8.0, 0.0), (6.3, 0.9)]]) \
            + seg((1.9, 0), (3.3, 1.45)) + seg((3.3, 1.45), (4.7, 1.45)) + CrossSection.circle(0.55, 24).translate([4.9, 1.45]) \
            + seg((2.9, 0), (4.3, -1.45)) + seg((4.3, -1.45), (5.3, -1.45)) + CrossSection.square([1.0, 1.0]).translate([5.2, -1.95])
        usb = usb.mirror([1, 0]).translate([9.6, 5.7 + DW])                           # (y, w): from y 9.6 down to 1.6, below the moved opening
        back -= Manifold.extrude(usb, 1.25).rotate([90, 0, 90]).translate([-HX - 1.0, 0, 0])
        if os.environ.get('OUT_PORT'):   # "5V OUT" over the stacked output port, warning style (user, 12-16): only ~2 mm of flat wall above it, so no box
            lab, lw = text('5V OUT', 1.6, 0, 0)
            sign = CrossSection([[(0.0, -0.1), (2.1, -0.1), (1.05, 1.75)]]) - CrossSection.square([0.32, 0.75]).translate([0.89, 0.5]) \
                - CrossSection.square([0.32, 0.25]).translate([0.89, 0.1])
            lab = sign + lab.translate([2.6, 0]); lw += 2.6
            w_top = W_PCB + PCB + STACK_H + PORT_VCLR      # top edge of the (double-height) port opening
            lab = lab.translate([-lw / 2, 0]).mirror([1, 0]).translate([PORT_Y, w_top + 0.35])
            print(f'5V OUT label: y {lab.bounds()[0]:.1f}..{lab.bounds()[2]:.1f}, w {lab.bounds()[1]:.2f}..{lab.bounds()[3]:.2f} (back edge starts curving at {T - EB:.2f})')
            back -= Manifold.extrude(lab, 1.25).rotate([90, 0, 90]).translate([-HX - 1.0, 0, 0])
        # two free-standing accent lines on the top band, outside the panel line (tagged polylines)
        def poly(pts, wd=0.5):
            cs = CrossSection()
            for p, q_ in zip(pts[:-1], pts[1:]):
                cs += seg(p, q_, wd)
            return cs
        back -= ext(poly([(13.6, 25.0), (35.8, 25.0), (40.0, 20.8), (40.0, 14.0)])
                    + poly([(-39.3, 13.3), (-40.4, 14.4), (-40.4, 23.0), (-38.3, 25.1), (-13.9, 25.1)]), T - 0.2, T + 1)
        # labels on the top wall (tags 4, 5), read from above with the screen towards you
        BOX_H = {}

        def top_label(txt, xc, cut, tri=False, haz=False):
            cs, w = text(txt, 3.2, 0, 0, fit=19.0)
            if tri:                                             # warning triangle in front of the text
                sign = CrossSection([[(0.0, -0.2), (4.2, -0.2), (2.1, 3.5)]]) - CrossSection.square([0.64, 1.5]).translate([1.78, 1.0]) \
                    - CrossSection.square([0.64, 0.5]).translate([1.78, 0.2])
                cs = sign + cs.translate([5.1, 0])
                w += 5.1
            cs = cs.translate([-w / 2, 0])
            y1, y2 = -1.2, 4.4
            if haz:                                             # long, low strip of hazard stripes just above the text; box kept tight
                top = cs.bounds()[3]
                s1, s2 = top + 0.6, top + 1.8
                st = CrossSection()
                for i in range(-14, 14):
                    st += CrossSection([[(1.4 * i, s1), (1.4 * i + 0.7, s1), (1.4 * i + 0.7 + (s2 - s1), s2), (1.4 * i + (s2 - s1), s2)]])
                cs += st ^ CrossSection.square([w, s2 - s1]).translate([-w / 2, s1])
                y1, y2 = -0.8, s2 + 0.8
                BOX_H['h'] = y2 - y1
            elif 'h' in BOX_H:                                  # same box height as the caution box, contents centred in it
                y1, y2 = 1.65 - BOX_H['h'] / 2, 1.65 + BOX_H['h'] / 2
            x1, x2, c = -w / 2 - 1.2, w / 2 + 1.2, 1.4 if haz else 1.6
            pts = [(x1 + c, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1 + c)] if cut == 'left' else [(x1, y1), (x2 - c, y1), (x2, y1 + c), (x2, y2), (x1, y2)]
            bx = CrossSection([pts])
            cs += bx.offset(0.5, m3.JoinType.Miter, 4.0) - bx
            return Manifold.extrude(cs, 1.25).rotate([90, 0, 0]).rotate([0, 0, 180]).translate([xc, HY - 0.25, 6.2 + DW - (y1 + y2) / 2])     # both boxes centred at the same height on the wall
        back -= top_label('CAUTION LI-PO', 23.0, 'left', haz=True) + top_label('WARNING 5V', -25.0, 'right', tri=True)
        # Type-C symbol on the back, over the socket (tags 1-3): rounded slot outline with a bar in the middle, upright like the opening
        tc = CrossSection.square([0.02, 5.8], center=True).offset(1.3, RND, 2.0, 48)
        tc = tc - tc.offset(-0.5, RND, 2.0, 48) + CrossSection.square([0.02, 4.6], center=True).offset(0.27, RND, 2.0, 16)
        back -= ext(tc.translate([-37.6, 18.4]), T - 0.2, T + 1)                # outside the panel line now (tags 9-13)
        # spec lines: one left-aligned block, centred on the back (tags 38-45)
        LINES = ['CPZ BATTERY PACK', '3.7V 4200mAh 15.5Wh', 'IN USB-C 5V  OUT 5V']
        bw = max(text(t, 3.4, 0, 0)[1] for t in LINES)
        l1, l2, l3 = (text(t, 3.4, -bw / 2, 2.9 - 5.8 * i)[0] for i, t in enumerate(LINES))
        print(f'spec block {-bw / 2:.1f} .. {bw / 2:.1f}')
        name, nw = text('sl01220', 2.8, 0, -21.5)
        back -= ext(l1 + l2 + l3 + name.translate([NAME_X, 0]), T - 0.2, T + 1)
        print(f'name {NAME_X:.2f}..{NAME_X + nw:.2f}')
    if STYLE == 'm5':            # three slanted grooves, 0.3 deep, over the empty area (nothing sits behind them)
        for i in range(3):
            x0 = 31.0 + 3.2 * i
            back -= hull([(x0 + dx + sh, y, w) for (y, sh) in ((-21.0, 0.0), (-9.0, 4.0)) for dx in (0, 1.4) for w in (T - 0.3, T + 1)]) \
                if x0 + 5.4 < HX - 1.9 else Manifold()
    # reference bodies. The cell's long edges are rounded (radius ASSUMED 3 mm); its ends and corners are modelled square.
    r = 3.0
    cs = CrossSection.square([BAT[1] - 2 * r, BAT[2] - 2 * r], center=True).offset(r, RND, 2.0, 128)
    bx = PK_X1 + BAT_IN + BAT_CLR[0] / 2
    bat = Manifold.extrude(cs, BAT[0]).rotate([90, 0, 90]).translate([bx, (PK_Y1 + PK_Y2) / 2, W_B0 + BAT[2] / 2])
    uy = PORT_Y
    brd = box(BR_X1, BR_X2, BR_Y1, BR_Y2, W_PCB, W_PCB + PCB) \
        + box(BR_X1 - 0.3, BR_X1 + 7.3, uy - USB_W / 2, uy + USB_W / 2, W_PCB + PCB, W_PCB + PCB + BRD_PARTS) \
        + box(BR_X1 + 8.0, BR_X2 - 1.0, WALL_Y2 + 0.6, BR_Y2 - 1.1, W_PCB + PCB, W_PCB + PCB + 2.5) \
        + box(BR_X1 + 15.0, BR_X1 + 21.0, BR_Y1 + 5.0, BR_Y1 + 10.5, W_PCB + PCB, W_PCB + PCB + PARTS_UNDER)   # chip, partly under the battery
    print(f'thickness: {T:.2f} mm everywhere; battery sits {W_B0:.2f} mm off the CPZ back, board {W_PCB:.2f}')
    print(f'board edge under the battery: {PK_Y2 - 0.3 - BR_Y1:.1f} mm; socket mouth {BR_X1 - 0.3 + HX:.1f} mm inside the outer face')
    print('back piece: status', back.status(), 'separate bodies', len(back.decompose()), '| plate bodies', len(plate.decompose()))
    for a, b_, n in ((back, plate, 'back/plate'), (back, bat, 'back/battery'), (plate, bat, 'plate/battery'),
                     (back, brd, 'back/board'), (plate, brd, 'plate/board'), (bat, brd, 'battery/board')):
        print(f'overlap {n}: {(a ^ b_).volume():.3f} mm3')
    for x, y in PINS:
        probe = box(x - 4, x + 4, y - 2, y + 2, 1.31, 1.34)
        if x > 0:
            probe = cyl(x, y, -0.8, 0.79, 5.9) + cyl(x, y, 0, 7.9, 4.8)      # half of a LEGO 2L pin
        print(f'pin at {x}: clash with back {(back ^ probe).volume():.3f}, plate {(plate ^ probe).volume():.3f}, board {(brd ^ probe).volume():.3f} mm3')
    # camera: how far the pack stays outside the view (62 x 49 degrees + lens radius 1.1), at each depth
    worst = 9.0
    for w in np.arange(0.5, T, 0.5):
        sl = back.slice(float(w))
        half_x, lim_y = 1.1 + w * math.tan(math.radians(31.1)), 19.7 - w * math.tan(math.radians(24.4))
        view = CrossSection.square([2 * half_x, 40.0]).translate([-half_x, lim_y])
        if (sl ^ view).area() > 1e-6:
            worst = min(worst, -1.0); print(f'   view touched at depth {w:.1f}: {(sl ^ view).area():.3f} mm2')
    print('camera view blocked by the back piece:', 'yes' if worst < 0 else 'no')
    outs = {
        f'style-{STYLE}-back.stl': back.rotate([0, 180, 0]).translate([0, 0, T]),   # print outer skin on the bed
        f'style-{STYLE}-plate.stl': plate,                                          # print CPZ side on the bed
        f'_sty-{STYLE}-back.stl': back, f'_sty-{STYLE}-plate.stl': plate,
    }
    tot = 0
    for name, man in outs.items():
        t = to_trimesh(man)
        t.export(os.path.join(HERE, name))
        if not name.startswith('_'):
            tot += t.volume
            print(f'{name}: watertight={t.is_watertight} bodies={len(t.split(only_watertight=False))} '
                  f'size={np.round(t.extents, 1).tolist()} volume={t.volume / 1000:.2f} cm3')
    print(f'plastic, back + plate: {tot / 1000:.1f} cm3 = about {tot / 1000 * 1.27:.0f} g of PETG')
