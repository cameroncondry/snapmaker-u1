"""Adjustable light perch concept. Units: mm. Run with Python + cadquery, trimesh, numpy, pillow.

Assembly coordinates: bar at x=y=0, +y toward room, tray underside z=0.
The bar cap seats against the socket flange at z=-6. Print STLs are reoriented.
This is a geometric prototype, not a load-rated or physically tested design.
"""
from pathlib import Path
import json
import math
import cadquery as cq
import trimesh
import numpy as np

OUT = Path(__file__).resolve().parent
BAR = 20.49
SOCKET_CLEARANCE = 0.50  # Total across width, not per face. Select after fit-test.
BASE_DIAMETER = 132.5
BASE_HEIGHT = 32.0
TRAY_CLEARANCE = 1.5  # Total diametral clearance.
FORWARD = 10.0
FLOOR = 6.0
LIP = 14.0
WALL = 3.0
FLANGE = 6.0
ENGAGEMENT = 60.0
FIRST_HOLE_TOP = 18.0
HOLE_DIAMETER = 9.0
ROD_DIAMETER = 17.0
BORE = BAR + SOCKET_CLEARANCE
OUTER = BORE + 9.0
R = (BASE_DIAMETER + TRAY_CLEARANCE) / 2
PIVOT_X = R + WALL + 4
TAB_Z = FLOOR + BASE_HEIGHT + 0.8
TAB_T = 3.2
MOUNT = [(x, y) for x in (-21, 21) for y in (-21, 21)]

def box(x, y, z, at):
    return cq.Workplane('XY').box(x, y, z, centered=(True, True, False)).translate(at)

def cyl(r, h, at):
    return cq.Workplane('XY').circle(r).extrude(h).translate(at)

def hex_prism(flat, h, at):
    return cq.Workplane('XY').polygon(6, flat / math.cos(math.pi/6)).extrude(h).translate(at)

def make_tray():
    p = cyl(R+WALL, FLOOR, (0, FORWARD, 0))
    lip = cyl(R+WALL, LIP, (0, FORWARD, FLOOR)).cut(cyl(R, LIP+2, (0, FORWARD, FLOOR-1)))
    # Open-top rear cable notch: does not require passing the plug through a hole.
    lip = lip.cut(box(16, 18, LIP+2, (0, FORWARD-R, FLOOR-0.1)))
    p = p.union(lip)
    for s in (-1, 1):
        px = s*PIVOT_X
        p = p.union(cyl(6, TAB_Z, (px, FORWARD, 0)))
        # Pivot screw clearance and outward-opening M3 nut insertion slot.
        p = p.cut(cyl(1.7, 15, (px, FORWARD, TAB_Z-13)))
        p = p.cut(box(10, 5.8, 2.6, (px+s*1.9, FORWARD, TAB_Z-6.8)))
    for x,y in MOUNT:
        p = p.cut(cyl(2.25, FLOOR+2, (x,y,-1)))
        p = p.cut(cyl(4.2, 4.2+0.2, (x,y,FLOOR-4.2)))
    return p

def make_socket():
    p = box(56, 56, FLANGE, (0,0,-FLANGE))
    tube = box(OUTER, OUTER, ENGAGEMENT, (0,0,-FLANGE-ENGAGEMENT))
    tube = tube.cut(box(BORE, BORE, ENGAGEMENT+1, (0,0,-FLANGE-ENGAGEMENT-0.5)))
    # Entry flare only at open end; nominal bore remains above the first millimeter.
    flare = (cq.Workplane('XY').workplane(offset=-FLANGE-ENGAGEMENT-0.05)
             .rect(BORE+1.2, BORE+1.2).workplane(offset=1.05).rect(BORE,BORE).loft())
    tube = tube.cut(flare)
    p = p.union(tube)
    # Front/rear buttresses, clear of left/right rod access.
    for s in (-1,1):
        rib = (cq.Workplane('YZ').polyline([(s*(OUTER/2-1),-FLANGE),
               (s*26,-FLANGE), (s*(OUTER/2-1),-40)]).close().extrude(3,both=True))
        p = p.union(rib)
    center = -FLANGE-FIRST_HOLE_TOP-HOLE_DIAMETER/2
    half = (ROD_DIAMETER+5)/2
    # House-shaped openings: a 45 degree roof in the supplied print orientation.
    window = (cq.Workplane('YZ').polyline([(-half,center+half), (half,center+half),
               (half,center-half), (0,center-2*half), (-half,center-half)])
               .close().extrude(45,both=True))
    p = p.cut(window)
    for x,y in MOUNT:
        p = p.cut(cyl(2.25, FLANGE+2, (x,y,-FLANGE-1)))
        p = p.cut(hex_prism(7.3, 3.5, (x,y,-FLANGE-0.1)))
    return p

def make_tab():
    p = box(12, 10, TAB_T, (-6,0,0))
    p = p.union(cyl(5, TAB_T, (0,0,0))).union(cyl(5, TAB_T, (-12,0,0)))
    return p.cut(cyl(1.7, TAB_T+2, (0,0,-1)))

def coupon(clearance):
    bore = BAR+clearance
    p = box(bore+8,bore+8,12,(0,0,0)).cut(box(bore,bore,14,(0,0,-1)))
    return p

def lamp_ring():
    return cyl(R+WALL,3,(0,0,0)).cut(cyl(R,5,(0,0,-1)))

def export_part(name, p):
    assert len(p.solids().vals()) == 1, (name, 'not one solid')
    assert p.val().isValid(), (name, 'invalid CAD')
    cq.exporters.export(p, str(OUT/f'{name}.stl'), tolerance=0.04, angularTolerance=0.08)
    mesh = trimesh.load_mesh(OUT/f'{name}.stl')
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0, name
    assert len(mesh.split()) == 1, (name,'disconnected mesh')
    return {'watertight': True, 'consistent_winding': True, 'connected_solids': 1,
            'volume_mm3': round(mesh.volume,2), 'size_mm': np.round(mesh.extents,3).tolist()}

def main():
    tray, socket, tab = make_tray(), make_socket(), make_tab()
    right = tab.translate((PIVOT_X,FORWARD,TAB_Z))
    left = tab.rotate((0,0,0),(0,0,1),180).translate((-PIVOT_X,FORWARD,TAB_Z))
    pieces = [('tray',tray),('socket',socket),('tab_right',right),('tab_left',left)]
    for i,(a,pa) in enumerate(pieces):
        for b,pb in pieces[i+1:]:
            overlap = pa.intersect(pb).val().Volume()
            assert overlap < 0.01, (a,b,overlap)
    lamp = cyl(BASE_DIAMETER/2,BASE_HEIGHT,(0,FORWARD,FLOOR))
    for name,part in pieces:
        assert lamp.intersect(part).val().Volume() < 0.01, ('lamp collision',name)
    # Exact 17 mm rod clearance through first-hole location.
    rod_z = -FLANGE-FIRST_HOLE_TOP-HOLE_DIAMETER/2
    rod = cq.Workplane('YZ').center(0,rod_z).circle(ROD_DIAMETER/2).extrude(60,both=True)
    assert socket.intersect(rod).val().Volume() < 0.01
    validation = {}
    validation['tray'] = export_part('tray',tray)
    validation['socket_print_orientation'] = export_part('socket_print_orientation',socket.rotate((0,0,0),(1,0,0),180))
    validation['retaining_tab_print_2'] = export_part('retaining_tab_print_2',tab)
    for clearance in (0.30,0.50,0.70):
        name = f'socket_fit_{BAR+clearance:.2f}mm'
        validation[name] = export_part(name,coupon(clearance))
    validation['lamp_fit_ring_134mm'] = export_part('lamp_fit_ring_134mm',lamp_ring())
    assembly = cq.Assembly(name='Light perch V1 - untested concept')
    for name,part in pieces:
        assembly.add(part,name=name,color=cq.Color('#715497') if name != 'socket' else cq.Color('#464957'))
    assembly.export(str(OUT/'light_perch_assembly.step'))
    validation['assembly_checks'] = {'printed_parts_do_not_overlap':True,'lamp_base_fits':True,
        'rod_17mm_clears_socket':True,'physical_fit_tested':False,'load_tested':False}
    (OUT/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')

    bar = box(BAR,BAR,105,(0,0,-111))
    from render_preview import preview
    preview(OUT,tray,socket,right,left,bar)
    print(json.dumps(validation,indent=2))

if __name__ == '__main__':
    main()
