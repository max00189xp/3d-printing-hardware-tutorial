"""Illustrations, type and projection helpers. Uses the embedded v2 artwork."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from functools import lru_cache
import io,re,base64,ctypes as c
from pathlib import Path
from math import pi,cos,sin,exp

W,H=1280,720
ink='#102b43'; muted='#416078'; ocean='#006a75'; mint='#46e0ca'; orange='#ff973b'
fire='#bd4912'; white='#ffffff'; edge='#c5d7dd'; paper='#edf4f5'; night='#092139'
violet='#8377cc'; blue='#316dc0'
def clamp(x):return min(1,max(x,0))
def ease(x):
    x=clamp(x)
    return x*x*(3-2*x)
def font_bytes():
    g=c.windll.gdi32
    dc=g.CreateCompatibleDC(0)
    ft=g.CreateFontW(-48,0,0,0,400,0,0,0,136,0,0,0,0,'Noto Sans TC')
    old=g.SelectObject(dc,ft)
    size=g.GetFontData(dc,0,0,None,0)
    data=c.create_string_buffer(size)
    g.GetFontData(dc,0,0,data,size)
    g.SelectObject(dc,old)
    g.DeleteObject(ft)
    g.DeleteDC(dc)
    return data.raw
FONTS=font_bytes()
@lru_cache(20)
def font(size,weight):
    f=ImageFont.truetype(io.BytesIO(FONTS),size)
    f.set_variation_by_name(weight)
    return f
@lru_cache(420)
def letter(s,sz,color,weight,limit):
    f=font(sz,weight)
    while limit and f.getlength(s)>limit:
        sz-=1
        f=font(sz,weight)
    # Align Chinese and Latin characters by their shared typographic baseline.
    b=f.getbbox('機')
    center=(b[3]+b[1])//2
    pad=sz
    im=Image.new('RGBA',(int(f.getlength(s))+10,pad*2))
    ImageDraw.Draw(im).text((5,pad-center),s,font=f,fill=color)
    return im
def txt(im,x,y,s,size=28,col=ink,weight='Bold',align='l',limit=None):
    t=letter(str(s),size,col,weight,limit)
    xx={'c':x-t.width/2,'l':x-5,'r':x-t.width+5}[align]
    im.paste(t,(round(xx),round(y-t.height/2)),t)
def box(im,b,c,r=14,outline=None,width=1):
    ImageDraw.Draw(im).rounded_rectangle(b,r,c,outline,width=width)
def line(im,p,c,w=3):
    ImageDraw.Draw(im).line(p,c,width=w,joint='curve')
def dot(im,x,y,r,c):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=c)
def poly(im,p,c):ImageDraw.Draw(im).polygon(p,c)
def arrow(im,x,y,X,Y,c,w=4):
    from math import atan2
    a=atan2(Y-y,X-x)
    line(im,[(x,y),(X-6*cos(a),Y-6*sin(a))],c,w)
    poly(im,[(X,Y)]+[(X-16*cos(a+d),Y-16*sin(a+d)) for d in [-.5,.5]],c)
def ring(im,x,y,r,c,w=4):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),outline=c,width=w)
def image_at(im,x,y,pic):
    im.paste(pic,(round(x-pic.width/2),round(y-pic.height/2)),pic if pic.mode=='RGBA' else None)
def scaled(pic,w):
    return pic.resize((w,round(pic.height*w/pic.width)),Image.Resampling.LANCZOS)
source=Path('../v2/index.html').read_text(encoding='utf8')
refs=re.findall('data:image/jpeg;base64,([A-Za-z0-9+/=]+)',source)
assert len(refs)==8
@lru_cache(None)
def original(i):
    return Image.open(io.BytesIO(base64.b64decode(refs[i]))).convert('RGB')
@lru_cache(48)
def crop(i,b,w):
    return scaled(original(i).crop(tuple(2*x for x in b)),w)
@lru_cache(2)
def background(dark):
    y,x=np.mgrid[0:H,0:W]
    z=np.exp(-((x-913)**2+(y-325)**2)/370**2)[:,:,None]
    arr=[9,29,49]+z*[13,37,42] if dark else [240,246,246]-z*[15,6,4]
    im=Image.fromarray(arr.astype('uint8'))
    for j in range(28,605,26):
        for i in range(22,1270,26):
            dot(im,i,j,1,'#26465b' if dark else '#d4e3e5')
    return im
def header(num,name,title):
    im=background(False).copy()
    box(im,(0,0,W,75),night,0)
    for j in range(3):
        y=28+8*j
        poly(im,[(52,y),(67,y-6),(82,y),(67,y+6)],orange if j==0 else mint)
    txt(im,103,36,'3D 列印機原理',26,white)
    line(im,[(308,22),(308,54)],'#426071',2)
    txt(im,337,36,f'{num:02}    {name}',24,mint)
    for j in range(6):
        box(im,(974+44*j,34,1008+44*j,41),[mint,orange,'#395469'][(j+1>num)*2 or int(j+1==num)],3)
    txt(im,54,134,title,45,ink,'Black',limit=1170)
    return im
def panel(im,b,dark=False):
    x,y,X,Y=b
    box(im,(x+1,y+6,X+1,Y+6),'#d6e2e5',23)
    box(im,b,ink if dark else white,23,None if dark else '#d4e3e8')
def target(im,x,y,t,r=28):
    ring(im,x,y,r+int(4*sin(5*t)),white,8)
    ring(im,x,y,r+int(4*sin(5*t)),fire,5)
def part(im,x,y,n,head,desc,on,w=530):
    box(im,(x,y,x+w,y+84),ink if on else white,13,edge)
    dot(im,x+41,y+42,22,orange if on else paper)
    txt(im,x+41,y+41,str(n),23,ink,'Black','c')
    txt(im,x+84,y+41,head,28,white if on else ink,'Bold',limit=155)
    txt(im,x+252,y+42,desc,23,mint if on else muted,'Medium',limit=w-270)
def nozzle(im,x,y,scale=1):
    def shape(points,col):poly(im,[(x+a*scale,y+b*scale) for a,b in points],col)
    def rect(a,b,d,e,col):box(im,(x+a*scale,y+b*scale,x+d*scale,y+e*scale),col,int(3*scale))
    rect(-5,-108,5,-52,orange)
    for h in range(3):rect(-22,-94+h*10,22,-87+h*10,'#99b5c9')
    rect(-32,-63,32,-34,'#c7dce4')
    rect(-18,-34,18,-22,'#bd6f1a')
    shape([(-22,-24),(22,-24),(6,0),(-6,0)],'#ffb029')
    shape([(-13,-24),(-4,-24),(-1,-1),(-5,-1)],'#fff29f')
    shape([(14,-24),(22,-24),(6,0),(1,0)],'#a35114')
    dot(im,x+20*scale,y-49*scale,4*scale,fire)
def deck(im,x,y,w):
    pts=[(x-w,y),(x,y-w*.25),(x+w,y),(x,y+w*.25)]
    poly(im,[(a,b+13) for a,b in pts],'#34546c')
    poly(im,pts,'#52798d')
    for i in range(1,10):
        k=i/10
        for d in [-1,1]:
            line(im,[(x+d*w*k,y-w*.25*(1-k)),(x-d*w*(1-k),y+w*.25*k)],'#7695a6',1)
# A ribbed vase generated as stacked horizontal contours with varying radius.
# Project each contour into a shallow orthographic camera and shade its normals.
def radius(t):return 90+55*np.sin(np.pi*(.15+.99*t))**2-35*np.exp(-((t-.84)/.22)**2)
@lru_cache(1)
def vase_slices():
    out=[]
    theta=np.linspace(-pi,pi,721)
    for k in range(151):
        t=k/150
        r=radius(t)*(1+.064*np.cos(12*theta-15*t))
        x=175+r*np.sin(theta);y=37+.196*r*np.cos(theta)
        bright=np.clip(.45+.26*np.cos(theta+.9)+.32*np.sin(12*theta-15*t-.3),0,1)
        color=np.stack((172+83*bright,48+130*bright,6+42*bright),axis=-1)
        rim=Image.new('RGBA',(1050,228))
        dr=ImageDraw.Draw(rim)
        pts=list(zip(np.rint(x*3).astype(int).tolist(),np.rint(y*3).astype(int).tolist()))
        dr.polygon(pts,fill='#a34211')
        dr.line(pts,fill='#ffb23b',width=8)
        for j in range(170,550):
            rgb=tuple(map(int,color[j]))
            (a,b),(u,v)=pts[j:j+2]
            dr.polygon([(a,b),(u,v),(u,v+10),(a,b+10)],fill=rgb)
            dr.line([(a,b),(u,v)],tuple(min(255,z+27) for z in rgb),width=1)
        out.append(rim)
    return out
@lru_cache(1)
def vase_layers():
    im=Image.new('RGBA',(1050,1170))
    layers=[]
    for k,r in enumerate(vase_slices()):
        im.paste(r,(0,918-k*6),r)
        layers.append(scaled(im,350))
    return layers
def vase_image(n):
    return vase_layers()[n]
def vase(im,x,y,f,t,head=True,shift=False):
    n=int(150*clamp(f))
    pic=vase_image(n)
    if shift:
        image_at(im,x+42,y-343+94,pic.crop((0,0,350,188)))
        image_at(im,x,y-343+289,pic.crop((0,188,350,390)))
    else:image_at(im,x,y-148,pic)
    if head:
        a=t*3.3
        rr=radius(n/150)*(1+.064*cos(12*a-15*n/150))
        nozzle(im,x+rr*sin(a),y-2*n+rr*.196*cos(a)-1,.95)
