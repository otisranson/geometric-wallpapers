"""Turn an image into a grid of characters. Used by generate.py --ascii and by xfce/animate.py."""
import math
from PIL import Image, ImageDraw, ImageFont
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
RAMP=" .,:;-=+*oxO#%@" # sparse to dense; the first is blank
EDGES='|/-\\'
def mask(g,cw,ch):
    k=4; im=Image.new('L',(cw*k,ch*k),0)
    if g!=' ': ImageDraw.Draw(im).text((cw*k/2,ch*k/2),g,fill=255,font=ImageFont.truetype(FONT,int(cw*k*1.6)),anchor='mm')
    return im.resize((cw,ch),Image.LANCZOS)
def cells(img,cw):
    """Return cols, rows, per-cell colors, brightness (0-1) and edge direction (-1 for none)."""
    ch=round(cw*1.7); cols,rows=-(-img.width//cw),-(-img.height//ch)
    sm=img.convert('RGB').resize((cols,rows),Image.BOX); px=list(sm.getdata()) if not hasattr(sm,'get_flattened_data') else list(sm.get_flattened_data())
    raw=[.3*r+.59*g+.11*b for r,g,b in px]; o=sorted(raw); lo,hi=o[len(o)//50],o[min(len(o)-1,int(len(o)*.985))]
    lum=[max(0,min(1,(v-lo)/max(6,hi-lo)))**.8 for v in raw]
    edge=[-1]*len(px)
    for y in range(1,rows-1):
        for x in range(1,cols-1):
            i=y*cols+x; a,b,c=lum[i-cols-1:i-cols+2]; d,_,f=lum[i-1:i+2]; g,h,j=lum[i+cols-1:i+cols+2]
            gx,gy=c+2*f+j-a-2*d-g,(g+2*h+j-a-2*b-c)/1.7
            if math.hypot(gx,gy)>1.5: edge[i]=int((math.atan2(gy,gx)+math.pi/8)%math.pi/(math.pi/4))%4
    # a vertical edge has a sideways gradient, so direction 0 is "|"; order matches EDGES
    # lift dim colors so glyphs stay readable on the dark background
    out=[]
    for r,g,b in px:
        m=max(r,g,b,1); f=max(1,190/m) if m<190 else 1; f=min(f,6); out.append((min(255,int(r*f)),min(255,int(g*f)),min(255,int(b*f))))
    return cols,rows,ch,out,lum,edge
def still(img,bg,cw=10):
    """Draw an image as characters on a plain dark background."""
    cols,rows,ch,color,lum,edge=cells(img,cw); masks=[mask(g,cw,ch) for g in RAMP+EDGES]; n=len(RAMP)-1
    ink=Image.new('RGB',(cols,rows)); ink.putdata([tuple(int(q*(.35+.65*v)) for q in c) for c,v in zip(color,lum)]); ink=ink.resize((cols*cw,rows*ch),Image.NEAREST); m=Image.new('L',ink.size,0)
    for i,(v,e) in enumerate(zip(lum,edge)):
        g=n+1+e if e>=0 and v>.12 else int(v*n+.5)
        if g: m.paste(masks[g],(i%cols*cw,i//cols*ch))
    out=Image.new('RGB',img.size,bg); box=(0,0)+img.size; out.paste(ink.crop(box),(0,0),m.crop(box)); return out
