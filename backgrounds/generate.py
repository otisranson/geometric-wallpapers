#!/usr/bin/env python3
"""Procedurally generate geometric wallpapers. Run with --help for options."""
import argparse, math, os, random, re, sys
W,H=2508,1174          # drawing canvas; main() resets it to size / scale
SEED=None; COLORS=None # overrides from --seed and --colors
def seed(default): random.seed(default if SEED is None else SEED)
WILD=None              # separate random stream for --wild, so plain seeds never change
ANGLE=None             # color gradient direction, set by --wild
def vary(default,lo,hi): return default if WILD is None else WILD.uniform(lo,hi)
def cols(*default): return COLORS or list(default)
def mix(a,b,t):
    t=max(0,min(1,t)); p=lambda c:[int(c[i:i+2],16) for i in(1,3,5)]
    return '#%02x%02x%02x'%tuple(round(x+(y-x)*t) for x,y in zip(p(a),p(b)))
def ramp(stops,t):
    if len(stops)==1: return stops[0]
    t=max(0,min(.9999,t))*(len(stops)-1); i=int(t); return mix(stops[i],stops[i+1],t-i)
def grad(x,y,stops):
    if ANGLE is not None:
        c,n=math.cos(ANGLE),math.sin(ANGLE); return ramp(stops,((x/W-.5)*c+(y/H-.5)*n)/(abs(c)+abs(n))+.5)
    return ramp(stops,x/W*.7+y/H*.3)
def poly(pts,fill='none',st='none',w=1,op=1):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{w}" opacity="{op:.2f}" stroke-linejoin="round"/>'
def line(pts,st,w,op=1):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="{st}" stroke-width="{w}" opacity="{op:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'
def lowpoly(stops,n):
    seed(n); stops=cols(*stops); s=vary(150,70,290); jit=vary(55/150,.12,.48)*s if WILD else 55; con=vary(.11,.05,.26); g={}
    for j in range(-1,int(H//s)+3):
        for i in range(-1,int(W//s)+3): g[i,j]=(i*s+random.uniform(-jit,jit),j*s+random.uniform(-jit,jit))
    o=[]
    for (i,j) in list(g):
        if (i+1,j+1) not in g: continue
        a,b,c,d=g[i,j],g[i+1,j],g[i,j+1],g[i+1,j+1]
        for t in ([(a,b,c),(b,d,c)] if random.random()<.5 else [(a,b,d),(a,d,c)]):
            x=sum(p[0] for p in t)/3;y=sum(p[1] for p in t)/3
            c_=mix(grad(x,y,stops),random.choice(['#000000','#ffffff']),random.uniform(0,con)); o.append(poly(t,c_,c_,1))
    return o
def cubes():
    seed(4); r=vary(74,34,135); fx,fy,lot=vary(.72,.1,.9),vary(.5,.1,.9),vary(.09,.04,.28); o=[]; dx=r*math.sqrt(3)
    for j in range(-1,int(H/(1.5*r))+2):
        for i in range(-1,int(W/dx)+2):
            x=i*dx+(j%2)*dx/2;y=j*1.5*r; P=[(x+r*math.sin(k*math.pi/3),y-r*math.cos(k*math.pi/3)) for k in range(6)]; C=(x,y)
            f=max(0,1-math.hypot(x-W*fx,y-H*fy)/1500); h=random.random()
            base=grad(x,y,['#11131c','#16182a','#1c1a35']); acc=random.choice(cols('#8b5cf6','#22d3ee','#ec4899'))
            lit=.75 if h<lot*f*2 else .06*h
            b=mix(base,acc,lit)
            for q,(n,t) in zip([(P[5],P[0],P[1],C),(P[1],P[2],P[3],C),(P[3],P[4],P[5],C)],[('#ffffff',.09),('#000000',.22),('#000000',.42)]): o.append(poly(q,mix(b,n,t),'#0b0d14',1.5))
    return o
def hexes():
    seed(9); r=vary(52,22,105); gap=vary(5/52,.03,.2)*r if WILD else 5; per,amp,cut,gain,pw=vary(170,80,420),vary(.25,.05,.45),vary(.35,.1,.5),vary(1.4,1,2.2),vary(3,1.2,4); side=WILD.randrange(4) if WILD else 0; o=[]; dx=r*math.sqrt(3)
    for j in range(-1,int(H/(1.5*r))+2):
        for i in range(-1,int(W/dx)+2):
            x=i*dx+(j%2)*dx/2;y=j*1.5*r; P=[(x+(r-gap)*math.sin(k*math.pi/3),y-(r-gap)*math.cos(k*math.pi/3)) for k in range(6)]
            f=max(0,min(1,((x/W,1-x/W,y/H,1-y/H)[side]+amp*math.sin((y if side<2 else x)/per)-cut)*gain)); c=grad(x,y,cols('#0e7490','#14b8a6','#a3e635')); h=random.random()
            o.append(poly(P,mix('#0c1218',c,f*(.08+.55*h**pw)),mix('#16202a',c,f*.55),1.6))
    return o
def circuit():
    seed(21); g=vary(34,20,66); turn,hotp,far=vary(.16,.03,.42),vary(.13,.06,.4),int(vary(26,10,48)); lw=g/34 if WILD else 1; used=set(); o=[]; D=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]; nx,ny=int(W//g)+1,int(H//g)+1
    for _ in range(round(1500*W*H/(2508*1174)*(34/g)**2)):
        x,y=random.randrange(nx),random.randrange(ny)
        if (x,y) in used: continue
        d=random.choice([0,0,4,2,6]); path=[(x,y)]; mid=set()
        for k in range(random.randint(5,far)):
            if random.random()<turn: d=(d+random.choice([-1,1]))%8
            n=(path[-1][0]+D[d][0],path[-1][1]+D[d][1]); a=path[-1]; m=(a[0]+n[0],a[1]+n[1],'m')
            if n in used or n in path or m in used or not(0<=n[0]<nx and 0<=n[1]<ny): break
            path.append(n); mid.add(m)
        if len(path)<4: continue
        used|=set(path)|mid; pts=[(a*g+8,b*g+8) for a,b in path]; hot=random.random()<hotp
        c=random.choice(cols('#39ff88','#22d3ee')) if hot else '#1f4a41'; op=.95 if hot else .75
        if hot: o.append(line(pts,c,10*lw,.12))
        o.append(line(pts,c,2.6*lw,op))
        for p in (pts[0],pts[-1]): o.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="{6*lw:g}" fill="#08110f" stroke="{c}" stroke-width="{2.6*lw:g}"/>')
    return o
def waves():
    o=[]; sp,step=vary(88,42,165),vary(66,30,150); n=int(H/sp)+3 if WILD else max(13,int((H-110)/88)+1); zig,amp,freq,shift,phase=34,60,.16,.5,0
    if SEED is not None: # no randomness by default, so vary the ridges only when a seed is given
        seed(0); zig,amp,freq=random.uniform(18,52),random.uniform(25,95),random.uniform(.07,.28)
        if WILD: zig,amp,freq=vary(0,8,90),vary(0,20,170),vary(0,.05,.5)*step/66
        shift,phase=random.choice([-1,1])*random.uniform(.2,.9),random.uniform(0,2*math.pi)
    for k in range(n):
        b=110+k*sp; pts=[(-10,H+10)]
        for i in range(0,int(W//step)+3): pts.append((i*step, b+(zig if i%2 else -zig)+amp*math.sin(i*freq+k*shift+phase)))
        pts.append((W+(2*step if WILD else 80),H+10)); o.append(poly(pts,ramp(COLORS,k/(n-1)) if COLORS else mix(mix('#2e3440','#5e81ac',.1+k*13/n*.05),'#88c0d0',k*13/n*.012)))
    return o
def truchet():
    seed(33); s=vary(88,44,190); lean,fat=vary(.5,.15,.85),vary(1,.5,1.9)*s/88 if WILD else 1; rings=WILD.choice([(.25,.5,.75),(.5,),(.25,.5)]) if WILD else (.25,.5,.75); o=[]
    for j in range(int(H//s)+1):
        for i in range(int(W//s)+1):
            x,y=i*s,j*s; c=grad(x,y,cols('#83a598','#fabd2f','#fe8019','#fb4934')); a=random.random()<lean
            for k in rings:
                r=s*k
                for cx,cy,sx,sy in ([(x,y,1,1),(x+s,y+s,-1,-1)] if a else [(x+s,y,-1,1),(x,y+s,1,-1)]):
                    if k==.75 and (cx,cy)!=(x,y) and (cx,cy)!=(x+s,y): continue
                    o.append(f'<path d="M{cx+sx*r},{cy} A{r},{r} 0 0 {1 if sx*sy>0 else 0} {cx},{cy+sy*r}" fill="none" stroke="{c}" stroke-width="{(7 if k==.5 else 3)*fat:g}" opacity="{.8 if k==.5 else .33}"/>')
    return o
def tri():
    seed(7); s=vary(92,36,210); h=s*.866; slope,off,tight,pw,gap=vary(.45,-1.6,1.6),vary(0,-.3,.3),vary(2.3,1.1,4.2),vary(1,.6,3),vary(3,.5,.07*s); flat=WILD is not None and WILD.random()<.35; o=[]
    for j in range(int(H/h)+2):
        for i in range(-1,int(W/s*2)+3):
            up=(i+j)%2==0;x=i*s/2;y=j*h; p=[(x,y+h),(x+s/2,y),(x+s,y+h)] if up else [(x,y),(x+s,y),(x+s/2,y+h)]
            d=abs((y/H-.5 if flat else x/W-.5)-(x/W-.5 if flat else y/H-.5)*slope-off) if WILD else abs(x/W-y/H*.45-.28); f=max(0,1-d*2.3); c=grad(x,y,cols('#e95420','#c2185b','#77216f','#5e2750')); r=random.random()
            o.append(poly(p,mix('#1a0f19',c,f*(.2+.8*(r**pw if WILD else r))),'#1a0f19',gap))
    return o

def rain():
    global W,H
    w,h=W,H; z=vary(1,.55,2.3); W,H=W/z,H/z
    try: o=rain_columns()
    finally: W,H=w,h
    return o if z==1 else [f'<g transform="scale({z:.4f})">']+o+['</g>']
def rain_columns():
    # Falling columns of made-up glyphs: random strokes on a 3x4 grid, so no font is needed.
    seed(17); cw,ch=24 if WILD is None else 24*vary(1,.9,1.7),30; longest,space,fade,dim=int(vary(26,12,48)),int(vary(14,5,36)),vary(1.5,.7,3),vary(1,.6,2.4); o=[]; glyphs=[]
    for _ in range(64):
        n=[(random.randrange(3),random.randrange(4))]
        while len(n)<random.choice([3,4,4,5]):
            x,y=n[-1]; c=[(a,b) for a in range(3) for b in range(4) if (a,b)!=(x,y) and abs(a-x)<=1 and abs(b-y)<=2 and (a,b) not in n]
            if not c: break
            n.append(random.choice(c))
        dot=(random.randrange(3),random.randrange(4)) if random.random()<.35 else None
        glyphs.append((n,dot))
    def glyph(x,y,c,w,op):
        n,dot=random.choice(glyphs); P=lambda q:(x+5+q[0]*7,y+5+q[1]*6.6)
        o.append(line([P(q) for q in n],c,w,op))
        if dot: a,b=P(dot); o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="1.8" fill="{c}" opacity="{op:.2f}"/>')
        return [P(q) for q in n]
    rows=int(H//ch)+1
    base=mix('#000000',COLORS[len(COLORS)//2],.13) if COLORS else '#020806' # tint the background to match
    if COLORS: o.append(f'<rect width="{W}" height="{H}" fill="{base}"/>')
    for i in range(int(W//cw)+1):
        depth=random.choice([.3,.5,.75,1])**dim if WILD else random.choice([.3,.5,.75,1]); y=random.randint(-12,8); taken=set()
        while y<rows+10:
            length=random.randint(8,longest); tip=y+length
            for j in range(length):
                r=y+j
                if not 0<=r<rows or r in taken: continue
                taken.add(r); x,py=i*cw,r*ch; c=grad(x,py,cols('#00d95f','#19ff7d')); f=((j+1)/length)**fade
                if r==tip-1 and depth>.45:
                    pts=glyph(x,py,mix(c,'#ffffff',.78),2.4,depth)
                    for w,op in ((14,.10),(7,.18)): o.append(line(pts,c,w,op*depth))
                else: glyph(x,py,mix(base,c,(.08+.82*f)*depth),2.1,1)
            y=tip+random.randint(3,space)
    return o
PATTERNS=[('lowpoly-neon','#0a0614',lambda:lowpoly(['#0a0614','#1d1145','#5b1a7a','#b3246f','#1b6f9c'],2)),
('iso-cubes','#0b0d14',cubes),('hex-grid','#0a0f14',hexes),('circuit','#08110f',circuit),
('nord-peaks','#2e3440',waves),('gruvbox-truchet','#1d2021',truchet),('ubuntu-triangles','#1a0f19',tri),
('lowpoly-slate','#10151c',lambda:lowpoly(['#0f141b','#16222e','#1f3a4d','#24606b'],11)),
('digital-rain','#020806',rain)]
NAMES=[p[0] for p in PATTERNS]
def size_arg(v):
    m=re.fullmatch(r'(\d{1,5})[xX](\d{1,5})',v)
    if not m: raise argparse.ArgumentTypeError('use WIDTHxHEIGHT, such as 3840x2160')
    w,h=int(m[1]),int(m[2])
    if not (64<=w<=16384 and 64<=h<=16384): raise argparse.ArgumentTypeError('each side must be 64 to 16384')
    return w,h
def scale_arg(v):
    try: f=float(v)
    except ValueError: f=0
    if not .25<=f<=20: raise argparse.ArgumentTypeError('must be a number from 0.25 to 20')
    return f
def colors_arg(v):
    c=[x.strip() for x in v.split(',')]
    if not all(re.fullmatch(r'#[0-9a-fA-F]{6}',x) for x in c): raise argparse.ArgumentTypeError("use hex colors, such as '#0f2027,#2c5364' (keep the quotes)")
    return c
def main():
    global W,H,SEED,COLORS,WILD,ANGLE
    a=argparse.ArgumentParser(description='Procedurally generate geometric wallpapers.',epilog='With no options, redraws the standard set and contact sheet next to this script.',allow_abbrev=False)
    a.add_argument('-p','--pattern',action='append',metavar='NAME',help='pattern to draw; repeat or comma-separate for several (default: all)')
    a.add_argument('-s','--size',type=size_arg,metavar='WxH',help='image size (default: 2508x1174)')
    g=a.add_mutually_exclusive_group()
    g.add_argument('--seed',type=int,help='draw variation number SEED; the same seed and options repeat the same image')
    g.add_argument('-r','--random',action='store_true',help='pick a new random seed each run; it is printed and put in the filename')
    a.add_argument('-w','--wild',action='store_true',help='also randomize shape size, layout and color direction; picks a random seed unless --seed is given')
    a.add_argument('--scale',type=scale_arg,metavar='N',help='shape size multiplier (default: 1)')
    a.add_argument('--colors',type=colors_arg,metavar='LIST',help="one or more hex colors, such as '#0f2027,#2c5364,#39ff88'; the dark background usually stays")
    a.add_argument('-o','--out',metavar='DIR',help='output folder (default: ./generated when any option is used)')
    a.add_argument('-f','--force',action='store_true',help='overwrite existing files')
    a.add_argument('-l','--list',action='store_true',help='list the patterns and exit')
    v=a.parse_args()
    if v.list: print('\n'.join(NAMES)); return
    names=[n.strip() for x in v.pattern for n in x.split(',')] if v.pattern else NAMES
    for n in names:
        if n not in NAMES: a.error(f'unknown pattern "{n}" (choose from: {", ".join(NAMES)})')
    stock=len(sys.argv)==1
    out=os.path.dirname(os.path.abspath(__file__)) if stock else os.path.expanduser(v.out or 'generated')
    w,h=v.size or (2508,1174); scale=v.scale or 1
    if v.random or (v.wild and v.seed is None): v.seed=random.SystemRandom().randrange(10**9); print(f'seed: {v.seed}')
    SEED,COLORS=v.seed,v.colors
    if scale!=1: W,H=w/scale,h/scale
    else: W,H=w,h
    if W*H>16384*8192: a.error('that is too many shapes to draw; use a smaller --size or a larger --scale')
    tag=f'-{w}x{h}'+(f'-seed{v.seed}' if v.seed is not None else '')+('-wild' if v.wild else '')+(f'-x{scale:g}' if scale!=1 else '')+('-'+'-'.join(c[1:] for c in v.colors[:4]) if v.colors else '')
    jobs=[]
    for k,(name,bg,f) in enumerate(PATTERNS,1):
        if name in names: jobs.append((k,name,bg,f,os.path.join(out,f'{k:02d}-{name}.png' if stock else f'{name}{tag}.png')))
    old=[p for *_,p in jobs if os.path.exists(p)]
    if old and not stock and not v.force: a.error(f'{old[0]} already exists (use --force to overwrite)')
    import gi
    gi.require_version("GdkPixbuf","2.0")
    from gi.repository import GdkPixbuf
    os.makedirs(out,exist_ok=True); tiles=[]
    for k,name,bg,f,p in jobs:
        if v.wild: WILD=random.Random(f'{name}:{SEED}'); ANGLE=WILD.uniform(0,2*math.pi)
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{bg}"/>{"".join(f())}</svg>'
        l=GdkPixbuf.PixbufLoader.new_with_type('svg'); l.write(svg.encode()); l.close()
        l.get_pixbuf().savev(p,'png',[],[]); tiles.append((f'{k} {name}',p)); print(p)
    if stock:
        from PIL import Image, ImageDraw, ImageFont
        sheet=Image.new('RGB',(1640,(len(tiles)+1)//2*424),'#0a0614'); d=ImageDraw.Draw(sheet); font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',20)
        for k,(t,p) in enumerate(tiles):
            im=Image.open(p).convert('RGB').resize((812,380),Image.LANCZOS); x,y=4+(k%2)*820,4+(k//2)*424; sheet.paste(im,(x,y)); d.text((x+6,y+386),t,fill='#39ff88',font=font)
        sheet.save(os.path.join(out,'contact-sheet.png'))
if __name__=='__main__': main()
