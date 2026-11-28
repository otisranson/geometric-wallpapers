import math, random, gi, os
gi.require_version("GdkPixbuf","2.0")
from gi.repository import GdkPixbuf
from PIL import Image, ImageDraw, ImageFont
W,H=2508,1174
here=os.path.dirname(os.path.abspath(__file__)); out=here
def mix(a,b,t):
    t=max(0,min(1,t)); p=lambda c:[int(c[i:i+2],16) for i in(1,3,5)]
    return '#%02x%02x%02x'%tuple(round(x+(y-x)*t) for x,y in zip(p(a),p(b)))
def grad(x,y,stops):
    t=max(0,min(.9999,(x/W*.7+y/H*.3)))*(len(stops)-1); i=int(t); return mix(stops[i],stops[i+1],t-i)
def poly(pts,fill='none',st='none',w=1,op=1):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{w}" opacity="{op:.2f}" stroke-linejoin="round"/>'
def line(pts,st,w,op=1):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="{st}" stroke-width="{w}" opacity="{op:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'
def lowpoly(stops,seed):
    random.seed(seed); s=150; g={}
    for j in range(-1,H//s+3):
        for i in range(-1,W//s+3): g[i,j]=(i*s+random.uniform(-55,55),j*s+random.uniform(-55,55))
    o=[]
    for (i,j) in list(g):
        if (i+1,j+1) not in g: continue
        a,b,c,d=g[i,j],g[i+1,j],g[i,j+1],g[i+1,j+1]
        for t in ([(a,b,c),(b,d,c)] if random.random()<.5 else [(a,b,d),(a,d,c)]):
            x=sum(p[0] for p in t)/3;y=sum(p[1] for p in t)/3
            c_=mix(grad(x,y,stops),random.choice(['#000000','#ffffff']),random.uniform(0,.11)); o.append(poly(t,c_,c_,1))
    return o
def cubes():
    random.seed(4); r=74; o=[]; dx=r*math.sqrt(3)
    for j in range(-1,int(H/(1.5*r))+2):
        for i in range(-1,int(W/dx)+2):
            x=i*dx+(j%2)*dx/2;y=j*1.5*r; P=[(x+r*math.sin(k*math.pi/3),y-r*math.cos(k*math.pi/3)) for k in range(6)]; C=(x,y)
            f=max(0,1-math.hypot(x-W*.72,y-H*.5)/1500); h=random.random()
            base=grad(x,y,['#11131c','#16182a','#1c1a35']); acc=random.choice(['#8b5cf6','#22d3ee','#ec4899'])
            lit=.75 if h<.09*f*2 else .06*h
            b=mix(base,acc,lit)
            for q,(n,t) in zip([(P[5],P[0],P[1],C),(P[1],P[2],P[3],C),(P[3],P[4],P[5],C)],[('#ffffff',.09),('#000000',.22),('#000000',.42)]): o.append(poly(q,mix(b,n,t),'#0b0d14',1.5))
    return o
def hexes():
    random.seed(9); r=52; o=[]; dx=r*math.sqrt(3)
    for j in range(-1,int(H/(1.5*r))+2):
        for i in range(-1,int(W/dx)+2):
            x=i*dx+(j%2)*dx/2;y=j*1.5*r; P=[(x+(r-5)*math.sin(k*math.pi/3),y-(r-5)*math.cos(k*math.pi/3)) for k in range(6)]
            f=max(0,min(1,(x/W+.25*math.sin(y/170)-.35)*1.4)); c=grad(x,y,['#0e7490','#14b8a6','#a3e635']); h=random.random()
            o.append(poly(P,mix('#0c1218',c,f*(.08+.55*h**3)),mix('#16202a',c,f*.55),1.6))
    return o
def circuit():
    random.seed(21); g=34; used=set(); o=[]; D=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]; nx,ny=W//g+1,H//g+1
    for _ in range(1500):
        x,y=random.randrange(nx),random.randrange(ny)
        if (x,y) in used: continue
        d=random.choice([0,0,4,2,6]); path=[(x,y)]; mid=set()
        for k in range(random.randint(5,26)):
            if random.random()<.16: d=(d+random.choice([-1,1]))%8
            n=(path[-1][0]+D[d][0],path[-1][1]+D[d][1]); a=path[-1]; m=(a[0]+n[0],a[1]+n[1],'m')
            if n in used or n in path or m in used or not(0<=n[0]<nx and 0<=n[1]<ny): break
            path.append(n); mid.add(m)
        if len(path)<4: continue
        used|=set(path)|mid; pts=[(a*g+8,b*g+8) for a,b in path]; hot=random.random()<.13
        c=random.choice(['#39ff88','#22d3ee']) if hot else '#1f4a41'; op=.95 if hot else .75
        if hot: o.append(line(pts,c,10,.12))
        o.append(line(pts,c,2.6,op))
        for p in (pts[0],pts[-1]): o.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="6" fill="#08110f" stroke="{c}" stroke-width="2.6"/>')
    return o
def waves():
    o=[]
    for k in range(13):
        b=110+k*88; pts=[(-10,H+10)]; step=66
        for i in range(0,W//step+3): pts.append((i*step, b+(34 if i%2 else -34)+60*math.sin(i*.16+k*.5)))
        pts.append((W+80,H+10)); o.append(poly(pts,mix(mix('#2e3440','#5e81ac',.1+k*.05),'#88c0d0',k*.012)))
    return o
def truchet():
    random.seed(33); s=88; o=[]
    for j in range(H//s+1):
        for i in range(W//s+1):
            x,y=i*s,j*s; c=grad(x,y,['#83a598','#fabd2f','#fe8019','#fb4934']); a=random.random()<.5
            for k in (.25,.5,.75):
                r=s*k
                for cx,cy,sx,sy in ([(x,y,1,1),(x+s,y+s,-1,-1)] if a else [(x+s,y,-1,1),(x,y+s,1,-1)]):
                    if k==.75 and (cx,cy)!=(x,y) and (cx,cy)!=(x+s,y): continue
                    o.append(f'<path d="M{cx+sx*r},{cy} A{r},{r} 0 0 {1 if sx*sy>0 else 0} {cx},{cy+sy*r}" fill="none" stroke="{c}" stroke-width="{7 if k==.5 else 3}" opacity="{.8 if k==.5 else .33}"/>')
    return o
def tri():
    random.seed(7); s=92; h=s*.866; o=[]
    for j in range(int(H/h)+2):
        for i in range(-1,int(W/s*2)+3):
            up=(i+j)%2==0;x=i*s/2;y=j*h; p=[(x,y+h),(x+s/2,y),(x+s,y+h)] if up else [(x,y),(x+s,y),(x+s/2,y+h)]
            d=abs(x/W-y/H*.45-.28); f=max(0,1-d*2.3); c=grad(x,y,['#e95420','#c2185b','#77216f','#5e2750']); r=random.random()
            o.append(poly(p,mix('#1a0f19',c,f*(.2+.8*r)),'#1a0f19',3))
    return o
S=[('lowpoly-neon','#0a0614',lambda:lowpoly(['#0a0614','#1d1145','#5b1a7a','#b3246f','#1b6f9c'],2)),
('iso-cubes','#0b0d14',cubes),('hex-grid','#0a0f14',hexes),('circuit','#08110f',circuit),
('nord-peaks','#2e3440',waves),('gruvbox-truchet','#1d2021',truchet),('ubuntu-triangles','#1a0f19',tri),
('lowpoly-slate','#10151c',lambda:lowpoly(['#0f141b','#16222e','#1f3a4d','#24606b'],11))]
tiles=[]
for n,(name,bg,f) in enumerate(S,1):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{bg}"/>{"".join(f())}</svg>'
    l=GdkPixbuf.PixbufLoader.new_with_type('svg'); l.write(svg.encode()); l.close(); p=f'{out}/{n:02d}-{name}.png'; l.get_pixbuf().savev(p,'png',[],[]); tiles.append((f'{n} {name}',p))
sheet=Image.new('RGB',(1640,4*424),'#0a0614'); d=ImageDraw.Draw(sheet); font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',20)
for k,(t,p) in enumerate(tiles):
    im=Image.open(p).convert('RGB').resize((812,380),Image.LANCZOS); x,y=4+(k%2)*820,4+(k//2)*424; sheet.paste(im,(x,y)); d.text((x+6,y+386),t,fill='#39ff88',font=font)
sheet.save(out+'/contact-sheet.png')
