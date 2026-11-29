#!/usr/bin/env python3
"""Procedurally generate geometric wallpapers. Run with --help for options."""
import argparse, math, os, random, re, sys
W,H=2508,1174          # drawing canvas; main() resets it to size / scale
SEED=None; COLORS=None # overrides from --seed and --colors
def seed(default): random.seed(default if SEED is None else SEED)
WILD=None              # separate random stream for --wild, so plain seeds never change
ANGLE=None             # color gradient direction, set by --wild
SHAPE=None             # what the patterns are built from, set by --shape (with --wild)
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
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{w}"{"" if op==1 else f' fill-opacity="{op:.2f}" stroke-opacity="{op:.2f}"'} stroke-linejoin="round"/>'
def line(pts,st,w,op=1):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="{st}" stroke-width="{w}" stroke-opacity="{op:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'
# The shapes for --shape, as points in a unit circle.
def ngon(n,turn=0): return [(math.sin(turn+2*math.pi*k/n),-math.cos(turn+2*math.pi*k/n)) for k in range(n)]
SHAPES={'triangle':ngon(3),'square':ngon(4,math.pi/4),'diamond':[(0,-1),(.62,0),(0,1),(-.62,0)],'pentagon':ngon(5),'hexagon':ngon(6),'octagon':ngon(8,math.pi/8),
    'star':[((.45 if k%2 else 1)*math.sin(math.pi*k/5),-(.45 if k%2 else 1)*math.cos(math.pi*k/5)) for k in range(10)],'circle':ngon(24)}
def at(x,y,r,turn=0):
    c,n=math.cos(turn)*r,math.sin(turn)*r; return [(x+a*c-b*n,y+a*n+b*c) for a,b in SHAPES[SHAPE]]
def toward(pts,x,y,k): return [(x+(a-x)*k,y+(b-y)*k) for a,b in pts]
def cells(s):
    """Cover the canvas with SHAPE, about one per s*s area, top to bottom: (center x, center y, points).
    Triangles, squares, diamonds and hexagons tile edge to edge; the others are packed as closely as they go."""
    if SHAPE=='triangle':
        a=s*1.52; h=a*.866
        for j in range(-1,int(H/h)+2):
            for i in range(-2,int(W/a*2)+3):
                x,y=i*a/2,j*h; up=(i+j)%2==0
                yield x+a/2,y+h*(2/3 if up else 1/3),([(x,y+h),(x+a/2,y),(x+a,y+h)] if up else [(x,y),(x+a,y),(x+a/2,y+h)])
        return
    dx,dy,stagger,r={'square':(s,s,0,s*.7071),'octagon':(s,s,0,s*.5412),'diamond':(s*1.11,s*.9,1,s*.9),'hexagon':(s*1.0746,s*.9306,1,s*.6204)}.get(SHAPE,(s*1.0746,s*.9306,1,s*.5373*(1.12 if SHAPE in('star','pentagon') else 1)))
    for j in range(-1,int(H/dy)+3):
        for i in range(-1,int(W/dx)+3):
            x,y=(i+(j%2)*.5*stagger)*dx,j*dy
            pts=[(x,y-dy),(x+dx/2,y),(x,y+dy),(x-dx/2,y)] if SHAPE=='diamond' else at(x,y,r)
            yield x,y,pts
def facets(stops,s,jit,con):
    moved={}; o=[]; tiled=SHAPE in('triangle','square','diamond','hexagon'); jit*=.75
    if not tiled: s*=.8
    for x,y,pts in cells(s*.75):
        if tiled: # move shared corners together, so the facets stay joined
            q=[]
            for a,b in pts:
                k=(round(a),round(b)); k=next((m for m in((k[0]+u,k[1]+v) for u in(0,-1,1) for v in(0,-1,1)) if m in moved),k)
                if k not in moved: moved[k]=(random.uniform(-jit,jit)*.75,random.uniform(-jit,jit)*.75)
                q.append((a+moved[k][0],b+moved[k][1]))
        else: # overlap and turn the shapes that cannot tile
            q=at(x+random.uniform(-jit,jit)*.4,y+random.uniform(-jit,jit)*.4,s*random.uniform(.5,.85),random.uniform(-math.pi,math.pi))
        c=mix(grad(x,y,stops),random.choice(['#000000','#ffffff']),random.uniform(0,con)); o.append(poly(q,c,c,1))
    if not tiled: # fill in behind them
        b=s*.75; o=[f'<rect x="{i*b:.1f}" y="{j*b:.1f}" width="{b+1:.1f}" height="{b+1:.1f}" fill="{mix(grad((i+.5)*b,(j+.5)*b,stops),"#000000",.25)}"/>' for j in range(int(H/b)+1) for i in range(int(W/b)+1)]+o
    return o
def blocks(r,fx,fy,lot):
    o=[]; s=r*1.6; drop=s*.3
    for x,y,pts in sorted(cells(s),key=lambda c:c[1]):
        f=max(0,1-math.hypot(x-W*fx,y-H*fy)/1500); h=random.random(); base=grad(x,y,['#11131c','#16182a','#1c1a35']); acc=random.choice(cols('#8b5cf6','#22d3ee','#ec4899','#f59e0b','#34d399'))
        b=mix(base,acc,.75 if h<lot*f*2 else .06*h); top=[(a,c-drop/2) for a,c in toward(pts,x,y,.8)]; n=len(top); sides=[]
        for k in range(n):
            (ax,ay),(bx,by)=top[k],top[(k+1)%n]
            if bx<ax: sides.append((max(ay,by),[(ax,ay),(bx,by),(bx,by+drop),(ax,ay+drop)],.2+.3*(ay<by))) # edges facing down
        for _,q,t in sorted(sides,key=lambda v:v[0]): o.append(poly(q,mix(b,'#000000',t),'#0b0d14',1 if n<12 else .3))
        o.append(poly(top,mix(b,'#ffffff',.09),'#0b0d14',1.5))
    return o
def lowpoly(stops,n):
    seed(n); stops=cols(*stops); s=vary(150,70,290); jit=vary(55/150,.12,.48)*s if WILD else 55; con=vary(.11,.05,.26); g={}
    if SHAPE: return facets(stops,s,jit,con)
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
    if SHAPE: return blocks(r,fx,fy,lot)
    for j in range(-1,int(H/(1.5*r))+2):
        for i in range(-1,int(W/dx)+2):
            x=i*dx+(j%2)*dx/2;y=j*1.5*r; P=[(x+r*math.sin(k*math.pi/3),y-r*math.cos(k*math.pi/3)) for k in range(6)]; C=(x,y)
            f=max(0,1-math.hypot(x-W*fx,y-H*fy)/1500); h=random.random()
            base=grad(x,y,['#11131c','#16182a','#1c1a35']); acc=random.choice(cols('#8b5cf6','#22d3ee','#ec4899','#f59e0b','#34d399'))
            lit=.75 if h<lot*f*2 else .06*h
            b=mix(base,acc,lit)
            for q,(n,t) in zip([(P[5],P[0],P[1],C),(P[1],P[2],P[3],C),(P[3],P[4],P[5],C)],[('#ffffff',.09),('#000000',.22),('#000000',.42)]): o.append(poly(q,mix(b,n,t),'#0b0d14',1.5))
    return o
def hexes():
    seed(9); r=vary(52,22,105); gap=vary(5/52,.03,.2)*r if WILD else 5; per,amp,cut,gain,pw=vary(170,80,420),vary(.25,.05,.45),vary(.35,.1,.5),vary(1.4,1,2.2),vary(3,1.2,4); side=WILD.randrange(4) if WILD else 0; o=[]; dx=r*math.sqrt(3)
    if SHAPE:
        s=r*1.612; inset=1-gap/(r*.866)
        for x,y,P in cells(s):
            f=max(0,min(1,((x/W,1-x/W,y/H,1-y/H)[side]+amp*math.sin((y if side<2 else x)/per)-cut)*gain)); c=grad(x,y,cols('#1d4ed8','#0e7490','#14b8a6','#84cc16','#facc15')); h=random.random()
            o.append(poly(toward(P,x,y,inset),mix('#0c1218',c,f*(.08+.55*h**pw)),mix('#16202a',c,f*.55),1.6))
        return o
    for j in range(-1,int(H/(1.5*r))+2):
        for i in range(-1,int(W/dx)+2):
            x=i*dx+(j%2)*dx/2;y=j*1.5*r; P=[(x+(r-gap)*math.sin(k*math.pi/3),y-(r-gap)*math.cos(k*math.pi/3)) for k in range(6)]
            f=max(0,min(1,((x/W,1-x/W,y/H,1-y/H)[side]+amp*math.sin((y if side<2 else x)/per)-cut)*gain)); c=grad(x,y,cols('#1d4ed8','#0e7490','#14b8a6','#84cc16','#facc15')); h=random.random()
            o.append(poly(P,mix('#0c1218',c,f*(.08+.55*h**pw)),mix('#16202a',c,f*.55),1.6))
    return o
def circuit():
    """Logic gates wired together, output to input. A signal with no clear path dives into the board at a via and comes up elsewhere."""
    import heapq
    seed(21); g=vary(34,20,66); hotp=vary(.3,.15,.5); lw=g/34; D=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
    nx,ny=int(W//g)+1,int(H//g)+1; area=nx*ny; used=set(); under,over=[],[]; hues=cols('#39ff88','#22d3ee','#f5c542','#ff8a3d','#a78bfa')
    mask,trace,silk='#08130f','#1f4a41','#5d7a70'; X=lambda n:(n[0]*g+8,n[1]*g+8)
    def pad(n,c):
        x,y=X(n)
        if SHAPE: return poly(at(x,y,11*lw),mask,c,2.6*lw)
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6*lw:.1f}" fill="{mask}" stroke="{c}" stroke-width="{3*lw:.1f}"/>'
    def free(n): return 0<=n[0]<nx and 0<=n[1]<ny and n not in used
    # gates: five nodes long and three wide, inputs on one end and the output on the other
    nets,gates,inputs={},[],[] # nets: wire node -> gate it belongs to
    spots=[(x,y) for x in range(-2,nx) for y in range(-2,ny)]; random.shuffle(spots)
    for x,y in spots:
        d=random.choice([0,0,0,4,2,6]); w,h=(7,3) if d in(0,4) else (3,7)
        if any((i,j) in used for i in range(x-1,x+w+1) for j in range(y-1,y+h+1)): continue # gates may run off the edges
        dx,dy=D[d]; ox,oy=x+(w-1)/2,y+(h-1)/2; T=lambda a,b,dx=dx,dy=dy,ox=ox,oy=oy: (ox+a*dx-b*dy,oy+a*dy+b*dx); N=lambda a,b,T=T: tuple(round(v) for v in T(a,b))
        kind=random.choice(['and','nand','or','nor','xor','and','or','not']); hot=random.random()<hotp; col=hues[len(gates)*2%len(hues)] if hot else trace; k=len(gates)
        used.update(N(a,b) for a in range(-2,3) for b in(-1,0,1)); gates.append((kind,hot,col,T,N)); ports=[0] if kind=='not' else [-1,1]
        used.update(N(-3,b) for b in(*ports,)); used.add(N(3,0)); nets[N(3,0)]=k; inputs+=[(k,N(-3,b),N(-2,b)) for b in ports]
    # link every input back to the nearest wire it can reach that another gate drives, splitting wires where that is shorter
    fan=[0]*len(gates); fed=[set() for _ in gates]; stuck=[]; lead={}
    def color(k): return (gates[k][2],gates[k][1]) if k>=0 else (trace,False)
    def wire(path,col,hot):
        pts=[X(n) for n in path]
        if hot: under.append(line(pts,col,10*lw,.12))
        under.append(line(pts,col,2.6*lw,.95 if hot else .85))
    def link(k,start,first):
        sx,sy=start; best={}; dirs=first; heap=[(0,0,start,dirs,None)]; t=0; done=0
        while heap and done<2600:
            cost,_,n,d,prev=heapq.heappop(heap)
            if (n,d) in best: continue
            best[n,d]=prev; done+=1
            if n!=start and n in nets and nets[n]!=k and nets[n] not in fed[k] and fan[nets[n]]<4:
                path=[n]; p=prev
                while p: path.append(p[0]); p=best[p]
                return path
            for turn in(0,1,-1,2,-2):
                e=(d+turn)%8; m=(n[0]+D[e][0],n[1]+D[e][1])
                if not(0<=m[0]<nx and 0<=m[1]<ny) or abs(m[0]-sx)>30 or abs(m[1]-sy)>30: continue
                mid=(n[0]+m[0],n[1]+m[1],'m')
                if mid in used: continue
                if m in used and not(m in nets and nets[m]!=k and nets[m] not in fed[k] and fan[nets[m]]<4): continue
                if n in nets and n!=start or (m,e) in best: continue
                t+=1; heapq.heappush(heap,(cost+(1.41 if e%2 else 1)+(0,.8,2.4)[abs(turn)],t,m,e,(n,d)))
    inputs.sort(key=lambda v:(v[1][0]+v[1][1]*.35))
    for k,n,g_in in inputs:
        first=D.index((n[0]-g_in[0],n[1]-g_in[1])); path=link(k,n,first)
        if not path: stuck.append((k,n,first)); continue
        a=path[0]; s=nets[a]; used.update(path); used.update((p[0]+q[0],p[1]+q[1],'m') for p,q in zip(path,path[1:])); col,hot=color(s); wire(path,col,hot); lead[n]=(col,hot)
        if s>=0:
            if a!=gates[s][4](3,0): over.append(f'<circle cx="{X(a)[0]:.1f}" cy="{X(a)[1]:.1f}" r="{5*lw:.1f}" fill="{col}"/>') # the split
            fan[s]+=1; fed[k].add(s)
            for p in path: nets.setdefault(p,s)
    def stub(n,d,col,hot): # a wire with nowhere to go ends in a via
        path=[n]; left=random.randint(1,5)
        while left:
            a=path[-1]; m=(a[0]+D[d][0],a[1]+D[d][1]); mid=(a[0]+m[0],a[1]+m[1],'m')
            if not free(m) or mid in used: break
            used.update((m,mid)); path.append(m); left-=1
        if len(path)>1: wire(path,col,hot)
        over.append(pad(path[-1],col if hot else mix(trace,silk,.45)))
    loose=[k for k in range(len(gates)) if not fan[k]]; random.shuffle(loose); jumps=dict.fromkeys(loose,0)
    for k,n,d in stuck: # jump: borrow the signal of a gate whose own wire dives into a via
        c=[j for j in loose if j!=k and j not in fed[k]]
        if c: j=min(c,key=lambda v:(jumps[v],not gates[v][1])); jumps[j]+=1; fed[k].add(j); lead[n]=color(j)
        stub(n,d,*lead.get(n,(trace,False)))
    for k,(kind,hot,col,T,N) in enumerate(gates):
        if not fan[k]: a,b=N(3,0),N(2,0); stub(a,D.index((a[0]-b[0],a[1]-b[1])),col,hot)
        ink=col if hot else mix(trace,silk,.75); Q=lambda pts: [X(T(a,b)) for a,b in pts]; arc=[j/14 for j in range(15)]
        for b in([0] if kind=='not' else [-1,1]):
            c,h=lead.get(N(-3,b),(trace,False)); pts=Q([(-3,b),(-2.2,b),(-1.75,b*.62),(-1.2,b*.62)])
            if h: over.append(line(pts,c,10*lw,.12))
            over.append(line(pts,c,2.6*lw,.95 if h else .85))
        over.append(line(Q([(1.6,0),(3,0)]),col,2.6*lw,.95))
        if kind=='not': body=[(-1.3,-1),(1.35,0),(-1.3,1)]
        elif kind in('and','nand'): body=[(-1.5,-1.12),(.35,-1.12)]+[(.35+1.15*math.sin(v*math.pi),-1.12*math.cos(v*math.pi)) for v in arc]+[(-1.5,1.12)]
        else: body=[(-1.6+3.2*v,-1.12*(1-v**2.1)) for v in arc]+[(1.6-3.2*v,1.12*(1-(1-v)**2.1)) for v in arc]+[(-1.6+.55*math.sin(v*math.pi),1.12-2.24*v) for v in arc]
        if hot: over.append(line(Q(body+body[:1]),col,9*lw,.13))
        over.append(poly(Q(body),mix('#0d1715',col,.22 if hot else .12),ink,2.6*lw))
        if kind=='xor': over.append(line(Q([(-1.95+.55*math.sin(v*math.pi),1.12-2.24*v) for v in arc]),ink,2.6*lw))
        if kind in('nand','nor','not'): x,y=X(T(1.75,0)); over.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{g*.2:.1f}" fill="{mask}" stroke="{ink}" stroke-width="{2.4*lw:.1f}"/>')
        if SHAPE: x,y=X(T(-.15 if kind!='not' else -.5,0)); over.append(poly(at(x,y,g*.42),mix('#0d1715',ink,.25),ink,1.8*lw))
    return under+over
def peaks():
    # level rows of zigzags, straight across
    o=[]; sp,step=vary(88,42,165),vary(66,30,150); zig,slide=34,0
    if SEED is not None: # no randomness by default, so vary the peaks only when a seed is given
        seed(0); zig,slide=random.uniform(18,52),random.random()
        if WILD: zig=vary(0,8,90)
        else: step*=random.uniform(.6,1.6); sp*=random.uniform(.75,1.25)
    n=max(5,int((H-110+zig)/sp)+2)
    for k in range(n):
        b=110+k*sp; x=lambda i:(i-2*slide)*step; m=range(-1,int(W//step)+5); c=ramp(cols('#353c4a','#434c5e','#4f6384','#5e81ac','#7fa8bd'),k/(n-1))
        if SHAPE: # a row of separate shapes along a level ridge, in place of the zigzag
            o.append(poly([(x(-1),H+10),(x(-1),b),(x(m[-1]),b),(x(m[-1]),H+10)],c)); o+=[poly(at(x(i),b,min(step*.88,sp*1.1)),c) for i in m if i%2==0]
        else: o.append(poly([(x(-1),H+10)]+[(x(i),b+(zig if i%2 else -zig)) for i in m]+[(x(m[-1]),H+10)],c))
    return o
def truchet():
    seed(33); s=vary(88,44,190); lean,fat=vary(.5,.15,.85),vary(1,.5,1.9)*s/88 if WILD else 1; rings=WILD.choice([(.25,.5,.75),(.5,),(.25,.5)]) if WILD else (.25,.5,.75); o=[]
    for j in range(int(H//s)+1):
        for i in range(int(W//s)+1):
            x,y=i*s,j*s; c=grad(x,y,cols('#83a598','#8ec07c','#fabd2f','#fe8019','#fb4934')); a=random.random()<lean
            for k in rings:
                r=s*k
                for cx,cy,sx,sy in ([(x,y,1,1),(x+s,y+s,-1,-1)] if a else [(x+s,y,-1,1),(x,y+s,1,-1)]):
                    if k==.75 and (cx,cy)!=(x,y) and (cx,cy)!=(x+s,y): continue
                    if SHAPE and k==.5: # string the shapes along the strand like beads
                        m=max(3,round(r*1.57/(13*fat+5)))
                        for u in range(m):
                            t=(u+.5)/m*math.pi/2; o.append(poly(at(cx+sx*r*math.cos(t),cy+sy*r*math.sin(t),min(9*fat+2,r*.75/m+2),math.atan2(sy*math.sin(t),sx*math.cos(t))+math.pi/2),c,op=.85))
                        continue
                    o.append(f'<path d="M{cx+sx*r},{cy} A{r},{r} 0 0 {1 if sx*sy>0 else 0} {cx},{cy+sy*r}" fill="none" stroke="{c}" stroke-width="{(7 if k==.5 else 3)*fat:g}" stroke-opacity="{.8 if k==.5 else .33}"/>')
    return o
def tri():
    seed(7); s=vary(92,36,210); h=s*.866; slope,off,tight,pw,gap=vary(.45,-1.6,1.6),vary(0,-.3,.3),vary(2.3,1.1,4.2),vary(1,.6,3),vary(3,.5,.07*s); flat=WILD is not None and WILD.random()<.35; o=[]
    if SHAPE:
        for x,y,p in cells(s*.658):
            d=abs((y/H-.5 if flat else x/W-.5)-(x/W-.5 if flat else y/H-.5)*slope-off); f=max(0,1-d*2.3); c=grad(x,y,cols('#f99b2d','#e95420','#c2185b','#77216f','#5e2750')); r=random.random()
            o.append(poly(toward(p,x,y,.97),mix('#1a0f19',c,f*(.2+.8*r**pw)),'#1a0f19',gap))
        return o
    for j in range(int(H/h)+2):
        for i in range(-1,int(W/s*2)+3):
            up=(i+j)%2==0;x=i*s/2;y=j*h; p=[(x,y+h),(x+s/2,y),(x+s,y+h)] if up else [(x,y),(x+s,y),(x+s/2,y+h)]
            d=abs((y/H-.5 if flat else x/W-.5)-(x/W-.5 if flat else y/H-.5)*slope-off) if WILD else abs(x/W-y/H*.45-.28); f=max(0,1-d*2.3); c=grad(x,y,cols('#f99b2d','#e95420','#c2185b','#77216f','#5e2750')); r=random.random()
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
        if SHAPE: # the shape itself, in a random size and turn
            q=at(x+12,y+15,random.choice([5,8,10.5]),random.choice([0,0,math.pi/2,math.pi])); o.append(poly(q,c if random.random()<.3 else 'none',c,w*.8,op)); return q+q[:1]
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
                taken.add(r); x,py=i*cw,r*ch; c=grad(x,py,cols('#00b894','#00d95f','#19ff7d','#7dff5a','#c6ff4d')); f=((j+1)/length)**fade
                if r==tip-1 and depth>.45:
                    pts=glyph(x,py,mix(c,'#ffffff',.78),2.4,depth)
                    for w,op in ((14,.10),(7,.18)): o.append(line(pts,c,w,op*depth))
                else: glyph(x,py,mix(base,c,(.08+.82*f)*depth),2.1,1)
            y=tip+random.randint(3,space)
    return o
PATTERNS=[('lowpoly-neon','#0a0614',lambda:lowpoly(['#0a0614','#1d1145','#5b1a7a','#b3246f','#1b6f9c'],2)),
('iso-cubes','#0b0d14',cubes),('hex-grid','#0a0f14',hexes),('circuit','#08130f',circuit),
('nord-peaks','#2e3440',peaks),('gruvbox-truchet','#1d2021',truchet),('ubuntu-triangles','#1a0f19',tri),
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
    global W,H,SEED,COLORS,WILD,ANGLE,SHAPE
    a=argparse.ArgumentParser(description='Procedurally generate geometric wallpapers.',epilog='With no options, redraws the standard set and contact sheet next to this script.',allow_abbrev=False)
    a.add_argument('-p','--pattern',action='append',metavar='NAME',help='pattern to draw; repeat or comma-separate for several (default: all)')
    a.add_argument('-s','--size',type=size_arg,metavar='WxH',help='image size (default: 2508x1174)')
    g=a.add_mutually_exclusive_group()
    g.add_argument('--seed',type=int,help='draw variation number SEED; the same seed and options repeat the same image')
    g.add_argument('-r','--random',action='store_true',help='pick a new random seed each run; it is printed and put in the filename')
    a.add_argument('-w','--wild',action='store_true',help='also randomize shape size, layout and color direction; picks a random seed unless --seed is given')
    a.add_argument('--shape',choices=list(SHAPES),metavar='SHAPE',help='with --wild: build the patterns from this shape instead of their own. Shapes: '+', '.join(SHAPES))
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
    if v.shape and not v.wild: a.error('--shape needs --wild')
    stock=len(sys.argv)==1
    out=os.path.dirname(os.path.abspath(__file__)) if stock else os.path.expanduser(v.out or 'generated')
    w,h=v.size or (2508,1174); scale=v.scale or 1
    if v.random or (v.wild and v.seed is None): v.seed=random.SystemRandom().randrange(10**9); print(f'seed: {v.seed}')
    SEED,COLORS,SHAPE=v.seed,v.colors,v.shape
    if scale!=1: W,H=w/scale,h/scale
    else: W,H=w,h
    if W*H>16384*8192: a.error('that is too many shapes to draw; use a smaller --size or a larger --scale')
    tag=f'-{w}x{h}'+(f'-seed{v.seed}' if v.seed is not None else '')+('-wild' if v.wild else '')+(f'-{v.shape}' if v.shape else '')+(f'-x{scale:g}' if scale!=1 else '')+('-'+'-'.join(c[1:] for c in v.colors[:4]) if v.colors else '')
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
