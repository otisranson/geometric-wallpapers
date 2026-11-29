#!/usr/bin/env python3
"""Animate a procedural wallpaper as ASCII art: live behind your windows on X11, or as a GIF."""
import argparse, ctypes as C, math, os, random, signal, sys, time
from PIL import Image, ImageChops, ImageDraw, ImageFont
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.realpath(__file__)),'..','backgrounds'))
import generate as gen
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
RAMP=" .,:;-=+*oxO#%@" # sparse to dense; the first is blank
EDGES='|/-\\'
EFFECTS=('auto','wave','rain','shimmer','pulse')
LEVELS=12
WHITE=0 # how far the brightest level fades to white, 0 to 1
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
def render(name,w,h,scale,seed,colors,wild):
    """Draw one pattern with the generator and return it as an image, plus the dark background color."""
    import gi
    gi.require_version("GdkPixbuf","2.0")
    from gi.repository import GdkPixbuf
    gen.W,gen.H=(w/scale,h/scale) if scale!=1 else (w,h); gen.SEED,gen.COLORS,gen.WILD,gen.ANGLE=seed,colors,None,None
    _,bg,f=next(p for p in gen.PATTERNS if p[0]==name)
    if wild: gen.WILD=random.Random(f'{name}:{seed}'); gen.ANGLE=gen.WILD.uniform(0,2*math.pi)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {gen.W} {gen.H}"><rect width="{gen.W}" height="{gen.H}" fill="{bg}"/>{"".join(f())}</svg>'
    l=GdkPixbuf.PixbufLoader.new_with_type('svg'); l.write(svg.encode()); l.close(); pb=l.get_pixbuf(); m='RGBA' if pb.get_has_alpha() else 'RGB'
    img=Image.frombytes(m,(pb.get_width(),pb.get_height()),pb.get_pixels(),'raw',m,pb.get_rowstride()).convert('RGB')
    return img,(gen.mix('#000000',colors[len(colors)//2],.1) if colors else gen.mix('#000000',bg,.75))
class Scene:
    """Works out, for any moment, which tile each cell shows. A tile is (glyph, color, level)."""
    def __init__(s,img,cw,effect,seed):
        s.cols,s.rows,s.ch,color,s.lum,edge=cells(img,cw); s.cw=cw; r=random.Random(seed); s.effect=effect
        strip=Image.new('RGB',(s.cols,s.rows)); strip.putdata(color); q=strip.quantize(16); pal=(q.getpalette()+[0]*48)[:48]
        s.pal=[tuple(pal[i*3:i*3+3]) for i in range(16)]; s.col=list(q.tobytes())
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
        if not s.d: sys.exit('animate.py: no X11 display found (try --gif instead)')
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
    if im is None: sys.exit('animate.py: live mode needs the X11 shared memory extension on a local display (try --gif instead)')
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
def main():
    global WHITE
    a=argparse.ArgumentParser(description='Animate a procedural wallpaper as ASCII art, live behind your windows on X11, or save it as a GIF.',
        epilog='Live mode runs until you press Ctrl+C. It hides desktop icons, and closes itself if it is ever above a normal window.',allow_abbrev=False)
    a.add_argument('-p','--pattern',choices=gen.NAMES,default='ubuntu-triangles'); a.add_argument('--effect',choices=EFFECTS,default='auto',help='auto uses rain for digital-rain and wave for the rest')
    a.add_argument('--cell',type=num(6,64,int),default=10,help='character cell width in pixels; the font is about 1.6 times this (default: 10)')
    a.add_argument('--white',type=num(0,1,float),default=0,metavar='N',help='fade the highlights to white, 0 (off, the default) to 1')
    a.add_argument('--colors',type=gen.colors_arg,metavar='LIST',help="hex colors, such as '#e0559a,#8e4585'")
    g=a.add_mutually_exclusive_group(); g.add_argument('--seed',type=int,metavar='N',help='whole number, such as 42, that picks which variation of the pattern to animate, and how its characters move. Nearby numbers are unrelated; add --wild to change the layout too. Without --seed, --random or --wild, draws the standard version. Reuse a seed with the same options to get the same animation again. Cannot be combined with --random'); g.add_argument('-r','--random',action='store_true',help='pick a new seed and print it')
    a.add_argument('-w','--wild',action='store_true',help='randomize the layout too'); a.add_argument('--scale',type=gen.scale_arg,default=1,help='shape size multiplier')
    a.add_argument('--fps',type=num(1,60,float),default=10); a.add_argument('--seconds',type=num(1,86400,float),help='stop after this long (GIF default: 4)')
    a.add_argument('--gif',metavar='FILE',help='save a GIF instead of running live'); a.add_argument('-s','--size',type=gen.size_arg,help='GIF size (default: 960x540)'); a.add_argument('-f','--force',action='store_true',help='overwrite the GIF')
    v=a.parse_args(); WHITE=v.white
    if not os.path.exists(FONT): a.error(f'missing font {FONT} (install DejaVu Sans Mono)')
    if v.random or (v.wild and v.seed is None): v.seed=random.SystemRandom().randrange(10**9); print(f'seed: {v.seed}',flush=True)
    if v.gif and os.path.exists(v.gif) and not v.force: a.error(f'{v.gif} already exists (use --force to overwrite)')
    if v.size and not v.gif: a.error('--size only applies to --gif')
    if v.gif and (v.seconds or 4)*v.fps>600: a.error('a GIF can have at most 600 frames')
    scr=None if v.gif else Screen(); w,h=(v.size or (960,540)) if v.gif else (scr.w,scr.h)
    img,bg=render(v.pattern,w,h,v.scale,v.seed,v.colors,v.wild); eff=v.effect if v.effect!='auto' else ('rain' if v.pattern=='digital-rain' else 'wave')
    sc=Scene(img,v.cell,eff,v.seed or 0); back=Image.new('RGB',img.size,bg)
    if not v.gif: live(scr,sc,back,v.fps,v.seconds); return
    cache={}; fr=[frame(sc,back,k/v.fps,cache) for k in range(max(2,round((v.seconds or 4)*v.fps)))]
    pal=fr[0].quantize(128); fr=[f.quantize(palette=pal,dither=0) for f in fr]
    fr[0].save(v.gif,save_all=True,append_images=fr[1:],duration=round(1000/v.fps),loop=0); print(v.gif)
if __name__=='__main__': main()
