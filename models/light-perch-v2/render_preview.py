"""Depth-buffered rendering of the real CAD surfaces; called by build_model.py."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def render_scene(items, path, focus=(0.,5.,-20.), scale=4.1):
    width,height=1000,900
    pixels=np.full((height,width,3),(247,245,250),dtype=np.uint8)
    depth=np.full((height,width),-np.inf)
    target=np.array(focus); direction=np.array([230.,-310.,210.])-target
    direction/=np.linalg.norm(direction)
    right=np.cross([0,0,1],direction); right/=np.linalg.norm(right)
    up=np.cross(direction,right)
    light=np.array([-.3,-.5,1.]); light/=np.linalg.norm(light)
    for part,color in items:
        verts,faces = part.val().tessellate(0.12)
        vertices=np.array([v.toTuple() for v in verts])-target
        screen=np.column_stack((500+vertices@right*scale,450-vertices@up*scale,vertices@direction))
        for face in faces:
            ids=np.array(face); a,b,c=screen[ids]
            lo=np.maximum(np.floor(np.min([a[:2],b[:2],c[:2]],axis=0)).astype(int),0)
            hi=np.minimum(np.ceil(np.max([a[:2],b[:2],c[:2]],axis=0)).astype(int),[width-1,height-1])
            if np.any(hi<lo): continue
            denom=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(denom)<1e-9: continue
            yy,xx=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; xx=xx+.5; yy=yy+.5
            w0=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/denom
            w1=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/denom
            w2=1-w0-w1; z=w0*a[2]+w1*b[2]+w2*c[2]
            region=depth[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
            mask=(w0>=-1e-8)&(w1>=-1e-8)&(w2>=-1e-8)&(z>region)
            if not np.any(mask): continue
            va,vb,vc=vertices[ids]; normal=np.cross(vb-va,vc-va); normal/=max(np.linalg.norm(normal),1e-12)
            shade=.45+.55*max(0,float(normal@light))
            rgb=np.clip(np.array(color)*255*shade,0,255).astype(np.uint8)
            region[mask]=z[mask]
            pixels[lo[1]:hi[1]+1,lo[0]:hi[0]+1][mask]=rgb
    Image.fromarray(pixels).save(path)

def preview(out, tray, front, rear, bar, print_front, print_rear):
    purple = (.48,.35,.65); dark=(.29,.32,.39); blue=(.39,.47,.59)
    scenes = [
        [(tray,purple),(front,dark),(rear,blue),(bar,(.6,.62,.66))],
        [(tray,purple),(front.translate((0,25,-24)),dark),
         (rear.translate((0,-25,-24)),blue)]]
    files=[]
    for i,scene in enumerate(scenes):
        path=out/f'_render_{i}.png'; render_scene(scene,path); files.append(path)
    canvas=Image.new('RGB',(2100,1180),(247,245,250)); draw=ImageDraw.Draw(canvas)
    font='/System/Library/Fonts/Helvetica.ttc'
    title=ImageFont.truetype(font,44); heading=ImageFont.truetype(font,28); body=ImageFont.truetype(font,24)
    draw.text((70,35),'U1 LIGHT PERCH / V2',font=title,fill='#211b2b')
    for i,path in enumerate(files):
        canvas.paste(Image.open(path).convert('RGB'),(30+i*1040,165))
        path.unlink()
    draw.text((90,125),'Assembled · lamp and fasteners omitted',font=heading,fill='#211b2b')
    draw.text((1110,125),'Exploded · tray and two socket halves',font=heading,fill='#211b2b')
    draw.text((70,1080),'No retaining tabs · chamfered edges · side-printed socket halves · M4 fasteners',font=body,fill='#4d4556')
    draw.text((70,1120),'PETG prototype — geometry checked; physical fit and load capacity unverified.',font=body,fill='#4d4556')
    canvas.save(out/'preview.png')
    p=out/'_orientation.png'
    render_scene([(print_front.translate((-65,0,0)),dark),
                  (print_rear.translate((5,0,0)),blue)],p,focus=(0.,33.,0.),scale=5.0)
    plate=Image.new('RGB',(1100,1100),(247,245,250)); d=ImageDraw.Draw(plate)
    d.text((50,35),'V2 SOCKET / PRINT ORIENTATION',font=heading,fill='#211b2b')
    plate.paste(Image.open(p),(50,100));p.unlink()
    d.text((50,995),'Flat outside faces on bed · channels face up',font=body,fill='#4d4556')
    d.text((50,1035),'Socket length lies within layers · each half is 17 mm tall',font=body,fill='#4d4556')
    plate.save(out/'print_orientation.png')
