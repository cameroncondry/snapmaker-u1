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


if __name__ == '__main__':
    from build_model import build, OUT
    shim = build()
    temporary = OUT / '_perspective.png'
    render_scene([(shim, (.43,.38,.68))], temporary, focus=(10.,20.,.5), scale=17)
    canvas=Image.new('RGB',(1500,1000),(247,245,250))
    d=ImageDraw.Draw(canvas)
    font='/System/Library/Fonts/Helvetica.ttc'
    title=ImageFont.truetype(font,40)
    body=ImageFont.truetype(font,25)
    d.text((55,35),'ROUNDED SHIM / 20 × 40 × 1 mm',font=title,fill='#211b2b')
    canvas.paste(Image.open(temporary).resize((850,765)), (625,130))
    temporary.unlink()
    d=ImageDraw.Draw(canvas)
    # Top view from the actual tessellated CAD surfaces.
    vertices, faces=shim.val().tessellate(.005)
    for face in faces:
        pts=[vertices[i].toTuple() for i in face]
        if all(abs(v[2]-1)<1e-6 for v in pts):
            d.polygon([(200+v[0]*13,760-v[1]*13) for v in pts],fill='#7364ad')
    d.line((200,800,460,800),fill='#686071',width=2)
    for x in (200,460): d.line((x,788,x,812),fill='#686071',width=2)
    d.text((290,815),'20 mm',font=body,fill='#211b2b')
    d.line((150,240,150,760),fill='#686071',width=2)
    for y in (240,760): d.line((138,y,162,y),fill='#686071',width=2)
    d.text((52,480),'40 mm',font=body,fill='#211b2b')
    d.text((215,155),'Rounded nose: R10',font=body,fill='#211b2b')
    d.text((220,880),'Rear corners: R2',font=body,fill='#211b2b')
    d.text((860,830),'Constant 1 mm thickness',font=body,fill='#211b2b')
    d.text((55,950),'Flat print orientation · overall dimensions in millimetres',font=body,fill='#4d4556')
    canvas.save(OUT/'preview.png')
