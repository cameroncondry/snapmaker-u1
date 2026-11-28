"""Personal adaptation of Joywent's original 3MF. See README.md for setup and use."""
import argparse
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

import manifold3d as mf
import numpy as np
import trimesh
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

# All linear dimensions are in millimetres.
DAYS = ("M", "T", "W", "T", "F", "S", "S")
COUNT = 7
CLEAR_LENGTH = 12.2        # between parallel faces of intermediate dividers
CLEAR_WIDTH = 26.0         # maximum internal width, midway up the tapered wall
CLEAR_DEPTH = 11.60        # flat floor to lid underside
DIVIDER_WALL = 1.2
SIDE_WALL = 1.46           # straight body wall at mid-depth; native rail on the outside
FLOOR_WALL = 1.46
DIVIDER_GAP = 0.24         # top of divider to underside of the closed lid
SIDE_RELIEF = 0.0          # additional clearance per lid flank; 0 uses original fit

NATIVE_PITCH = 28.03
FIRST_JOIN = -16.4
DETENT_BAND_START = 3.5
AXIAL_FRAME = [[0,1,0,0],[0,0,1,0],[1,0,0,0]]
DEFAULT_SOURCE = Path.home() / "Downloads/3d-printing/original-downloads/3mf/单滑盖-3个隔间-v2-药盒图案.3mf"

def combine(parts):
    return mf.Manifold.batch_boolean([g.set_tolerance(.00015) for g in parts], mf.OpType.Add)

def read_original(path):
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("3D/3dmodel.model"))
        meta = {e.get("name"): e.text for e in root.findall("{*}metadata")}
        if meta.get("Designer") != "Joywent" or meta.get("DesignModelId") != "USbe8bd3c9627618":
            raise ValueError("Supply the original Joywent three-compartment, pill-pattern profile.")
        def mesh(number):
            tree = ET.fromstring(archive.read(f"3D/Objects/object_{number}.model"))
            vertices = [[float(v.get(k)) for k in ("z","x","y")] for v in tree.findall(".//{*}vertex")]
            faces = [[int(t.get(k)) for k in ("v1","v2","v3")] for t in tree.findall(".//{*}triangle")]
            solid = mf.Manifold(mf.Mesh64(np.asarray(vertices), np.asarray(faces,dtype=np.uint64)))
            if solid.status() != mf.Error.NoError:
                raise ValueError("Original mesh is invalid")
            return solid
        return mesh(21), mesh(20).translate((4,0,2))

def left(g,x):
    return g.trim_by_plane((-1,0,0),-x)

def right(g,x):
    return g.trim_by_plane((1,0,0),x)

def span(section, start, end):
    return mf.Manifold.extrude(section,end-start).transform([[0,0,1,start],[1,0,0,0],[0,1,0,0]])

def resize_band(g, axis, low, high, delta, anchor=0):
    """Lengthen only a local material band. Outside it, both sides translate rigidly."""
    if abs(delta)<1e-9:
        return g
    direction=np.eye(3)[axis]
    upper=g.trim_by_plane(direction,high-.02)
    lower=g.trim_by_plane(-direction,-low-.02)
    middle=g.trim_by_plane(direction,low).trim_by_plane(-direction,-high)
    scale=np.ones(3)
    scale[axis]+=delta/(high-low)
    if scale[axis]<=0:
        raise ValueError("Requested size consumes the adjustment band")
    middle=middle.translate(-direction*low).scale(scale).translate(direction*low)
    return combine([lower,middle,upper.translate(direction*delta)]).translate(-direction*delta*anchor)

def block(low, high):
    return mf.Manifold.cube(np.subtract(high, low)).translate(low)

def rounded_rect(length, width, radius):
    return mf.CrossSection.square((length-2*radius, width-2*radius), center=True).offset(
        radius, mf.JoinType.Round, circular_segments=32)

def well(length, width, depth, gap, wall):
    """One flared pocket with an eased floor, radiused corners and bevelled rim."""
    floor_z = 5.10-depth
    top = 5.10-gap
    bevel = min(.40,(wall-.48)/2)
    levels = [(floor_z, length-1.40, width-7.2, 1.4),
              (floor_z+.25, length-.55, width-6.3, 1.65),
              (floor_z+.70, length, width-5.2, 1.9),
              (floor_z+1.45, length, width-3.8, 1.9),
              (-.34,length,width,1.9), (2.42,length,width,1.9),
              (top-.58,length,width-3.6,1.9),
              (top-bevel,length,width-3.6,1.9),
              (top,length+2*bevel,width-3.6+2*bevel,1.9+bevel),
              (5.3,length+2*(bevel+5.3-top),width-3.6+2*(bevel+5.3-top),1.9+bevel+5.3-top)]
    layers = []
    for z, l, w, radius in levels:
        outline = rounded_rect(l,w,radius).to_polygons()[0]
        layers.append(np.column_stack((outline,np.full(len(outline), z))))
    # Clipper starts each loop at a different corner for some widths. Align the rings.
    for i, ring in enumerate(layers):
        first = np.lexsort((ring[:,1], ring[:,0]))[0]
        layers[i] = np.roll(ring, -first, axis=0)
    n = len(layers[0])
    vertices = np.vstack(layers)
    faces = [(0, i+1, i) for i in range(1,n-1)]
    for k in range(len(layers)-1):
        for j in range(n):
            a = k*n+j
            b = k*n+(j+1)%n
            faces.extend(((a,b,b+n),(a,b+n,a+n)))
    t = (len(layers)-1)*n
    faces.extend((t,t+i,t+i+1) for i in range(1,n-1))
    solid = mf.Manifold(mf.Mesh64(vertices,np.asarray(faces,dtype=np.uint64)))
    if solid.status()!=mf.Error.NoError or solid.volume()<=0:
        raise ValueError("The pocket loft did not form a solid.")
    return solid

def letter(label, size, x, y, bottom, thickness):
    path = TextPath((0,0),label,size=size,prop=FontProperties(family="DejaVu Sans",weight="bold"))
    mark = mf.CrossSection([np.asarray(p) for p in path.to_polygons()],mf.FillRule.EvenOdd)
    a,b,c,d = mark.bounds()
    return mf.Manifold.extrude(mark,thickness).translate((x-(a+c)/2,y-(b+d)/2,bottom))

def fill_cavity(body, top):
    # Below the rim, the original tray's storage air is disconnected from the exterior.
    bounds = body.bounding_box()
    mold = block((bounds[0]-1,bounds[1]-1,bounds[2]-1),(bounds[3]+1,bounds[4]+1,top))
    voids = (mold-body).decompose()
    trapped = [part for part in voids
               if part.bounding_box()[0]>bounds[0] and part.bounding_box()[3]<bounds[3]
               and part.bounding_box()[1]<-8 and part.bounding_box()[4]>8
               and part.bounding_box()[0]>-40]
    if len(trapped)!=1:
        raise ValueError("Could not isolate the original cavity")
    base = mold - combine([v for v in voids if v is not trapped[0]])
    roof = body.trim_by_plane((0,0,1),top-.015)
    return combine([base,roof])

def supported_original_loop(body):
    """Extend the original load-bearing cross-section down to the build plate."""
    bottom = body.bounding_box()[2]
    # Broadest upright section of the native loop, including its 20 mm slot.
    original_section = body.slice(0)
    outer = original_section.simplify(.012) ^ mf.CrossSection.square((12,50)).translate((-52,-25))
    # Overlap the original end bulkhead. A small first-layer bevel relieves the
    # bed-facing edges while the main bar is built vertically from the plate.
    inset = .32
    taper_parts = []
    for region in outer.decompose():
        # Build the outside ramp, then cut the matching slot ramp out of it.
        loops=region.to_polygons()
        solid_loop=mf.CrossSection([max(loops,key=lambda q:abs(mf.CrossSection([q],mf.FillRule.EvenOdd).area()))],mf.FillRule.EvenOdd)
        def bevel_loft(s0,s1):
            return mf.Manifold.batch_hull([mf.Manifold.extrude(s0,.002),
               mf.Manifold.extrude(s1,.002).translate((0,0,inset-.002))])
        ramp=bevel_loft(solid_loop.offset(-inset),solid_loop)
        for hole in (solid_loop-region).decompose():
            ramp-=bevel_loft(hole.offset(inset),hole)
        taper_parts.append(ramp)
    riser=mf.Manifold.extrude(outer,-bottom-inset+.02).translate((0,0,inset))
    retained=body-block((-60,-40,bottom-1),(-40.13,40,-.03))
    supported=combine([retained,combine([riser,*taper_parts]).translate((0,0,bottom))])
    # Blend the bed-supported shoulders into the original lower side chamfer.
    # This material stays below the moving skirt.
    band=mf.CrossSection.square((50,-2.70-bottom)).translate((-25,bottom))
    start=supported.transform(AXIAL_FRAME).slice(-40.52) ^ band
    finish=body.transform(AXIAL_FRAME).slice(-35.90) ^ band
    gusset=mf.Manifold.batch_hull([span(start,-40.54,-40.50),span(finish,-35.92,-35.88)])
    supported=combine([supported,gusset])
    # Add crossbar stock outside the slot; the original clear opening is retained.
    return resize_band(supported,0,-47.65,-46.60,.80,anchor=1)

def reinforce_grips(cover):
    """Replace six thin grip grooves per side with a backed, bevelled rib field."""
    section = cover.transform(AXIAL_FRAME).slice(0)
    strip = mf.CrossSection.square((1.45, 5.9)).translate((16.07, -2.45))
    filled = span(section ^ strip, 20.2, 39.8)
    def layer(x0, x1, y, z0, z1):
        return mf.Manifold.cube((x1-x0, .025, z1-z0)).translate((x0, y, z0))
    # The base spreads load over the skirt. Its ramps print face-down with the lid.
    skin = mf.Manifold.batch_hull([
        layer(-19.6, 40.45, 17.44, -1.75, 3.37),
        layer(-18.8, 39.7, 17.875, -1.14, 2.76),
    ])
    base = mf.Manifold.batch_hull([
        layer(21.1, 40.3, 17.44, -1.82, 3.34),
        layer(21.9, 39.5, 18.075, -1.00, 2.52),
    ])
    ribs = []
    for i in range(6):
        x = 23.8 + 2.8*i
        ribs.append(mf.Manifold.batch_hull([
            layer(x-1.05, x+1.05, 18.07, -1.05, 2.57),
            layer(x-.63, x+.63, 18.675, -.44, 1.96),
        ]))
    grip = combine([filled, skin, base, *ribs])
    return combine([cover, grip, grip.mirror((0,1,0))])

def rounded_stop_masks(width, side, clearance):
    """Conjugate plan profiles with a constant positive gap, open in the slide direction."""
    half_outer = (width+6)/2 + side-SIDE_WALL
    y = np.linspace(-half_outer-1, half_outer+1, 181)
    # A broad flat end across the central well. The shoulder turns toward the
    # side rails outside the opening, with zero slope at each end of the blend.
    fraction = np.clip((np.abs(y)-(half_outer-6.4))/5.6,0,1)
    ease = fraction*fraction*(3-2*fraction)
    x = -39.22 + 6.02*ease
    points = np.column_stack([x,y]).tolist() + [[115,y[-1]],[115,y[0]]]
    lid_boundary = mf.CrossSection([np.asarray(points)],mf.FillRule.EvenOdd)
    def solid(section):
        return mf.Manifold.extrude(section,16).translate((0,0,-6))
    return solid(lid_boundary), solid(lid_boundary.offset(clearance))

def stop_envelope(body, cover, width, side):
    """Continuous outer chamfer and round nose, seated on the existing ring base."""
    # The source ring has a flat top at Z=1.5. Match its actual perimeter up to
    # that height, then start the raised receiver inside its supported footprint.
    limits = mf.CrossSection.square((24.05,44)).translate((-42.035,-22))
    foot = (((body.slice(0)+cover.slice(0)) ^ limits).hull())
    half = (width+6)/2 + side-SIDE_WALL
    foot ^= mf.CrossSection.square((24.05,2*half)).translate((-42.035,-half))
    base = mf.Manifold.extrude(foot,4.15).translate((0,0,-2.64))
    levels = [(1.49,-42.0,half,5.8),(3.50,-42.0,half,5.8),
              (4.65,-42.0,half-1.15,4.95),(4.96,-42.0,half-1.46,4.75),
              (5.38,-41.93,half-1.88,4.50),(5.80,-41.71,half-2.30,4.20),
              (6.12,-41.43,half-2.62,4.00),(6.36,-41.06,half-2.86,3.80),
              (6.50,-40.44,half-3.00,3.62)]
    rings = []
    for z, left_x, half_w, r in levels:
        # Explicit semicircular corner samples give corresponding vertices in
        # every layer, including the two tangencies with the flat front face.
        xy = [(-17,-half_w),(-17,half_w)]
        for a in np.linspace(90,180,25):
            xy.append((left_x+r+r*np.cos(np.deg2rad(a)),half_w-r+r*np.sin(np.deg2rad(a))))
        for a in np.linspace(180,270,25):
            xy.append((left_x+r+r*np.cos(np.deg2rad(a)),-half_w+r+r*np.sin(np.deg2rad(a))))
        rings.append(np.column_stack((xy,np.full(len(xy),z))))
    n=len(rings[0]); faces=[(0,j+1,j) for j in range(1,n-1)]
    for k in range(len(rings)-1):
        for j in range(n):
            a=k*n+j; b=k*n+(j+1)%n
            faces.extend(((a,b,b+n),(a,b+n,a+n)))
    top=(len(rings)-1)*n
    faces.extend((top,top+j,top+j+1) for j in range(1,n-1))
    crown=mf.Manifold(mf.Mesh64(np.vstack(rings),np.asarray(faces,dtype=np.uint64)))
    return combine([base,crown])

def rebuild_stop(body, cover, width, side, relief, gap):
    """Cast one continuous fixed shoulder and trim the moving end to match it."""
    bottom, join, deck = -2.60, -31.52, 5.10-gap
    # Rebuild the outer crown from solid, corresponding sections.
    outside=stop_envelope(body,cover,width,side)
    stop_window = block((-42.028,-22,bottom),(join,22,7))
    outer = outside ^ stop_window
    moving, seat = rounded_stop_masks(width,side,.24+relief)
    # The running profile stays continuous into the existing double-sided catch.
    profile = body.transform(AXIAL_FRAME).slice(-24.85)
    core = span(profile,-42.02,join+.015).trim_by_plane((0,0,-1),-deck)
    lower = body.trim_by_plane((0,0,-1),-deck)
    lower -= stop_window
    fixed = outer-seat
    body = combine([lower,fixed,core ^ outer])
    # The native lip is retained where it contacts the indexing bumps. Across
    # the top the lid finishes in a full-thickness, vertical face.
    section = cover.transform(AXIAL_FRAME).slice(-10.25)
    stock = span(section,-42.02,join+.025)
    lip = cover.trim_by_plane((0,0,-1),-2.3)
    new_end = combine([stock,lip]) ^ outside ^ moving
    cover = combine([left(new_end,join+.02),right(cover,join)])
    return body,cover

def design(source,count,length,width,depth,wall,floor,gap,relief,side=SIDE_WALL):
    if not (3<=count<=7 and 9<=length<=32 and 25<=width<=36 and 9.5<=depth<=16
            and 1.46<=side<=2.4 and 1<=wall<=2.4 and 1.2<=floor<=2.4 and .16<=gap<=.65 and 0<=relief<=.35):
        raise ValueError("Parameter outside supported range; see README.")
    original, cover=read_original(source)
    pitch=length+wall
    extension=(count-1)*pitch-2*NATIVE_PITCH
    nose_takeup=10.2
    tail_takeup=1.2
    if 96.80 + extension - nose_takeup - tail_takeup > 120.000001:
        raise ValueError("These parameters exceed the 120 mm closed-length limit.")
    cover = reinforce_grips(cover)
    # Preserve the three original silhouettes independently of the rail layout.
    deck=cover.slice(6.49)
    icons=[]
    for xmin,xmax in [(-34,-15),(-8,18),(34.5,41.5)]:
        zone=mf.CrossSection.square((xmax-xmin,20)).translate((xmin,-10))
        icon=zone-deck
        icons.append(icon)
        cover=combine([cover,mf.Manifold.extrude(icon.offset(.06),.64).translate((0,0,5.86))])
    profile=original.transform(AXIAL_FRAME).slice(0)
    stop=FIRST_JOIN+NATIVE_PITCH
    bump=left(right(original,DETENT_BAND_START),stop)
    elements=[left(original,FIRST_JOIN)]
    for n in range(count-1):
        x=FIRST_JOIN+n*pitch
        shift=x+pitch-stop
        elements.extend([span(profile,x-.02,DETENT_BAND_START+shift+.02),
                         bump.translate((shift,0,0))])
    elements.append(right(original,stop+NATIVE_PITCH-.02).translate((extension,0,0)))
    # At an indexed stop the front edge of the lid still overhangs its catch.
    # Bias the row toward the eyelet so pills lift out at the corresponding click.
    centers = -36.909 + length/2 + np.arange(count)*pitch
    if centers[-1]+length/2 > 48+extension-nose_takeup-tail_takeup-3.4:
        raise ValueError("The last well needs at least 3.4 mm of end stock.")
    stock = side-SIDE_WALL
    body = combine(elements)
    # Move the complete bump train toward the ring. Only the raked entry and
    # the short straight beyond the final bump take up length.
    body=resize_band(body,0,37.64+extension,39.55+extension,-tail_takeup)
    body=resize_band(body,0,-37.28,-23.13,-nose_takeup)
    extension-=tail_takeup
    # Extend the flat skin on both sides of the pill emblem, preserving all end artwork.
    # For short custom versions trim plain spans or end artwork before making the cover.
    if extension>=0:
        cover=resize_band(cover,0,18,20,extension/2)
        cover=resize_band(cover,0,-15,-8,extension/2)
    else:
        # Retain original locking lip & end wall. Remove central decoration as needed.
        seam=-15.8
        end=seam-extension
        if end>35:
            raise ValueError("Cover too short for the native closure")
        cover=combine([left(cover,seam),right(cover,end-.02).translate((extension,0,0))])
    cover=resize_band(cover,0,-37.1,-22.95,-nose_takeup)
    body=resize_band(body,2,-6.5,-5.04,floor-1.46,anchor=1)
    body=resize_band(body,2,-3.48,-2.65,depth-10.14,anchor=1)
    # Cut the same plain bands in both parts, including the curved closure. The
    # central artwork and both outer rail cross-sections then retain their shape.
    for low, high in [(10.5, 12.9), (-12.9, -10.5)]:
        delta = (width - 29) / 2 + stock
        anchor = int(low < 0)
        body = resize_band(body, 1, low, high, delta, anchor)
        cover = resize_band(cover, 1, low, high, delta + relief, anchor)
    body = supported_original_loop(fill_cavity(body,5.10-gap))
    body,cover=rebuild_stop(body,cover,width,side,relief,gap)
    xmin,_,_,xmax,_,_=cover.bounding_box()
    span_x=xmax-xmin
    for icon, fraction, scale, depth_z in zip(icons,(.16,.52,.88),
            ((.72,.48,.80) if span_x<65 else (1,1,1)),(.40,.32,.32)):
        a,b,c,d=icon.bounds()
        motif=icon.translate((-(a+c)/2,0)).scale((scale,scale)).translate((xmin+fraction*span_x,0))
        cover-=mf.Manifold.extrude(motif,depth_z+.04).translate((0,0,6.50-depth_z))
    cutter = well(length,width,depth,gap,wall)
    body -= combine([cutter.translate((x,0,0)) for x in centers])
    return body,cover,centers

def mesh_arrays(g):
    for tolerance, digits in [(.004,4),(.007,5),(.015,5)]:
        try:
            return clean_mesh(g,tolerance,digits)
        except ValueError as exc:
            error=exc
    raise error

def clean_mesh(g,tolerance,digits):
    mesh=g.simplify(tolerance).to_mesh64()
    # Weld at STL precision before writing either container, then discard collapsed edges.
    v=np.asarray(mesh.vert_properties)[:,:3].astype(np.float32)
    t=trimesh.Trimesh(v,np.asarray(mesh.tri_verts),process=False)
    t.merge_vertices(digits_vertex=digits)
    f=t.faces
    t.update_faces((f[:,0]!=f[:,1]) & (f[:,1]!=f[:,2]) & (f[:,0]!=f[:,2]))
    t.update_faces(t.unique_faces())
    t.remove_unreferenced_vertices()
    # A collinear join triangle can survive float conversion. Split the neighbour
    # on its longest edge at the middle vertex, then discard the zero-area face.
    for _ in range(6):
        bad=np.flatnonzero(~t.nondegenerate_faces(height=1e-8))
        if not len(bad):
            break
        faces=t.faces.copy().tolist()
        for i in bad:
            tri=faces[i]
            if tri is None:
                continue
            distances=[np.linalg.norm(t.vertices[tri[k]]-t.vertices[tri[(k+1)%3]]) for k in range(3)]
            k=int(np.argmax(distances))
            a,b,c=tri[k],tri[(k+1)%3],tri[(k+2)%3]
            neighbour=next(j for j,row in enumerate(faces) if j!=i and row and a in row and b in row)
            row=faces[neighbour]
            d=next(v for v in row if v!=a and v!=b)
            faces[neighbour]=[b,c,d]
            faces.append([c,a,d])
            faces[i]=None
        if len(bad):
            t=trimesh.Trimesh(t.vertices,[row for row in faces if row],process=False)
    if t.body_count>1 or not t.is_watertight:
        pieces=sorted(t.split(only_watertight=False,repair=False),key=lambda part:abs(part.volume),reverse=True)
        # Ignore only sub-0.0001 mm³ internal voids left where the optional liners
        # meet the source fillet. Anything large, external or open fails validation.
        if len(pieces)>1 and all((part.is_watertight and -.0001<part.volume<.000001) or part.area<.001 for part in pieces[1:]):
            t=pieces[0]
    if not t.is_volume or t.body_count!=1 or not np.all(t.nondegenerate_faces(height=1e-8)):



        raise ValueError("Export did not produce one closed, oriented solid")
    return t.vertices,t.faces

def export_stl(g,path):
    v,f=mesh_arrays(g)
    trimesh.Trimesh(v,f,process=False).export(path)

def color_parts(body, lid, centers, depth, width):
    """Split each assembled solid into touching base and accent volumes."""
    floor_z = 5.10 - depth
    tray_letters = []
    for i, x in enumerate(centers):
        name = ("Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday")[i]
        tray_letters.append((name+" initial",letter(DAYS[i],8.6,x,0,floor_z-.91,.91),3))

    deck = lid.slice(6.49)
    contour = max(deck.to_polygons(),key=lambda p:abs(mf.CrossSection([p],mf.FillRule.EvenOdd).area()))
    recesses = mf.CrossSection([contour],mf.FillRule.EvenOdd)-deck
    thumb = mf.CrossSection()
    arrow = mf.CrossSection()
    pill = mf.CrossSection()
    xmin,_,_,xmax,_,_ = lid.bounding_box()
    thumb_end=xmin+.32*(xmax-xmin)
    arrow_start=xmin+.73*(xmax-xmin)
    for shape in recesses.decompose():
        lo,_,hi,_ = shape.bounds()
        if hi < thumb_end:
            thumb += shape
        elif lo > arrow_start:
            arrow += shape
        else:
            pill += shape
    accents = []
    for name, shape in [("Pill emblem",pill),("Direction arrow",arrow)]:
        if shape.is_empty():
            continue
        patch = mf.Manifold.extrude(shape.offset(.06),.68).translate((0,0,5.82))
        lid = combine([lid,patch])
        accents.append((name,mf.Manifold.extrude(shape,.54).translate((0,0,5.96)),3))
    # Keep the actual fingerprint channels open. Colour the lands surrounding them.
    thumb_foot = thumb.hull().offset(.65)
    thumb_insert = lid ^ mf.Manifold.extrude(thumb_foot,.36).translate((0,0,6.14))
    accents.append(("Fingerprint surround",thumb_insert,3))
    def split(parent, inserts, base_name, slot):
        pieces = [(name, solid ^ parent, tool) for name,solid,tool in inserts]
        base = parent - combine([g for _,g,_ in pieces])
        return [(base_name,base,slot)]+pieces
    return split(body,tray_letters,"Tray base",1),split(lid,accents,"Lid base",2)

def orient_parts(parts, flip):
    def rotate(g):
        return g.rotate((180,0,0)) if flip else g
    bounds = np.array([rotate(g).bounding_box()[:3] for _,g,_ in parts])
    offset = -bounds.min(axis=0)
    return [(name,rotate(g).translate(offset),tool) for name,g,tool in parts]

def arrays(solid):
    meshes = [mesh_arrays(p) for p in solid.decompose() if p.volume()>.000001]
    if not meshes:
        raise ValueError("Empty material volume")
    offsets = np.cumsum([0]+[len(v) for v,f in meshes[:-1]])
    return np.vstack([v for v,f in meshes]),np.vstack([f+i for (_,f),i in zip(meshes,offsets)])

def u1_settings(profile_root):
    import json
    def profile(kind,name):
        settings=json.loads((profile_root/kind/(name+".json")).read_text(encoding="utf-8-sig"))
        parent=profile(kind,settings["inherits"]) if "inherits" in settings else {}
        return parent|settings
    machine="Snapmaker U1 (0.4 nozzle)"
    process="0.16mm Standard @Snapmaker U1 (0.4 nozzle)"
    settings=profile("machine",machine)|profile("process",process)
    generic=profile("filament","Generic PLA")
    for key,value in generic.items():
        settings[key]=value*3 if isinstance(value,list) and len(value)==1 else value
    for key in ("name","type","from","instantiation","description","inherits","compatible_printers",
                "renamed_from","setting_id","filament_id"):
        settings.pop(key,None)
    settings.update(printer_settings_id=machine,print_settings_id=process,
                    filament_settings_id=["Generic PLA"]*3,
                    filament_colour=["#397E80","#344D68","#FFD58A"],wall_loops="3",
                    layer_height=".16",wall_generator="arachne",enable_support="0",
                    enable_prime_tower="1",curr_bed_type="Textured PEI Plate",
                    wipe_tower_x=["175"],wipe_tower_y=["125"])
    return settings

def write_project(path, groups, settings):
    import json
    root=ET.Element("model",{"unit":"millimeter","xmlns":"http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
                             "xml:lang":"en-US","xmlns:BambuStudio":"http://schemas.bambulab.com/package/2021"})
    for key,value in [("Application","BambuStudio-01.10.01.50"),("BambuStudio:3mfVersion","1"),
                      ("Title","Seven-day pocket pill box"),("Designer","Local adaptation of Joywent"),
                      ("License","MakerWorld Standard Digital File License")]:
        ET.SubElement(root,"metadata",name=key).text=value
    res=ET.SubElement(root,"resources")
    build=ET.SubElement(root,"build")
    config=ET.Element("config")
    def meta(node,k,v): ET.SubElement(node,"metadata",key=k,value=str(v))
    next_id=1
    group_ids=[]
    for group_name,parts,ox,oy in groups:
        group_id=next_id+len(parts)
        group_ids.append(group_id)
        cfg=ET.SubElement(config,"object",id=str(group_id))
        meta(cfg,"name",group_name)
        meta(cfg,"extruder",parts[0][2])
        if group_name=="Tray":
            meta(cfg,"wall_loops","5")
        part_ids=[]
        for name,solid,slot in parts:
            id=str(next_id)
            next_id+=1
            part_ids.append(id)
            verts,faces=arrays(solid)
            obj=ET.SubElement(res,"object",id=id,type="model",name=name)
            mesh=ET.SubElement(obj,"mesh")
            vs=ET.SubElement(mesh,"vertices")
            ts=ET.SubElement(mesh,"triangles")
            for v in verts: ET.SubElement(vs,"vertex",dict(zip("xyz",[format(n,".9g") for n in v])))
            for f in faces: ET.SubElement(ts,"triangle",dict(zip(("v1","v2","v3"),map(str,f))))
            part=ET.SubElement(cfg,"part",id=id,subtype="normal_part")
            meta(part,"name",name)
            meta(part,"extruder",slot)
            meta(part,"matrix","1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
        obj=ET.SubElement(res,"object",id=str(group_id),type="model",name=group_name)
        comps=ET.SubElement(obj,"components")
        for id in part_ids: ET.SubElement(comps,"component",objectid=id)
        ET.SubElement(build,"item",objectid=str(group_id),transform=f"1 0 0 0 1 0 0 0 1 {ox} {oy} 0",printable="1")
        next_id+=1
    plate=ET.SubElement(config,"plate")
    meta(plate,"plater_id",1)
    meta(plate,"plater_name","Pocket pill box")
    meta(plate,"filament_map_mode","Auto For Flush")
    meta(plate,"filament_maps","1 2 3")
    for i,id in enumerate(group_ids):
        inst=ET.SubElement(plate,"model_instance")
        for k,v in [("object_id",id),("instance_id",0),("identify_id",100+i)]:meta(inst,k,v)
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/octet-stream"/></Types>')
        z.writestr("_rels/.rels",'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="model" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        for file,node in [("3D/3dmodel.model",root),("Metadata/model_settings.config",config)]:
            z.writestr(file,ET.tostring(node,encoding="utf-8",xml_declaration=True))
        z.writestr("Metadata/project_settings.config",json.dumps(settings,indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=DEFAULT_SOURCE)
    p.add_argument("--out",type=Path,default=Path(__file__).resolve().parent)
    p.add_argument("--profiles",type=Path,default=Path("/Applications/Snapmaker Orca.app/Contents/Resources/profiles/Snapmaker"))
    p.add_argument("--count",type=int,default=COUNT)
    for name,value in [("length",CLEAR_LENGTH),("width",CLEAR_WIDTH),("depth",CLEAR_DEPTH),
                       ("wall",DIVIDER_WALL),("side",SIDE_WALL),("floor",FLOOR_WALL),("gap",DIVIDER_GAP),("relief",SIDE_RELIEF)]:
        p.add_argument("--"+name,type=float,default=value)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    settings=u1_settings(a.profiles)
    for tag,count in [("full",a.count),("fit",min(a.count,3))]:
        body,lid,centers=design(a.source,count,a.length,a.width,a.depth,a.wall,a.floor,a.gap,a.relief,a.side)
        tray,cover=color_parts(body,lid,centers,a.depth,a.width)
        groups=[("Tray",orient_parts(tray,False),28,45),("Lid",orient_parts(cover,True),28,98)]
        for name,parts,_,_ in groups:
            stem=("fit-" if tag=="fit" else "")+("body" if name=="Tray" else "lid")
            export_stl(parts[0][1],a.out/(stem+".stl"))
            v,f=arrays(combine([solid for _,solid,_ in parts[1:]]))
            trimesh.Trimesh(v,f,process=False).export(a.out/(stem+"-inlays.stl"))
        write_project(a.out/(tag+"-set.3mf"),groups,settings)
        bounds=np.array([body.bounding_box(),lid.bounding_box()])
        print(tag,"closed envelope:",bounds[:,3:].max(axis=0)-bounds[:,:3].min(axis=0))
if __name__=="__main__":
    main()
