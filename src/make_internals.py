"""Internals of the CPZ battery pack: charger board, separate USB-C charging port, battery and wires,
placed in the shell and checked for clashes. Two layouts:

  B  the user's plan (2026-12-16): board on the RIGHT seen from the back, separate USB-C port on the left
     in the existing charging hole, battery where it is now (left).  Uses the current 13.85 mm shell.
  A  board on the LEFT as now (its own USB-C in the hole), battery slid 11.9 mm to the far end and lifted
     1.6 mm.  Uses the 15.45 mm shell from make_styles-20mm-board.py (camera notch NOT reshaped yet).

Board = the 25 x 20 mm 5V2A Type-C module from board-listing/, parts traced from the straightened listing
photo (board-check.png). Board coordinates: a = mm from the USB-C end, b = mm from the LED edge.
Part heights are typical sizes for those packages: ASSUMED until the real board is measured.
Run: python3 make_internals.py  ->  _int-*.stl and internals.html
"""
import os, sys, importlib.util, base64, json
os.environ['STYLE'] = 'cpz'
from manifold3d import Manifold, CrossSection, JoinType
import trimesh, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m16 = load('m16', 'make_styles.py')                 # current design, 13.85 mm
m20 = load('m20', 'make_styles-20mm-board.py')      # battery lifted 1.6 mm, 15.45 mm

PCB_T = 1.2                                         # board thickness                       ASSUMED
# (a1, a2, b1, b2, height above the board, group)
PARTS = [(-0.6, 8.4, 5.5, 14.5, 3.2, 'metal'),      # USB-C socket (sticks 0.6 past the edge)
         (14.5, 23.0, 11.25, 18.25, 3.0, 'metal'),  # 2R2 inductor                          height ASSUMED
         (14.5, 21.0, 5.0, 10.75, 1.5, 'chip'),     # 8-pin chip
         (16.0, 21.0, 0.3, 2.8, 0.7, 'small'),      # 4 LEDs
         (9.5, 12.25, 10.25, 13.5, 1.2, 'small'),   # capacitor by the USB-C
         (20.8, 23.5, 7.5, 10.25, 1.2, 'small'),    # capacitor by the chip
         (10.0, 13.5, 2.5, 6.0, 1.2, 'small'),      # capacitor pair C1
         (3.0, 6.0, 1.0, 3.0, 0.45, 'small')]       # resistors


def box(x1, x2, y1, y2, w1, w2):
    return Manifold.cube([x2 - x1, y2 - y1, w2 - w1]).translate([x1, y1, w1])


def board(x0, y0, w0, flip=False, keep_usb=True):
    """Board lying parts-up at height w0. flip=False: USB-C end at x0 facing -X, LED edge at y0 (bottom).
    flip=True: turned 180 degrees in the plane (USB-C end at x0 + 25 facing +X, LED edge at the top)."""
    def place(a1, a2, b1, b2, w1, w2):
        if flip:
            return box(x0 + 25 - a2, x0 + 25 - a1, y0 + 20 - b2, y0 + 20 - b1, w1, w2)
        return box(x0 + a1, x0 + a2, y0 + b1, y0 + b2, w1, w2)
    out = {'pcb': place(0, 25, 0, 20, w0, w0 + PCB_T), 'metal': Manifold(), 'chip': Manifold(), 'small': Manifold()}
    for i, (a1, a2, b1, b2, h, g) in enumerate(PARTS):
        if i == 0:
            if keep_usb:       # USB-C shell: rounded ends (r 1.3) like the real socket
                out[g] += usb_c(x0 + 25 - a2 if flip else x0 + a1, (y0 + 20 - (b1 + b2) / 2) if flip else y0 + (b1 + b2) / 2,
                                w0 + PCB_T + h / 2, a2 - a1, flip)
            continue
        out[g] += place(a1, a2, b1, b2, w0 + PCB_T, w0 + PCB_T + h)
    return out


def usb_c(x1, yc, wc, depth, facing_plus=False):
    cs = CrossSection.square([8.94 - 2.6, 3.26 - 2.6], center=True).offset(1.3, JoinType.Round, 2.0, 64)
    return Manifold.extrude(cs, depth).rotate([90, 0, 90]).translate([x1, yc, wc])


def port(xm, yc, wc):
    """Separate USB-C charging port: a small breakout, socket mouth at xm facing -X, socket centre (yc, wc).
    Common 'Type-C female 2P' breakout: board 9 x 10 x 1.0, socket 8.94 x 3.26, 7.35 deep.   ASSUMED"""
    s = usb_c(xm, yc, wc, 7.35)
    p = box(xm + 0.5, xm + 9.5, yc - 5.0, yc + 5.0, wc - 1.63 - 1.0, wc - 1.63)
    return {'metal': s, 'pcb': p}


def battery(mod, shift):
    r = 3.0
    cs = CrossSection.square([mod.BAT[1] - 2 * r, mod.BAT[2] - 2 * r], center=True).offset(r, JoinType.Round, 2.0, 128)
    bx = mod.PK_X1 + mod.BAT_IN + mod.BAT_CLR[0] / 2 + shift
    return Manifold.extrude(cs, mod.BAT[0]).rotate([90, 0, 90]).translate([bx, (mod.PK_Y1 + mod.PK_Y2) / 2, mod.W_B0 + mod.BAT[2] / 2])


def wire(pts, d=1.2):
    w = Manifold()
    for p, q in zip(pts, pts[1:]):
        w += (Manifold.sphere(d / 2, 16).translate(p) + Manifold.sphere(d / 2, 16).translate(q)).hull()
    return w


def union(d):
    u = Manifold()
    for v in d.values():
        u += v
    return u


def check(name, back, plate, solids):
    """solids: dict name -> body. Returns list of (a, b, mm3) clashes and the clash body."""
    rows, clash = [], Manifold()
    names = list(solids)
    pairs = [(n, 'shell', solids[n], back) for n in names] + [(n, 'plate', solids[n], plate) for n in names]
    pairs += [(a, b, solids[a], solids[b]) for i, a in enumerate(names) for b in names[i + 1:]
              if not ({a, b} <= {'board', 'wires'} or {a, b} <= {'port', 'wires'})]   # wires are soldered to those
    for a, b, A, B in pairs:
        x = A ^ B
        v = x.volume()
        if v > 0.01:
            rows.append((a, b, round(v, 2)))
            clash += x
    print(f'--- layout {name}:', 'NO CLASHES' if not rows else '')
    for a, b, v in rows:
        print(f'   {a} x {b}: {v} mm3')
    return rows, clash


def stl(man, path):
    m = man.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(m.vert_properties)[:, :3], faces=np.asarray(m.tri_verts), process=False)
    tm.export(os.path.join(HERE, path))


if __name__ == '__main__':
    out = {}
    # ---------- layout B: board on the right, port on the left, current shell ----------
    back16, plate16 = m16.make_back(), m16.make_plate()
    bat_b = battery(m16, 0.0)
    xr = m16.HX - m16.WALL - 0.3 - 25                       # board pushed against the far wall
    brd_b = board(xr, m16.HY - m16.WALL - 0.3 - 20, m16.W_PCB, keep_usb=True)
    uy = (m16.BR_Y1 + m16.BR_Y2) / 2                        # the existing charging hole
    prt_b = port(m16.BR_X1 - 0.3, uy, m16.W_PCB + m16.PCB + m16.BRD_PARTS / 2)
    # wires from the port, down under the battery (2.15 mm gap above the plate), across to the board's pads
    wb = 1.7
    wire_b = wire([(-31.0, uy - 3.0, wb + 0.4), (-31.0, 10.0, wb), (xr + 1.5, 10.0, wb), (xr + 1.5, 9.0, m16.W_PCB + 0.6)])
    rows_b, clash_b = check('B (board right)', back16, plate16,
                            {'board': union(brd_b), 'port': union(prt_b), 'battery': bat_b, 'wires': wire_b})
    # ---------- layout A: board left, battery slid 11.9 mm and lifted, 15.45 mm shell ----------
    back20, plate20 = m20.make_back(), m20.make_plate()
    slide = float(os.environ.get("SLIDE", "9.0"))   # as far left as it goes: 8.6 just clears the stacked port board (8.2 touches), 0.4 margin
    bat_a = battery(m20, slide)
    brd_a = board(m20.BR_X1, m20.BR_Y1, m20.W_PCB)
    rows_a, clash_a = check(f'A (board left, battery slid {slide:.1f})', back20, plate20, {'board': union(brd_a), 'battery': bat_a})
    print(f'battery slide used in A: {slide:.2f} mm')
    # ---------- layout C: as A, plus a USB-C OUTPUT port stacked on top of the board's own (charging) USB-C ----------
    uy20 = (m20.BR_Y1 + m20.BR_Y2) / 2
    w_out = m20.W_PCB + m20.PCB + m20.BRD_PARTS + 0.2 + 1.0 + 1.63      # breakout rests 0.2 above the lower socket (foam tape)
    prt_c = port(m20.BR_X1 - 0.3, uy20, w_out)
    hole = CrossSection.square([8.94 + 0.4 - 2.9, 3.26 + 0.4 - 2.9], center=True).offset(1.45, JoinType.Round, 2.0, 128)
    back_c = back20 - Manifold.extrude(hole, 3.0).rotate([90, 0, 90]).translate([-m20.HX - 1, uy20, w_out])
    # 5V out: from the breakout's back edge to the board's '+ 5V -' pads (corner by the USB-C, top edge)
    wire_c = wire([(m20.BR_X1 + 9.0, uy20 + 2.0, w_out - 1.0), (m20.BR_X1 + 9.6, uy20 + 6.0, w_out - 2.6), (m20.BR_X1 + 2.0, m20.BR_Y2 - 1.5, m20.W_PCB + m20.PCB + 0.6)], d=1.0)
    rows_c, clash_c = check('C (two ports stacked on the left)', back_c, plate20,
                            {'board': union(brd_a), 'port': union(prt_c), 'battery': bat_a, 'wires': wire_c})
    print(f'output socket centre: y {uy20:.1f}, {w_out:.2f} mm off the CPZ back; charging socket {m20.W_PCB + m20.PCB + m20.BRD_PARTS / 2:.2f}')

    for tag, d in (('B', {'bat': bat_b, 'pcb': brd_b['pcb'] + prt_b['pcb'], 'metal': brd_b['metal'] + prt_b['metal'],
                          'chip': brd_b['chip'], 'small': brd_b['small'], 'wire': wire_b, 'clash': clash_b}),
                   ('A', {'bat': bat_a, 'pcb': brd_a['pcb'], 'metal': brd_a['metal'], 'chip': brd_a['chip'],
                          'small': brd_a['small'], 'clash': clash_a}),
                   ('C', {'bat': bat_a, 'pcb': brd_a['pcb'] + prt_c['pcb'], 'metal': brd_a['metal'] + prt_c['metal'],
                          'chip': brd_a['chip'], 'small': brd_a['small'], 'wire': wire_c, 'clash': clash_c})):
        for k, v in d.items():
            if os.path.exists(os.path.join(HERE, f'_int-{tag}-{k}.stl')):
                os.remove(os.path.join(HERE, f'_int-{tag}-{k}.stl'))
            if not v.is_empty():
                stl(v, f'_int-{tag}-{k}.stl')
    json.dump({'B': rows_b, 'A': rows_a, 'C': rows_c, 'w_out': round(w_out, 1), 'slide': round(slide, 1), 'TA': round(m20.T, 2), 'TB': round(m16.T, 2)},
              open(os.path.join(HERE, '_int-report.json'), 'w'))
