#!/usr/bin/env python3
"""Turn a picture made by generate.py into ASCII art: an animated GIF, a still PNG, or live behind your windows on X11."""
import argparse, ctypes as C, glob, math, os, random, re, signal, sys, time
from PIL import Image, ImageChops, ImageDraw, ImageFont
sys.dont_write_bytecode=True
ROOT=os.path.dirname(os.path.realpath(__file__))
GENERATED=os.path.join(ROOT,'generated') # where generate.py puts its pictures
EFFECTS=('auto','wave','rain','shimmer','pulse')
LEVELS=12
WHITE=0 # how far the brightest level fades to white, 0 to 1
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
RAMP=" .,:;-=+*oxO#%@" # sparse to dense; the first is blank
EDGES='|/-\\'
def mask(g,cw,ch):
    k=4; im=Image.new('L',(cw*k,ch*k),0)
    if g!=' ': ImageDraw.Draw(im).text((cw*k/2,ch*k/2),g,fill=255,font=ImageFont.truetype(FONT,int(cw*k*1.6)),anchor='mm')
    return im.resize((cw,ch),Image.LANCZOS)
def text_cells(img,cw):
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
    cols,rows,ch,color,lum,edge=text_cells(img,cw); masks=[mask(g,cw,ch) for g in RAMP+EDGES]; n=len(RAMP)-1
    ink=Image.new('RGB',(cols,rows)); ink.putdata([tuple(int(q*(.35+.65*v)) for q in c) for c,v in zip(color,lum)]); ink=ink.resize((cols*cw,rows*ch),Image.NEAREST); m=Image.new('L',ink.size,0)
    for i,(v,e) in enumerate(zip(lum,edge)):
        g=n+1+e if e>=0 and v>.12 else int(v*n+.5)
        if g: m.paste(masks[g],(i%cols*cw,i//cols*ch))
    out=Image.new('RGB',img.size,bg); box=(0,0)+img.size; out.paste(ink.crop(box),(0,0),m.crop(box)); return out
def fit(img,w,h):
    """Scale and crop a picture to fill w by h."""
    k=max(w/img.width,h/img.height)
    if (img.width,img.height)==(w,h): return img
    cw,ch=min(img.width,w/k),min(img.height,h/k); x,y=(img.width-cw)/2,(img.height-ch)/2
    return img.resize((w,h),Image.LANCZOS,box=(x,y,x+cw,y+ch))
def backdrop(img):
    """A plain color a little darker than the darkest part of the picture."""
    px=sorted(img.resize((64,64),Image.BOX).convert('RGB').getcolors(4096),key=lambda c:sum(c[1])); n=0
    for k,c in px:
        n+=k
        if n>=64: return tuple(int(v*.75*min(1,60/max(*c,1))) for v in c)
def choose_colors(color,lum,n=16):
    """Pick n colors that suit the bright, colorful cells rather than whatever covers the most area. Returns them and each cell's choice."""
    bins={}
    for c,v in zip(color,lum):
        w=.002+v*v*(.1+(max(c)-min(c))/255); b=bins.setdefault((c[0]>>4,c[1]>>4,c[2]>>4),[0,0,0,0]); b[3]+=w
        for k in range(3): b[k]+=c[k]*w
    pts=[(b[0]/b[3],b[1]/b[3],b[2]/b[3]) for b in bins.values()]; ws=[b[3] for b in bins.values()]
    dist=lambda p,q: (p[0]-q[0])**2+(p[1]-q[1])**2+(p[2]-q[2])**2
    pal=[pts[max(range(len(pts)),key=ws.__getitem__)]]; near=[dist(p,pal[0]) for p in pts]
    while len(pal)<min(n,len(pts)): # each next color is the one the palette serves worst
        i=max(range(len(pts)),key=lambda k:near[k]*ws[k]**.5); pal.append(pts[i]); near=[min(d,dist(p,pts[i])) for d,p in zip(near,pts)]
    for _ in range(8): # then settle each one in the middle of the colors it stands for
        acc=[[0,0,0,0] for _ in pal]
        for p,w in zip(pts,ws):
            a=acc[min(range(len(pal)),key=lambda k:dist(p,pal[k]))]; a[3]+=w
            for k in range(3): a[k]+=p[k]*w
        pal=[(a[0]/a[3],a[1]/a[3],a[2]/a[3]) if a[3] else q for a,q in zip(acc,pal)]
    pick={b:min(range(len(pal)),key=lambda k:dist(p,pal[k])) for b,p in zip(bins,pts)}
    return [tuple(round(v) for v in p) for p in pal],[pick[c[0]>>4,c[1]>>4,c[2]>>4] for c in color]
def gif_palette(sc,bg):
    """A palette image for GIF frames, made from every tint the animation can use, so no rare color is lost."""
    tints=[bg]*64
    for c in set(sc.col):
        for l in range(LEVELS):
            q=sc.color(c,l); tints+=[tuple(max(b,int(v*a)) for v,b in zip(q,bg)) for a in(1,.7,.4)]
    im=Image.new('RGB',(len(tints),1)); im.putdata(tints); return im.quantize(256)
class Scene:
    """Works out, for any moment, which tile each cell shows. A tile is (glyph, color, level)."""
    def __init__(s,img,cw,effect,seed):
        s.cols,s.rows,s.ch,color,s.lum,edge=text_cells(img,cw); s.cw=cw; r=random.Random(seed); s.effect=effect
        s.pal,s.col=choose_colors(color,s.lum)
        s.n=len(RAMP); s.masks=[mask(g,cw,s.ch) for g in RAMP+EDGES]; s.edge=edge
        a=r.uniform(0,math.tau); kx,ky=math.cos(a)*.16,math.sin(a)*.27
        cx,cy=s.cols*r.uniform(.3,.7),s.rows*r.uniform(.3,.7); R=range(len(s.lum))
        xy=[(i%s.cols,i//s.cols) for i in R]
        s.ph=[{'wave':lambda x,y:x*kx+y*ky+.9*math.sin(x*.05+y*.06),'pulse':lambda x,y:-.22*math.hypot(x-cx,(y-cy)*1.7),
               'shimmer':lambda x,y:r.uniform(0,math.tau),'rain':lambda x,y:0}[effect](x,y) for x,y in xy]
        s.ph=[int(p/math.tau*256)&255 for p in s.ph]; s.rnd=[r.randrange(1,s.n) for _ in R]
        s.sin=[.5+.5*math.sin(k*math.tau/256) for k in range(256)]
        s.drops=[(r.uniform(4,15),r.uniform(0,999),r.randint(8,24),r.randint(4,26)) for _ in range(s.cols)]
    def tiles(s,t):
        n=s.n-1; L=LEVELS-1; out=[]; add=out.append; cols=s.cols
        if s.effect=='rain':
            heads=[]
            for sp,off,ln,gap in s.drops:
                per=s.rows+ln+gap; heads.append(((t*sp+off)%per,ln))
            tick=int(t*5); lum=s.lum; rnd=s.rnd
            for i in range(len(lum)):
                h,ln=heads[i%cols]; d=h-i//cols; v=lum[i]
                if 0<=d<ln:
                    k=1-d/ln; b=k*(.45+.55*v); add(((1+(rnd[i]+(tick if i%7==tick%7 else tick//7))%n),s.col[i],min(L,int(b*LEVELS)+(d<1)*(LEVELS//6))))
                elif v>.12: add((max(1,int(v*n*.6)),s.col[i],int(v*L*.35)))
                else: add((0,0,0))
            return out
        ph=int(t*.22*256); sn=s.sin
        for p,v,c,e in zip(s.ph,s.lum,s.col,s.edge):
            v*=.35+.65*sn[(p-ph)&255]
            if e>=0 and v>.12: add((n+1+e,c,min(L,int(v*LEVELS)+LEVELS//6)))
            else:
                g=int(v*n+.5); add((g,c,min(L,int(v*LEVELS))) if g else (0,0,0))
        return out
    def color(s,c,l):
        k=l/(LEVELS-1); f=.3+.7*k; w=WHITE*max(0,(k-.58)/.42)**1.6
        return tuple(int(v*f+(255-v*f)*w) for v in s.pal[c])
def tile_image(s,g,c,l):
    im=Image.new('RGB',(s.cw,s.ch)); im.paste(s.color(c,l),(0,0),s.masks[g]); return im
def frame(s,back,t,cache):
    im=Image.new('RGB',(s.cols*s.cw,s.rows*s.ch))
    for i,k in enumerate(s.tiles(t)):
        if k[0]:
            if k not in cache: cache[k]=tile_image(s,*k)
            im.paste(cache[k],(i%s.cols*s.cw,i//s.cols*s.ch))
    return ImageChops.lighter(im.crop((0,0)+back.size),back)
class Screen:
    """A desktop-type X11 window. The window manager keeps it below every normal window, and covers() double-checks that."""
    def __init__(s):
        X=s.X=C.CDLL('libX11.so.6'); s.E=C.CDLL('libXext.so.6'); V,L,I,U,P=C.c_void_p,C.c_ulong,C.c_int,C.c_uint,C.c_char_p
        sig={'XOpenDisplay':(V,[P]),'XDefaultRootWindow':(L,[V]),'XDefaultVisual':(V,[V,I]),'XDefaultDepth':(I,[V,I]),'XDisplayWidth':(I,[V,I]),'XDisplayHeight':(I,[V,I]),
          'XCreateWindow':(L,[V,L,I,I,U,U,U,I,U,V,L,V]),'XCreatePixmap':(L,[V,L,U,U,U]),'XCreateGC':(V,[V,L,L,V]),'XSetFunction':(I,[V,V,I]),'XSetGraphicsExposures':(I,[V,V,I]),
          'XCreateImage':(V,[V,V,U,I,I,V,U,U,I,I]),'XPutImage':(I,[V,L,V,V,I,I,I,I,U,U]),'XCopyArea':(I,[V,L,L,V,I,I,U,U,I,I]),'XSetWindowBackgroundPixmap':(I,[V,L,L]),
          'XMapWindow':(I,[V,L]),'XConfigureWindow':(I,[V,L,U,V]),'XQueryTree':(I,[V,L,V,V,V,V]),'XFree':(I,[V]),'XInternAtom':(L,[V,P,I]),'XStoreName':(I,[V,L,P]),
          'XGetWindowProperty':(I,[V,L,L,C.c_long,C.c_long,I,L,V,V,V,V,V]),'XFlush':(I,[V]),'XSync':(I,[V,I]),'XDestroyWindow':(I,[V,L]),'XCloseDisplay':(I,[V])}
        for n,(r,a) in sig.items(): f=getattr(X,n); f.restype=r; f.argtypes=a
        s.E.XShapeCombineRectangles.argtypes=[V,L,I,I,I,V,I,I,I]
        s.handler=C.CFUNCTYPE(I,V,V)(lambda d,e:0); X.XSetErrorHandler(s.handler)
        s.d=X.XOpenDisplay(None)
        if not s.d: sys.exit('animate.py: no X11 display found (leave out --live to save a GIF)')
        s.root=X.XDefaultRootWindow(s.d); s.w,s.h=X.XDisplayWidth(s.d,0),X.XDisplayHeight(s.d,0); s.depth=X.XDefaultDepth(s.d,0); s.vis=X.XDefaultVisual(s.d,0)
        if s.depth!=24: sys.exit('animate.py: needs a 24-bit X11 display')
    def pixmap(s,im):
        p=s.X.XCreatePixmap(s.d,s.root,im.width,im.height,24); data=C.create_string_buffer(im.convert('RGB').tobytes('raw','BGRX'))
        xi=s.X.XCreateImage(s.d,s.vis,24,2,0,data,im.width,im.height,32,0); g=s.X.XCreateGC(s.d,p,0,None)
        y=0
        while y<im.height: n=min(64,im.height-y); s.X.XPutImage(s.d,p,g,xi,0,y,0,y,im.width,n); y+=n
        s.X.XSync(s.d,0); s.X.XFree(xi); return p
    def atom(s,n): return s.X.XInternAtom(s.d,n,0)
    def longs(s,w,name):
        """A 32-bit property as a list, or [] if it is missing."""
        L=C.c_ulong; t,f,n,b,v=L(),C.c_int(),L(),L(),C.POINTER(L)()
        s.X.XGetWindowProperty(s.d,w,s.atom(name),0,4096,0,0,C.byref(t),C.byref(f),C.byref(n),C.byref(b),C.byref(v))
        o=[v[i] for i in range(n.value)] if v and f.value==32 else []
        if v: s.X.XFree(C.cast(v,C.c_void_p))
        return o
    def put(s,name,typ,vals):
        a=(C.c_long*len(vals))(*vals); s.X.XChangeProperty(s.d,s.win,s.atom(name),s.atom(typ),32,0,C.cast(a,C.c_void_p),len(vals))
    def covers(s):
        """Why this window might be over another one, or None if the window manager has it safely at the bottom."""
        st=s.longs(s.root,b'_NET_CLIENT_LIST_STACKING')
        if s.win not in st: return 'the window manager is not managing it'
        desk=s.atom(b'_NET_WM_WINDOW_TYPE_DESKTOP')
        for w in st[:st.index(s.win)]:
            if desk not in s.longs(w,b'_NET_WM_WINDOW_TYPE'): return 'it is above a normal window'
    def open(s,back):
        X=s.X; X.XChangeProperty.argtypes=[C.c_void_p,C.c_ulong,C.c_ulong,C.c_ulong,C.c_int,C.c_int,C.c_void_p,C.c_int]
        if not s.longs(s.root,b'_NET_SUPPORTING_WM_CHECK'): sys.exit('animate.py: no compatible window manager is running')
        s.back=s.pixmap(back); attrs=(C.c_byte*112)()
        s.win=X.XCreateWindow(s.d,s.root,0,0,s.w,s.h,0,24,1,s.vis,0,attrs); X.XStoreName(s.d,s.win,b'geometric-wallpapers')
        s.put(b'_NET_WM_WINDOW_TYPE',b'ATOM',[s.atom(b'_NET_WM_WINDOW_TYPE_DESKTOP')])
        s.put(b'_NET_WM_STATE',b'ATOM',[s.atom(n) for n in(b'_NET_WM_STATE_BELOW',b'_NET_WM_STATE_STICKY',b'_NET_WM_STATE_SKIP_TASKBAR',b'_NET_WM_STATE_SKIP_PAGER')])
        s.put(b'WM_HINTS',b'WM_HINTS',[1,0]+[0]*7); s.put(b'WM_NORMAL_HINTS',b'WM_SIZE_HINTS',[15,0,0,s.w,s.h]+[0]*13)
        s.put(b'_NET_WM_DESKTOP',b'CARDINAL',[0xffffffff])
        s.E.XShapeCombineRectangles(s.d,s.win,2,0,0,None,0,0,0) # no input area, so clicks pass through
        X.XSetWindowBackgroundPixmap(s.d,s.win,s.back); s.gc=X.XCreateGC(s.d,s.win,0,None); X.XSetGraphicsExposures(s.d,s.gc,0)
        X.XMapWindow(s.d,s.win); X.XSync(s.d,0); end=time.monotonic()+1.5
        while s.covers() and time.monotonic()<end: time.sleep(.02)
        s.guard()
    def size(s):
        r=C.c_ulong(); x,y=C.c_int(),C.c_int(); w,h,b,d=(C.c_uint() for _ in range(4)); s.X.XGetGeometry.argtypes=[C.c_void_p,C.c_ulong]+[C.c_void_p]*7
        s.X.XGetGeometry(s.d,s.root,*(C.byref(q) for q in(r,x,y,w,h,b,d))); return w.value,h.value
    def guard(s):
        if s.size()!=(s.w,s.h): s.close(); print('screen size changed',flush=True); sys.exit(3)
        why=s.covers()
        if why: s.close(); sys.exit(f'animate.py: closed itself because {why}')
    def shm(s):
        """A screen-sized shared-memory canvas as a PIL image whose channels are already in X order. None if unavailable."""
        V,I,U,L=C.c_void_p,C.c_int,C.c_uint,C.c_ulong
        class Info(C.Structure): _fields_=[('seg',L),('id',I),('addr',V),('ro',I)]
        class XI(C.Structure): _fields_=[('w',I),('h',I),('xo',I),('fmt',I),('data',V)]
        lib=C.CDLL(None); lib.shmat.restype=V; lib.shmat.argtypes=[I,V,I]; lib.shmget.argtypes=[I,C.c_size_t,I]; lib.shmctl.argtypes=[I,I,V]; E=s.E
        E.XShmQueryExtension.argtypes=[V]; E.XShmCreateImage.restype=V; E.XShmCreateImage.argtypes=[V,V,U,I,V,V,U,U]; E.XShmAttach.argtypes=[V,V]
        E.XShmPutImage.argtypes=[V,L,V,V,I,I,I,I,U,U,I]
        if not E.XShmQueryExtension(s.d): return None
        n=s.w*s.h*4; s.info=Info(); s.info.id=lib.shmget(0,n,0o1600)
        if s.info.id<0: return None
        s.info.addr=lib.shmat(s.info.id,None,0); s.xi=E.XShmCreateImage(s.d,s.vis,24,2,None,C.byref(s.info),s.w,s.h)
        C.cast(s.xi,C.POINTER(XI))[0].data=s.info.addr; E.XShmAttach(s.d,C.byref(s.info)); s.X.XSync(s.d,0); lib.shmctl(s.info.id,0,None)
        s.mem=(C.c_char*n).from_address(s.info.addr); im=Image.frombuffer('RGBX',(s.w,s.h),s.mem,'raw','RGBX',0,1)
        im.im.paste((1,2,3,4),(0,0,1,1))
        return im if s.mem[0:3]==b'\x01\x02\x03' else None # confirm the image really writes to the shared memory
    def close(s):
        if getattr(s,'win',0): s.X.XDestroyWindow(s.d,s.win)
        s.X.XCloseDisplay(s.d)
def live(scr,sc,back,fps,seconds):
    """One draw request per frame, so a busy X server does not slow it down."""
    im=scr.shm()
    if im is None: sys.exit('animate.py: live mode needs the X11 shared memory extension on a local display (leave out --live to save a GIF)')
    bg=back.getpixel((0,0)); cw,ch=sc.cw,sc.ch; cache={}; px=im.im
    def tile(k):
        t=Image.new('RGB',(cw,ch),bg)
        if k[0]: t.paste(sc.color(k[1],k[2]),(0,0),sc.masks[k[0]])
        r,g,b=t.split(); return Image.merge('RGBX',(b,g,r,Image.new('L',t.size,255)))
    px.paste((bg[2],bg[1],bg[0],255),(0,0,scr.w,scr.h)); scr.open(back)
    pos=[(i%sc.cols*cw,i//sc.cols*ch) for i in range(len(sc.lum))]; old=[(0,0,0)]*len(pos)
    stop=[False]; [signal.signal(q,lambda *a:stop.__setitem__(0,True)) for q in(signal.SIGINT,signal.SIGTERM,signal.SIGHUP)]
    t0=time.monotonic(); n=drawn=check=0; due=0; cpu0=time.process_time()
    while not stop[0]:
        now=time.monotonic()-t0
        if seconds and now>=seconds: break
        new=sc.tiles(now); lo,hi=scr.h,0
        for k,o,p in zip(new,old,pos):
            if k!=o:
                t=cache.get(k)
                if t is None: t=cache[k]=tile(k)
                x,y=p; x1,y1=min(x+cw,scr.w),min(y+ch,scr.h); drawn+=1
                if x1-x==cw and y1-y==ch: px.paste(t.im,(x,y,x1,y1))
                else: px.paste(t.crop((0,0,x1-x,y1-y)).im,(x,y,x1,y1))
                if y<lo: lo=y
                if y1>hi: hi=y1
        old=new; n+=1
        if hi>lo: scr.E.XShmPutImage(scr.d,scr.win,scr.gc,scr.xi,0,lo,0,lo,scr.w,hi-lo,0)
        scr.X.XSync(scr.d,0)
        if now-check>.5: scr.guard(); check=now
        due=max(due+1/fps,time.monotonic()-t0-.5/fps); time.sleep(max(.005,due-(time.monotonic()-t0)))
    el=max(.001,time.monotonic()-t0); print(f'{n/el:.1f} fps, {100*(time.process_time()-cpu0)/el:.0f}% of one CPU core, {drawn/max(1,n):.0f} of {len(pos)} cells per frame'); scr.close()
def num(lo,hi,kind):
    def f(v):
        try: n=kind(v)
        except ValueError: n=None
        if n is None or not lo<=n<=hi: raise argparse.ArgumentTypeError(f'must be from {lo} to {hi}')
        return n
    return f
def size_arg(v):
    m=re.fullmatch(r'(\d+)[xX](\d+)',v)
    if not m or not all(64<=int(n)<=16384 for n in m.groups()): raise argparse.ArgumentTypeError('use WIDTHxHEIGHT, such as 960x540, from 64 to 16384 per side')
    return int(m[1]),int(m[2])
def main():
    global WHITE
    a=argparse.ArgumentParser(usage='animate.py [PICTURE] [options]',description='Turn a picture made by generate.py into ASCII art. Saves an animated GIF, or a still PNG with --ascii, in the project folder named generated.',
        epilog='Make the picture first, such as: generate.py -p linux-triangles --seed 42. Live mode runs until you press Ctrl+C. It hides desktop icons, and closes itself if it is ever above a normal window.',allow_abbrev=False)
    a.add_argument('picture',nargs='?',metavar='PICTURE',help='the picture to use (default: the newest one in that folder)')
    a.add_argument('--ascii',action='store_true',help='save a still PNG made of text characters, instead of a GIF')
    a.add_argument('--effect',choices=EFFECTS,help='how it moves; auto uses rain for digital-rain pictures and wave for the rest')
    a.add_argument('--cell',type=num(6,64,int),metavar='N',help='character cell width in pixels; the font is about 1.6 times this (default: 7 for a GIF, 10 for a still or live)')
    a.add_argument('--white',type=num(0,1,float),metavar='N',help='fade the highlights to white, 0 (off, the default) to 1')
    a.add_argument('--fps',type=num(1,60,float),metavar='N',help='frames per second (default: 10)'); a.add_argument('--seconds',type=num(1,86400,float),metavar='N',help='how long it lasts (default: 4 for a GIF, until Ctrl+C when live)')
    a.add_argument('-s','--size',type=size_arg,metavar='WxH',help='output size (default: the same as the picture for a still; 1280 wide, in its shape, for a GIF)')
    a.add_argument('-o','--out',metavar='DIR',help='output folder (default: the project folder named generated)'); a.add_argument('-f','--force',action='store_true',help='overwrite an existing file')
    a.add_argument('--live',action='store_true',help='run it on the desktop behind your windows instead of saving a GIF')
    v=a.parse_args()
    if v.ascii and (v.live or any(x is not None for x in(v.effect,v.white,v.fps,v.seconds))): a.error('--ascii makes a still, so it cannot be combined with --live, --effect, --white, --fps or --seconds')
    chosen=v.effect not in(None,'auto'); v.fps=v.fps or 10; WHITE=v.white or 0
    if not os.path.exists(FONT): a.error(f'missing font {FONT} (install DejaVu Sans Mono)')
    if v.live and (v.size or v.out or v.force): a.error('--size, --out and --force are for saved files, not --live')
    if not(v.live or v.ascii) and (v.seconds or 4)*v.fps>600: a.error('a GIF can have at most 600 frames')
    if not v.picture:
        new=[p for p in glob.glob(os.path.join(glob.escape(GENERATED),'*.png')) if not p.endswith('-ascii.png')]
        if not new: a.error(f'no pictures in {GENERATED} yet; make one with generate.py first, or name a picture')
        v.picture=max(new,key=os.path.getmtime); print(f'picture: {v.picture}',flush=True)
    try: img=Image.open(v.picture).convert('RGB')
    except (OSError,Image.DecompressionBombError) as e: a.error(f'cannot open {v.picture}: {e}')
    name=os.path.splitext(os.path.basename(v.picture))[0]
    if name.endswith('-ascii'): a.error('that picture is already made of characters; use the original one')
    eff=v.effect if chosen else ('rain' if 'digital-rain' in name else 'wave')
    if not v.live:
        k=1280/img.width; w,h=v.size or (img.size if v.ascii else (1280,max(64,min(4096,round(img.height*k))))); p=os.path.join(os.path.expanduser(v.out) if v.out else GENERATED,f'{name}-ascii.png' if v.ascii else f'{name}-animated'+(f'-{eff}' if chosen else '')+'.gif')
        if not v.ascii and max(w,h)>4096: a.error('a GIF can be at most 4096 per side')
        if os.path.exists(p) and not v.force: a.error(f'{p} already exists (use --force to overwrite)')
    scr=Screen() if v.live else None
    if scr: w,h=scr.w,scr.h
    img=fit(img,w,h); bg=backdrop(img)
    if v.ascii: os.makedirs(os.path.dirname(p) or '.',exist_ok=True); still(img,bg,v.cell or 10).save(p); print(p); return
    sc=Scene(img,v.cell or (10 if scr else 7),eff,7); back=Image.new('RGB',img.size,bg)
    if scr: live(scr,sc,back,v.fps,v.seconds); return
    cache={}; fr=[frame(sc,back,k/v.fps,cache) for k in range(max(2,round((v.seconds or 4)*v.fps)))]
    pal=gif_palette(sc,bg); fr=[f.quantize(palette=pal,dither=0) for f in fr]; os.makedirs(os.path.dirname(p) or '.',exist_ok=True)
    fr[0].save(p,save_all=True,append_images=fr[1:],duration=round(1000/v.fps),loop=0); print(p)
if __name__=='__main__': main()
