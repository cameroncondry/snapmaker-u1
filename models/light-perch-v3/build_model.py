"""U1 light perch V3. Units mm. Three printed parts; no lamp-retaining hardware.

Assembly: bar center X=Y=0, +Y toward room, tray underside Z=0.
Socket halves print on their outside Y faces, channels facing up.
Geometry is checked, but material strength and physical fit are unverified.
"""
from pathlib import Path
import json
import math
import cadquery as cq
import trimesh
import numpy as np

OUT = Path(__file__).resolve().parent
BAR = 20.49
SOCKET_CLEARANCE = 0.50  # Total across width. Adjust only after a fit test.
BASE_DIAMETER = 132.5
BASE_HEIGHT = 32.0
TRAY_CLEARANCE = 1.5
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
HALF_DEPTH = 17.0
R = (BASE_DIAMETER + TRAY_CLEARANCE) / 2
EDGE_BREAK = 0.6
MOUNT = [(x,y) for x in (-21,21) for y in (-8.5,8.5)]
CROSS_X = 23.0
CROSS_Z = -52.0
SCREW_INVENTORY = {3:[10,14,20],4:[10,20,30],5:[10,20,30,40],6:[10,20,30,40]}
TRAY_SCREW_LENGTH = 10
CROSS_SCREW_LENGTH = 30
KEY_Z = -62.0

def engraving(text,origin,normal=(0,0,1),xdir=(1,0,0),size=4.5):
    plane=cq.Plane(origin=origin,xDir=xdir,normal=normal)
    return cq.Workplane(plane).text(text,size,-.45,font='Arial',kind='bold',combine=False)

def box(x,y,z,at):
    return cq.Workplane('XY').box(x,y,z,centered=(True,True,False)).translate(at)

def cyl(r,h,at):
    return cq.Workplane('XY').circle(r).extrude(h).translate(at)

def cone(r1,r2,h,at):
    return cq.Workplane('XY').newObject([cq.Solid.makeCone(r1,r2,h)]).translate(at)

def along_y(shape):
    return shape.rotate((0,0,0),(1,0,0),-90)

def make_tray():
    p = cyl(R+WALL,FLOOR+LIP,(0,FORWARD,0))
    p = p.cut(cyl(R,LIP+1,(0,FORWARD,FLOOR)))
    p = p.cut(box(16,18,LIP+1,(0,FORWARD-R,FLOOR)))
    # Includes both lip rims, exterior bottom, cord-notch edges, and interior floor transition.
    p = p.edges().chamfer(EDGE_BREAK)
    for x,y in MOUNT:
        p = p.cut(cyl(2.25,FLOOR+2,(x,y,-1)))
        p = p.cut(cyl(4.2,4.4,(x,y,FLOOR-4.2)))
        # Small lead-ins at exposed screw openings; bearing seats stay flat.
        p = p.cut(cone(4.2,4.55,.35,(x,y,FLOOR-.35)))
        p = p.cut(cone(2.6,2.25,.35,(x,y,0)))
    p=p.cut(engraving('V3  M4x10',(0,43,-.01),(0,0,-1),(-1,0,0),4.5))
    p=p.cut(engraving('FRONT',(0,53,-.01),(0,0,-1),(-1,0,0),4.5))
    return p

def half_blank():
    # The same flat outer side continues from flange to sleeve end, giving full bed contact.
    # Sloping shoulders broaden the load transfer from the sleeve to the tray screws.
    outline = [(-28,0),(28,0),(28,-6),(17,-22),(17,-44),(30,-44),
               (30,-60),(17,-60),(17,-66),(-17,-66),(-17,-60),
               (-30,-60),(-30,-44),(-17,-44),(-17,-22),(-28,-6)]
    p = cq.Workplane('XZ').polyline(outline).close().extrude(-HALF_DEPTH)
    # Round reentrant lug roots, where chamfering alone does little for stress concentration.
    root_edges = []
    for e in p.edges('|Y').vals():
        c=e.Center()
        if abs(abs(c.x)-17)<.01 and any(abs(c.z-z)<.01 for z in (-44,-60)):
            root_edges.append(e)
    p = p.newObject(root_edges).fillet(2.0)
    # Break the remaining profile corners, then the edges of both broad faces.
    p = p.edges('|Y').chamfer(EDGE_BREAK)
    p = p.faces('>Y or <Y').edges().chamfer(EDGE_BREAK)
    return p

def mount_hole(x,y):
    # Nominal 4.5 mm round clearance plus a 45-degree roof toward the mating face.
    # The screw axis lies horizontally when this half is printed side-down.
    r=2.25
    circle=cyl(r,26,(x,y,-24))
    roof=(cq.Workplane('XY').polyline([(x-r/math.sqrt(2),y-r/math.sqrt(2)),
         (x+r/math.sqrt(2),y-r/math.sqrt(2)),(x,y-r*math.sqrt(2))])
         .close().extrude(26).translate((0,0,-24)))
    return circle.union(roof)

def make_socket_half(front=True):
    p=half_blank()
    # Open half-channel: no long bridge or hidden support over the bar's fitting surface.
    p=p.cut(box(BORE,BORE,ENGAGEMENT+1,(0,0,-FLANGE-ENGAGEMENT-.5)))
    flare=(cq.Workplane('XY').workplane(offset=-FLANGE-ENGAGEMENT-.05)
           .rect(BORE+1.2,BORE+1.2).workplane(offset=1.05).rect(BORE,BORE).loft())
    p=p.cut(flare)
    z=-FLANGE-FIRST_HOLE_TOP-HOLE_DIAMETER/2
    rod=(cq.Workplane('YZ').center(0,z).circle((ROD_DIAMETER+5)/2).extrude(40,both=True))
    p=p.cut(rod)
    # Conical edge breaks remain robust where the circular opening meets the split seam.
    for x,r1,r2 in [(-17,11.4,11),(16.6,11,11.4)]:
        lead=cone(r1,r2,.4,(0,0,0)).rotate((0,0,0),(0,1,0),90).translate((x,0,z))
        p=p.cut(lead)
    for x in (-21,21):
        p=p.cut(mount_hole(x,8.5))
        # Open to the split plane: slide an M4 nut in before closing the shells.
        p=p.cut(box(7.3,13.0,3.4,(x,6.4,-FLANGE)))
        # Chamfered nut-slot lips at the mating plane; no abrupt enlarged step.
        entry=(cq.Workplane('XZ',origin=(0,.3,0)).center(x,-4.3).rect(7.3,3.4)
               .workplane(offset=.31).rect(7.92,4.02).loft())
        p=p.cut(entry)
    exits=[]
    for e in p.edges().vals():
        c=e.Center(); bb=e.BoundingBox()
        if -24<bb.zmin and bb.zmax<-6.1 and abs(abs(c.x)-21)<3.5 and c.y>1:
            exits.append(e)
    p=p.newObject(exits).chamfer(.3)
    for x in (-CROSS_X,CROSS_X):
        p=p.cut(along_y(cyl(2.25,HALF_DEPTH+2,(x,-CROSS_Z,-1))))
        if front:
            p=p.cut(along_y(cyl(4.2,4.3,(x,-CROSS_Z,HALF_DEPTH-4.2))))
            p=p.cut(along_y(cone(4.2,4.6,.4,(x,-CROSS_Z,HALF_DEPTH-.4))))
        else:
            # Hex nut pockets on the outside face, accessible after assembly.
            nut=(cq.Workplane('XY').polygon(6,7.3/math.cos(math.pi/6)).extrude(3.5)
                 .translate((x,-CROSS_Z,HALF_DEPTH-3.4)))
            p=p.cut(along_y(nut))
            entrance=(cq.Workplane('XY').workplane(offset=HALF_DEPTH-.35)
                .center(x,-CROSS_Z).polygon(6,7.3/math.cos(math.pi/6))
                .workplane(offset=.36).polygon(6,8.0/math.cos(math.pi/6)).loft())
            p=p.cut(along_y(entrance))
        p=p.cut(along_y(cone(2.6,2.25,.35,(x,-CROSS_Z,0))))
    # Shallow assembly guides, outside the bar channel and screw/nut envelopes.
    # One receiving pocket is elongated along the line between keys to avoid overconstraint.
    for x in (-14,14):
        if front:
            key=box(2.4,1.8,4,(x,-.5,KEY_Z-2)).edges().chamfer(.25)
            p=p.union(key)
        else:
            w=2.9 if x<0 else 4.0
            p=p.cut(box(w,2.0,4.5,(x,.9,KEY_Z-2.25)))
            entry=(cq.Workplane('XZ',origin=(0,.35,0)).center(x,KEY_Z).rect(w,4.5)
                   .workplane(offset=.36).rect(w+.72,5.22).loft())
            p=p.cut(entry)
    p=p if front else p.mirror('XZ')
    side=1 if front else -1
    for text,z,size in [(f'M4x{TRAY_SCREW_LENGTH}',-7,4),('FRONT V3' if front else 'REAR V3',-19,4),(f'M4x{CROSS_SCREW_LENGTH}',-44,4)]:
        p=p.cut(engraving(text,(0,side*17.01,z),(0,side,0),(-side,0,0),size))
    return p

def print_orientation(p,front):
    p=p.rotate((0,0,0),(1,0,0),-90 if front else 90)
    bb=p.val().BoundingBox()
    return p.translate((-bb.xmin,-bb.ymin,-bb.zmin))

def coupon(clearance):
    # Two copies make a short split-channel coupon, in the same orientation as the socket.
    bore=BAR+clearance
    p=box(bore+8,4+bore/2,12,(0,(4+bore/2)/2,0))
    p=p.edges().chamfer(.4)
    p=p.cut(box(bore,bore,14,(0,0,-1)))
    p=p.rotate((0,0,0),(1,0,0),-90)
    bb=p.val().BoundingBox()
    p=p.translate((-bb.xmin,-bb.ymin,-bb.zmin))
    return p.cut(engraving(f'{bore:.2f}',((bore+8)/2,6,-.01),(0,0,-1),(-1,0,0),3.8))

def lamp_ring():
    return cyl(R+WALL,3,(0,0,0)).cut(cyl(R,5,(0,0,-1))).edges().chamfer(.4)

def hardware_coupon():
    """Clearance sample using M4x10: one round/hex station and one side-loaded nut slot."""
    p=box(45,20,12,(0,0,0)).edges().chamfer(.6)
    for x in (-11,11):
        p=p.cut(cyl(2.25,14,(x,0,-1)))
        p=p.cut(cyl(4.2,4.3,(x,0,7.8)))
        p=p.cut(cone(4.2,4.6,.4,(x,0,11.6)))
    nut=cq.Workplane('XY').polygon(6,7.3/math.cos(math.pi/6)).extrude(3.5).translate((-11,0,-.1))
    p=p.cut(nut)
    p=p.cut(box(7.3,14.5,3.4,(11,-2.85,1)))
    entrance=(cq.Workplane('XZ',origin=(0,-9.65,0)).center(11,2.7).rect(7.3,3.4)
              .workplane(offset=.36).rect(8.02,4.12).loft())
    p=p.cut(entrance)
    return p.cut(engraving('M4 FIT',(0,7,12.01),size=3.6))

def check_hardware_coupon(p):
    for x in (-11,11):
        screw=cyl(2,10,(x,0,-2.2)).union(cyl(3.5,4,(x,0,7.8)))
        nut=cq.Workplane('XY').polygon(6,7/math.cos(math.pi/6)).extrude(3.2)
        if x>0: nut=nut.rotate((0,0,0),(0,0,1),30)
        nut=nut.translate((x,0,.1 if x<0 else 1.1))
        assert p.intersect(screw).val().Volume()<.01, 'test block screw clearance'
        assert p.intersect(nut).val().Volume()<.01, 'test block nut clearance'

def export_part(name,p):
    assert len(p.solids().vals())==1 and p.val().isValid(), (name,'CAD invalid')
    cq.exporters.export(p,str(OUT/f'{name}.stl'),tolerance=.035,angularTolerance=.08)
    m=trimesh.load_mesh(OUT/f'{name}.stl')
    assert m.is_watertight and m.is_winding_consistent and m.volume>0, name
    assert len(m.split())==1, name
    return {'watertight':True,'consistent_winding':True,'connected_solids':1,
            'volume_mm3':round(m.volume,2),'size_mm':np.round(m.extents,3).tolist(),
            'min_print_z_mm':round(float(m.bounds[0,2]),6)}

def check_hardware(pieces):
    """Check nominal M4 screws/nuts against solids, including concealed screw tips."""
    hardware=[]
    for x,y in MOUNT:
        bolt=cyl(2,TRAY_SCREW_LENGTH,(x,y,1.8-TRAY_SCREW_LENGTH)).union(cyl(3.5,4,(x,y,1.8)))
        nut=(cq.Workplane('XY').polygon(6,7/math.cos(math.pi/6)).extrude(3.2)
             .rotate((0,0,0),(0,0,1),30).translate((x,y,-5.9)))
        hardware.extend([bolt,nut])
    for x in (-CROSS_X,CROSS_X):
        bolt=along_y(cyl(2,CROSS_SCREW_LENGTH,(x,-CROSS_Z,12.8-CROSS_SCREW_LENGTH)).union(cyl(3.5,4,(x,-CROSS_Z,12.8))))
        nut=along_y(cq.Workplane('XY').polygon(6,7/math.cos(math.pi/6)).extrude(3.2)
                    .translate((x,-CROSS_Z,-16.9)))
        hardware.extend([bolt,nut])
    for i,h in enumerate(hardware):
        for name,p in pieces:
            assert p.intersect(h).val().Volume()<.01,('hardware interference',i,name)

def main():
    assert TRAY_SCREW_LENGTH in SCREW_INVENTORY[4] and CROSS_SCREW_LENGTH in SCREW_INVENTORY[4]
    tray=make_tray(); front=make_socket_half(); rear=make_socket_half(False)
    pieces=[('tray',tray),('socket_front',front),('socket_rear',rear)]
    for i,(a,pa) in enumerate(pieces):
        for b,pb in pieces[i+1:]:
            assert pa.intersect(pb).val().Volume()<.01,(a,b,'collision')
    lamp=cyl(BASE_DIAMETER/2,BASE_HEIGHT,(0,FORWARD,FLOOR))
    bar=box(BAR,BAR,ENGAGEMENT,(0,0,-FLANGE-ENGAGEMENT))
    rod_z=-FLANGE-FIRST_HOLE_TOP-HOLE_DIAMETER/2
    rod=cq.Workplane('YZ').center(0,rod_z).circle(ROD_DIAMETER/2).extrude(40,both=True)
    for name,p in pieces:
        for ref,shape in [('lamp',lamp),('bar',bar),('rod',rod)]:
            assert p.intersect(shape).val().Volume()<.01,(name,ref)
    check_hardware(pieces)
    validation={}
    print_front=print_orientation(front,True); print_rear=print_orientation(rear,False)
    for name,p in [('tray',tray),('socket_front_side_print',print_front),('socket_rear_side_print',print_rear)]:
        validation[name]=export_part(name,p)
    for clearance in (.3,.5,.7):
        name=f'split_fit_{BAR+clearance:.2f}mm_print_2'
        validation[name]=export_part(name,coupon(clearance))
    validation['lamp_fit_ring_134mm']=export_part('lamp_fit_ring_134mm',lamp_ring())
    test_block=hardware_coupon()
    check_hardware_coupon(test_block)
    validation['m4_hardware_fit_test']=export_part('m4_hardware_fit_test',test_block)
    assembly=cq.Assembly(name='U1 light perch V3 - no lamp retention')
    for name,p in pieces:
        assembly.add(p,name=name,color=cq.Color('#8061ae') if name=='tray' else cq.Color('#586276'))
    assembly.export(str(OUT/'light_perch_v3_assembly.step'))
    imported=cq.importers.importStep(str(OUT/'light_perch_v3_assembly.step'))
    assert len(imported.solids().vals())==3 and all(s.isValid() for s in imported.solids().vals())
    validation['assembly_checks']={'printed_parts_do_not_overlap':True,'lamp_clears':True,
        'bar_20_49mm_clears':True,'rod_17mm_clears':True,'step_valid_solids':3,
        'nominal_fasteners_clear':True,'lamp_retention_added':False,
        'screw_sizes_in_user_inventory':True,'hardware_test_block_clearance':True,
        'physical_fit_tested':False,'load_tested':False}
    (OUT/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    from render_preview import preview
    preview(OUT,tray,front,rear,box(BAR,BAR,100,(0,0,-106)),print_front,print_rear)
    print(json.dumps(validation,indent=2))

if __name__=='__main__': main()
