#!/usr/bin/env python3
"""Procedurally generate geometric wallpapers. Run it for a menu."""
import math, os, random, re, sys
W,H=2508,1174          # drawing canvas; flat() resets it to size / scale
SEED=None; COLORS=None # overrides from the seed and colors in the menu
def seed(default): random.seed(default if SEED is None else SEED)
WILD=None              # separate random stream for a wild layout, so plain seeds never change
ANGLE=None             # color gradient direction, set by a wild layout
def wild_random(name): return random.Random(f"{'ubuntu-triangles' if name=='linux-triangles' else name}:{SEED}") # its old name, so wild seeds still draw the same pictures
def vary(default,lo,hi): return default if WILD is None else WILD.uniform(lo,hi)
def cols(*default): return COLORS or list(default)
def mix(a,b,t):
    t=max(0,min(1,t)); p=lambda c:[int(c[i:i+2],16) for i in(1,3,5)]
    return '#%02x%02x%02x'%tuple(round(x+(y-x)*t) for x,y in zip(p(a),p(b)))
def ramp(stops,t):
    if len(stops)==1: return stops[0]
    t=max(0,min(.9999,t))*(len(stops)-1); i=int(t); return mix(stops[i],stops[i+1],t-i)
def along(x,y):
    if ANGLE is not None:
        c,n=math.cos(ANGLE),math.sin(ANGLE); return ((x/W-.5)*c+(y/H-.5)*n)/(abs(c)+abs(n))+.5
    return x/W*.7+y/H*.3
def grad(x,y,stops): return ramp(stops,along(x,y))
def poly(pts,fill='none',st='none',w=1,op=1):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="{fill}" stroke="{st}" stroke-width="{w}"{"" if op==1 else f' fill-opacity="{op:.2f}" stroke-opacity="{op:.2f}"'} stroke-linejoin="round"/>'
def line(pts,st,w,op=1):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="none" stroke="{st}" stroke-width="{w}" stroke-opacity="{op:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'
# Outlines, as points in a unit circle.
def ngon(n,turn=0): return [(math.sin(turn+2*math.pi*k/n),-math.cos(turn+2*math.pi*k/n)) for k in range(n)]
SHAPES={'triangle':ngon(3),'square':ngon(4,math.pi/4),'diamond':[(0,-1),(.62,0),(0,1),(-.62,0)],'pentagon':ngon(5),'hexagon':ngon(6),'octagon':ngon(8,math.pi/8),
    'star':[((.45 if k%2 else 1)*math.sin(math.pi*k/5),-(.45 if k%2 else 1)*math.cos(math.pi*k/5)) for k in range(10)],'circle':ngon(24)}
def toward(pts,x,y,k): return [(x+(a-x)*k,y+(b-y)*k) for a,b in pts]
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
            base=grad(x,y,['#11131c','#16182a','#1c1a35']); acc=random.choice(cols('#8b5cf6','#22d3ee','#ec4899','#f59e0b','#34d399'))
            lit=.75 if h<lot*f*2 else .06*h
            b=mix(base,acc,lit)
            for q,(n,t) in zip([(P[5],P[0],P[1],C),(P[1],P[2],P[3],C),(P[3],P[4],P[5],C)],[('#ffffff',.09),('#000000',.22),('#000000',.42)]): o.append(poly(q,mix(b,n,t),'#0b0d14',1.5))
    return o
def even_light(fade,stops):
    """A gradient that gives each color an equal share of the light the fade lets through. templates/hex_grid.py repeats this."""
    bins=[0.0]*200; sums=[0.0]; n=len(stops)
    for i in range(100):
        for j in range(50): x,y=(i+.5)/100*W,(j+.5)/50*H; bins[min(199,int(along(x,y)*200))]+=fade(x,y)
    total=sum(bins) or 1
    for b in bins: sums.append(sums[-1]+b/total)
    def color(x,y):
        d=max(0,min(199.999,along(x,y)*200)); k=int(d)
        return ramp(stops,((sums[k]+(sums[k+1]-sums[k])*(d-k))*n-.5)/max(1,n-1))
    return color
def hexes():
    seed(9); r=vary(52,22,105); gap=vary(5/52,.03,.2)*r if WILD else 5; per,amp,cut,gain,pw=vary(170,80,420),vary(.25,.05,.45),vary(.35,.1,.5),vary(1.4,1,2.2),vary(3,1.2,4); side=WILD.randrange(4) if WILD else 0; o=[]; dx=r*math.sqrt(3)
    fade=lambda x,y: max(0,min(1,((x/W,1-x/W,y/H,1-y/H)[side]+amp*math.sin((y if side<2 else x)/per)-cut)*gain))
    tint=even_light(fade,COLORS) if COLORS else lambda x,y: grad(x,y,cols('#1d4ed8','#0e7490','#14b8a6','#84cc16','#facc15'))
    for j in range(-1,int(H/(1.5*r))+2):
        for i in range(-1,int(W/dx)+2):
            x=i*dx+(j%2)*dx/2;y=j*1.5*r; P=[(x+(r-gap)*math.sin(k*math.pi/3),y-(r-gap)*math.cos(k*math.pi/3)) for k in range(6)]
            f,h=fade(x,y),random.random(); c=tint(x,y)
            o.append(poly(P,mix('#0c1218',c,f*(.45+.5*h**(pw/3) if COLORS else .08+.55*h**pw)),mix('#16202a',c,f*(.95 if COLORS else .55)),1.6))
    return o
def deep(g,near,mid,far):
    """Stack a raised layer (shadows, then shapes) over two that sink out of focus, with light from the top left."""
    grad_=lambda i,x,y,r,stops: f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{W*x:.1f}" cy="{H*y:.1f}" r="{max(W,H)*r:.1f}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+'</radialGradient>'
    fill=lambda i: f'<rect width="{W}" height="{H}" fill="url(#{i})"/>'; pad=g*2
    blur=lambda i,r: f'<filter id="{i}" filterUnits="userSpaceOnUse" x="{-pad:.1f}" y="{-pad:.1f}" width="{W+2*pad:.1f}" height="{H+2*pad:.1f}"><feGaussianBlur stdDeviation="{r:.2f}"/></filter>'
    defs='<defs>'+grad_('lamp',.28,.1,.85,[(0,'#2b6a58',.5),(.45,'#143a31',.28),(1,'#08130f',0)])+grad_('haze',.5,.5,.8,[(0,'#08130f',.3),(1,'#030806',.55)])+grad_('edge',.45,.42,.66,[(0,'#000000',0),(.55,'#000000',.06),(1,'#000000',.62)])+blur('soft1',g*.045)+blur('soft2',g*.1)+blur('shade',g*.16)+'</defs>'
    return [defs,f'<rect width="{W}" height="{H}" fill="#050d0a"/>',fill('lamp'),'<g filter="url(#soft2)" opacity=".75">']+far[1]+['</g>',fill('haze'),'<g filter="url(#soft1)" opacity=".85">']+mid[1]+['</g>',fill('haze'),'<g filter="url(#shade)">']+near[0]+['</g>']+near[1]+[fill('edge')]
def raised_wire(shadow,out,pts,c,w,lw,hot,lift,depth):
    """A round wire: shadow, dark side, body, and a highlight along the top. Deep ones are flat."""
    if hot: out.append(line(pts,c,10*lw,.14 if depth else .1))
    if depth: out.append(line(pts,c,w*lw,.9)); return
    if hot: out.append(line(pts,c,20*lw,.06))
    shadow.append(line([(x+lift*.9*.55,y+lift*1.5*.55) for x,y in pts],'#000000',7*lw,.75)); out.append(line([(x+lw,y+1.5*lw) for x,y in pts],mix(c,'#000000',.62),5.4*lw)); out.append(line(pts,c,4.2*lw)); out.append(line([(x-.6*lw,y-.9*lw) for x,y in pts],mix(c,'#ffffff',.6 if hot else .28),1.2*lw,.85))
def raised_via(shadow,x,y,c,lw,lift,depth,mask):
    """A raised collar around a hole."""
    ring=lambda r: [(x+a*r,y+b*r) for a,b in ngon(20)]; k=1
    if depth: return poly(ring(6.5*lw*k),mask,c,3*lw)
    shadow.append(poly([(a+lift*.9*.5,b+lift*1.5*.5) for a,b in ring(10*lw*k)],'#000000',op=.7)); o=poly([(a+lw,b+2*lw) for a,b in ring(9.4*lw*k)],mix(c,'#000000',.6))+poly(ring(9.4*lw*k),c)
    return o+poly(ring(5.6*lw*k),'#010302')+line([(a+.7*lw,b+lw) for a,b in ring(5.6*lw*k)][10:19],mix(c,'#ffffff',.55),1.1*lw,.8)
def circuit():
    """Three layers of gates: the near one is raised and lit from the top left, the others sink out of focus behind it."""
    seed(21); g,hotp=vary(34,20,66),vary(.3,.15,.5); near=gate_layer(g,hotp,0); far=gate_layer(g*.46,hotp*.8,2,g*.2); mid=gate_layer(g*.68,hotp*.9,1,g*.45)
    return deep(g,near,mid,far)
def traces():
    """Board traces running between vias, raised over two deeper layers of the same."""
    seed(21); g=vary(34,20,66); turn,hotp,far=vary(.16,.03,.42),vary(.13,.06,.4),int(vary(26,10,48))
    near=trace_layer(g,turn,hotp,far,0); back=trace_layer(g*.5,turn,hotp*1.3,far,2,g*.2); mid=trace_layer(g*.7,turn,hotp*1.2,far,1,g*.45)
    return deep(g,near,mid,back)
def trace_layer(g,turn,hotp,far,depth,shift=0):
    lw=g/34; lift=0 if depth else g*.3; fog=(0,.5,.72)[depth]; mask='#08130f'; hues=[mix(c,mask,fog) for c in cols('#39ff88','#22d3ee','#f5c542','#ff8a3d','#a78bfa')]; dim=mix('#2b6053',mask,fog*.8)
    used=set(); shadow,under,over,lit=[],[],[],0; D=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]; nx,ny=int((W+shift)//g)+1,int((H+shift)//g)+1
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
        used|=set(path)|mid; pts=[(a*g+8-shift,b*g+8-shift) for a,b in path]; hot=random.random()<hotp; c=dim
        if hot: random.choice((0,1)); c=hues[lit*2%len(hues)]; lit+=1 # keeps the layout of the original two-color design
        raised_wire(shadow,under,pts,c,2.6,lw,hot,lift,depth)
        for x,y in (pts[0],pts[-1]):
            if hot and not depth: # light spilling onto the board
                for r,op in((30,.05),(20,.08)): under.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*lw:.1f}" fill="{c}" fill-opacity="{op}"/>')
            over.append(raised_via(shadow,x,y,c,lw,lift,depth,mask))
    return shadow,under+over
def gate_layer(g,hotp,depth,shift=0):
    """Logic gates wired together, output to input. A signal with no clear path dives into the board at a via and comes up elsewhere."""
    import heapq
    lw=g/34; D=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
    nx,ny=int(W//g)+1,int(H//g)+1; area=nx*ny; used=set(); under,over=[],[]; fog=(0,.5,.72)[depth]; mask,trace,silk='#08130f','#2b6053','#7d9c91'; shadow,tops=[],[]
    hues=[mix(c,mask,fog) for c in cols('#39ff88','#22d3ee','#f5c542','#ff8a3d','#a78bfa')]; trace,silk=mix(trace,mask,fog*.8),mix(silk,mask,fog)
    X=lambda n:(n[0]*g+8-shift,n[1]*g+8-shift); lift=0 if depth else g*.3; drop=lambda pts,k=1: [(x+lift*.9*k,y+lift*1.5*k) for x,y in pts]
    def cable(pts,c,w,hot): raised_wire(shadow,under,pts,c,w,lw,hot,lift,depth)
    def pad(n,c): return raised_via(shadow,*X(n),c,lw,lift,depth,mask)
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
    def wire(path,col,hot): cable([X(n) for n in path],col,2.6,hot)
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
            c,h=lead.get(N(-3,b),(trace,False)); pts=Q([(-3,b),(-2.2,b),(-1.75,b*.62),(-.5 if not depth else -1.2,b*.62)])
            cable(pts,c,2.6,h)
        cable(Q([(1.6 if depth else .9,0),(3,0)]),col,2.6,hot)
        if kind=='not': body=[(-1.3,-1),(1.35,0),(-1.3,1)]
        elif kind in('and','nand'): body=[(-1.5,-1.12),(.35,-1.12)]+[(.35+1.15*math.sin(v*math.pi),-1.12*math.cos(v*math.pi)) for v in arc]+[(-1.5,1.12)]
        else: body=[(-1.6+3.2*v,-1.12*(1-v**2.1)) for v in arc]+[(1.6-3.2*v,1.12*(1-(1-v)**2.1)) for v in arc]+[(-1.6+.55*math.sin(v*math.pi),1.12-2.24*v) for v in arc]
        B=Q(body); back=Q([(-1.95+.55*math.sin(v*math.pi),1.12-2.24*v) for v in arc]) if kind=='xor' else None
        bub=X(T(1.78,0)) if kind in('nand','nor','not') else None; disc=lambda c,r: [(c[0]+a*r,c[1]+b*r) for a,b in ngon(20)]
        base=mix('#12231e',col,.34 if hot else .16); base=mix(base,mask,fog*.8)
        if depth:
            if hot: over.append(line(B+B[:1],col,9*lw,.13))
            over.append(poly(B,base,ink,2.6*lw))
            if back: over.append(line(back,ink,2.6*lw))
            if bub: over.append(poly(disc(bub,g*.2),mask,ink,2.4*lw))
            continue
        up=lambda pts,z: [(x-lift*.5*z,y-lift*.85*z) for x,y in pts] # the gate stands on the board, and its top leans toward the light
        shadow.append(poly(drop(B,1.5),'#000000',op=.85)); shadow.append(poly(drop(B,.6),'#000000',op=.6))
        if hot: # light spilling onto the board
            shadow.append(poly([((x-X(T(0,0))[0])*1.5+X(T(0,0))[0],(y-X(T(0,0))[1])*1.5+X(T(0,0))[1]) for x,y in B],col,op=.2))
            for w,op in((26,.05),(15,.08)): over.append(line(B+B[:1],col,w*lw,op))
        if bub: shadow.append(poly(drop(disc(bub,g*.24)),'#000000',op=.7))
        if back: cable(back,ink,2.6,hot)
        n=len(B); cx,cy=sum(x for x,_ in B)/n,sum(y for _,y in B)/n; lo,hi=up(B,-.2),up(B,1); walls=[]
        for q in range(n): # sides, each shaded by the way it faces
            (ax,ay),(bx,by)=B[q],B[(q+1)%n]; nx_,ny_=by-ay,ax-bx; l=math.hypot(nx_,ny_)
            if l<.01: continue
            if nx_*((ax+bx)/2-cx)+ny_*((ay+by)/2-cy)<0: nx_,ny_=-nx_,-ny_
            f=(nx_*.5+ny_*.85)/l; walls.append((f,poly([lo[q],lo[(q+1)%n],hi[(q+1)%n],hi[q]],mix(base,'#000000',.3+.42*max(0,f)),mix(base,'#000000',.3+.42*max(0,f)),.6*lw)))
        over+=[p for _,p in sorted(walls,key=lambda w:w[0])]
        if bub: over.append(poly([(x+lw,y+3*lw) for x,y in disc(bub,g*.25)],mix(ink,'#000000',.65))+poly(disc(bub,g*.25),ink)+poly(disc(bub,g*.15),mask))
        xs,ys=[x for x,_ in hi],[y for _,y in hi]; gid=f'g{k}'
        over.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{min(xs):.1f}" y1="{min(ys):.1f}" x2="{max(xs):.1f}" y2="{max(ys):.1f}"><stop offset="0" stop-color="{mix(base,"#ffffff",.3 if hot else .2)}"/><stop offset=".45" stop-color="{base}"/><stop offset="1" stop-color="{mix(base,"#000000",.5)}"/></linearGradient>')
        over.append(poly(hi,f'url(#{gid})',ink,2.4*lw)); hx,hy=sum(xs)/n,sum(ys)/n; inner=lambda t: [(hx+(x-hx)*t,hy+(y-hy)*t) for x,y in hi]
        over.append(poly(inner(.8),'none',mix(base,'#ffffff' if hot else ink,.3),1.1*lw,.7)) # a bevel
        for q in range(n): # the edges that catch the light
            (ax,ay),(bx,by)=hi[q],hi[(q+1)%n]; nx_,ny_=by-ay,ax-bx; l=math.hypot(nx_,ny_)
            if l<.01: continue
            if nx_*((ax+bx)/2-hx)+ny_*((ay+by)/2-hy)<0: nx_,ny_=-nx_,-ny_
            f=-(nx_*.5+ny_*.85)/l
            if f>.15: over.append(line([hi[q],hi[(q+1)%n]],mix(ink,'#ffffff',.75),1.5*lw,round(f*.8,2)))
    return shadow,under+over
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
        o.append(poly([(x(-1),H+10)]+[(x(i),b+(zig if i%2 else -zig)) for i in m]+[(x(m[-1]),H+10)],c))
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
                    o.append(f'<path d="M{cx+sx*r},{cy} A{r},{r} 0 0 {1 if sx*sy>0 else 0} {cx},{cy+sy*r}" fill="none" stroke="{c}" stroke-width="{(7 if k==.5 else 3)*fat:g}" stroke-opacity="{.8 if k==.5 else .33}"/>')
    return o
def tri():
    seed(7); s=vary(92,36,210); h=s*.866; slope,off,tight,pw,gap=vary(.45,-1.6,1.6),vary(0,-.3,.3),vary(2.3,1.1,4.2),vary(1,.6,3),vary(3,.5,.07*s); flat=WILD is not None and WILD.random()<.35; o=[]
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
def spirals():
    """Shapes turned by the golden angle, each a constant factor farther out. Two neighboring Fibonacci numbers
    make two families of spirals that cross squarely, so the shapes line up edge to edge all the way to the middle."""
    seed(13); cx,cy=W*random.uniform(.34,.66),H*random.uniform(.38,.62); far=math.hypot(max(cx,W-cx),max(cy,H-cy))*1.12; stops=cols('#ffd166','#ff7a18','#f107a3','#7b2ff7','#2b2a8c')
    fib=[1,2,3,5,8,13,21,34,55]; n=WILD.choice([4,5,6,7]) if WILD else 6; a,b=fib[n],fib[n+1]; eye,gap,arms=vary(12,8,60),vary(.93,.8,.98),WILD.choice([1,2,3,5]) if WILD else 3
    golden=math.pi*(3-math.sqrt(5)); near=lambda m: (m*golden+math.pi)%(2*math.pi)-math.pi; grow=math.sqrt(-near(a)*near(b)/(a*b)); spot=lambda q,t: (cx+eye*math.exp(q)*math.cos(t),cy+eye*math.exp(q)*math.sin(t))
    o=[poly([(cx+x*eye*.8,cy+y*eye*.8) for x,y in SHAPES['circle']],stops[0])]; k=0
    while eye*math.exp(grow*k)<far:
        q,t,spark=grow*k,k*golden,random.random(); r=eye*math.exp(q); s=r*math.hypot(grow*a,near(a)); x,y=spot(q,t); arm=.5+.5*math.cos(2*math.pi*arms*(8*k%21)/21); k+=1
        if not(-2*s<x<W+2*s and -2*s<y<H+2*s): continue
        p=[spot(q+grow*(m*a+l*b)/2,t+(m*near(a)+l*near(b))/2) for m,l in((-1,-1),(1,-1),(1,1),(-1,1))]; mx,my=sum(c[0] for c in p)/4,sum(c[1] for c in p)/4
        o.append(poly(toward(p,mx,my,gap),mix('#0d0a1a',ramp(stops,(r/far)**.6),.16+.7*arm*(.55+.45*spark)+.14*spark)))
    return o
def sunflower():
    """A sunflower head: each shape is turned by the golden angle from the one before, and arms appear by themselves."""
    seed(13); cx,cy=W*random.uniform(.34,.66),H*random.uniform(.38,.62); far=math.hypot(max(cx,W-cx),max(cy,H-cy))+60; stops=cols('#ffd166','#ff7a18','#f107a3','#7b2ff7','#2b2a8c')
    size,grow,arms,fill=vary(14,8,24),vary(.6,.52,.66),WILD.choice([1,2,3,5]) if WILD else 3,vary(.72,.6,.85); golden=math.pi*(3-math.sqrt(5)); o=[]; k=1
    while size*k**grow<far:
        r,a,spark=size*k**grow,k*golden,random.random(); s=r*math.sqrt(2*math.pi*grow/k); arm=.5+.5*math.cos(2*math.pi*arms*(8*k%21)/21); x,y=cx+r*math.cos(a),cy+r*math.sin(a); k+=1
        if not(-s<x<W+s and -s<y<H+s): continue
        c=mix('#0d0a1a',ramp(stops,r/far),.16+.7*arm*(.55+.45*spark)+.14*spark); t=a+math.pi/2
        o.append(poly([(x+(p*math.cos(t)-q*math.sin(t))*s*fill,y+(p*math.sin(t)+q*math.cos(t))*s*fill) for p,q in SHAPES['diamond']],c))
    return o
def cymatics():
    """A vibrating surface: a square metal plate or a round dish of water. Grains scattered over it slide until
    they reach a line that stays still, the way sand does on a Chladni plate."""
    seed(5); stops=cols('#fff3c4','#f6c667','#4fd1c5','#3b82f6','#312e81'); bg='#070b14'; cx,cy,far=W/2,H/2,math.hypot(W,H)/2; waves=[]
    if random.random()<.5:
        side=H*random.uniform(.8,1.1)*vary(1,.5,1.6)
        for strength in (1,random.uniform(.25,.6)):
            n,m=random.sample(range(2,10),2); sign=random.choice([-1,1]) # cos a * cos b is half of cos(a+b) + cos(a-b)
            waves+=[(strength*s/2,math.pi*a/side,math.pi*b*q/side) for a,b,s in ((n,m,1),(m,n,sign)) for q in (1,-1)]
    else:
        fold,rate=random.choice([5,6,7,8,9,10,12]),2*math.pi/random.uniform(95,190)*vary(1,.6,1.5)
        for strength,k,turn in ((1,rate,0),(random.uniform(.3,.9),rate*random.uniform(.38,.64),math.pi/fold)):
            waves+=[(strength/fold*2,k*math.cos(a),k*math.sin(a)) for j in range(fold) for a in [2*math.pi*j/fold+turn-math.pi/2]]
    top=sum(abs(s) for s,*_ in waves); quick=max(math.hypot(a,b) for _,a,b in waves); g,fat=vary(13,9,24),vary(1,.7,1.3); grid={}; o=[]
    def field(x,y):
        f=gx=gy=0
        for s,a,b in waves: v=a*(x-cx)+b*(y-cy); n=s*math.sin(v); f+=s*math.cos(v); gx-=a*n; gy-=b*n
        return f,gx,gy
    out=lambda x,y: math.hypot(x-cx,y-cy)/far; dx,dy=24*math.sqrt(3),36
    for j in range(-1,int(H/dy)+2):
        for i in range(-1,int(W/dx)+2):
            x,y=(i+j%2/2)*dx,j*dy; f=abs(field(x,y)[0])/top; o.append(poly([(x+23.2*a,y+23.2*b) for a,b in SHAPES['hexagon']],mix(bg,ramp(stops,.25+.75*out(x,y)),.04+.5*f)))
    for j in range(int(H/g)+2):
        for i in range(int(W/g)+2):
            x,y=(i+random.random()-.5)*g,(j+random.random()-.5)*g; spark=random.random()
            for _ in range(7): # slide straight toward the nearest still line
                f,gx,gy=field(x,y); d=gx*gx+gy*gy+1e-12; k=f/d; far_=abs(k)*math.sqrt(d)
                if far_>g*2: k*=g*2/far_
                x,y=x-k*gx,y-k*gy
            f,gx,gy=field(x,y)
            if abs(f)>.02*top or not(-g<x<W+g and -g<y<H+g): continue
            size=g*(.62+1.1*min(1,math.hypot(gx,gy)/(top*quick)*1.6))/2; c,l=int(x//g),int(y//g)
            if any(math.hypot(x-a,y-b)<g*.82 for u in(-1,0,1) for v in(-1,0,1) for a,b in grid.get((c+u,l+v),())): continue
            grid.setdefault((c,l),[]).append((x,y)); p=[(x+a*size*fat,y+b*size*fat) for a,b in SHAPES['circle']]
            o.append(poly(p,mix(bg,ramp(stops,out(x,y)),.5+.5*spark)))
    return o
def strike(x,y,turn,step,n,w,depth,out):
    """One bolt, walking in jagged steps, with branches that split off and die out. Branches come first in out, so the bolt lies on top."""
    pts,bend=[(x,y)],0
    for k in range(n):
        bend=bend*.55+random.uniform(-.6,.6); t=turn+bend; d=step*random.uniform(.45,1.25)
        x,y=x+math.cos(t)*d,y+math.sin(t)*d; pts.append((x,y))
        if depth<2 and random.random()<(.2,.11)[depth]:
            strike(x,y,turn+random.choice((-1,1))*random.uniform(.4,1),step*.75,int((n-k)*random.uniform(.2,.5))+3,w*.55,depth+1,out)
        if y>H+step: break
    out.append((pts,w,depth))
def storm():
    """Bolts from the clouds to the ground, a few flashing sideways through the clouds, and the sky lit around them."""
    seed(41); stops=cols('#f0f6ff','#9ad7ff','#7c8cff','#b26bff','#ff6bd6'); n=int(vary(3,1,6)); step=H/vary(30,16,52); bolts=[]
    for k in range(n): # cloud to ground
        out=[]; strike(W*(k+random.uniform(.2,.8))/n,-step,math.pi/2,step,int(H/step*2),4.5,0,out); bolts.append((out,1))
    for k in range(2): # cloud to cloud, dimmer
        out=[]; left=random.random()<.5; strike(random.uniform(.1,.9)*W,H*random.uniform(.05,.3),0 if left else math.pi,step*.8,int(random.uniform(8,16)),2.6,1,out); bolts.append((out,.8))
    return bolts,stops
def lightning():
    bolts,stops=storm(); sky=[(0,'#1b1838',1),(.45,'#0b0a1c',1),(1,'#05050d',1)]
    o=['<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'+''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c,_ in sky)+'</linearGradient>']
    for k,(out,f) in enumerate(bolts): # each strike lights the cloud it came from
        x,y=out[-1][0][0]; o.append(f'<radialGradient id="lit{k}" gradientUnits="userSpaceOnUse" cx="{x:.1f}" cy="{max(0,y):.1f}" r="{H*.55*f:.1f}"><stop offset="0" stop-color="{ramp(stops,x/W*.6+.2)}" stop-opacity="{.22*f:.2f}"/><stop offset="1" stop-color="{stops[-1]}" stop-opacity="0"/></radialGradient>')
    o+=['</defs>',f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']+[f'<rect width="{W}" height="{H}" fill="url(#lit{k})"/>' for k in range(len(bolts))]
    for out,f in bolts:
        for pts,w,depth in out:
            c=mix('#05050d',ramp(stops,pts[0][0]/W*.75+depth*.12),f*(1,.8,.62)[depth])
            for wide,op in ((9,.05),(4.5,.1),(2.2,.28)): o.append(line(pts,c,w*wide,op))
            o.append(line(pts,mix(c,'#ffffff',.55*f),w))
    return o
def dies():
    """A wafer and the grid of dies printed on it: (whole, x0, y0, x1, y1, spark, bad), with its center, radius and colors.
    Dies near the rim are cut off by it; a few whole ones are inked as rejects."""
    seed(61); R=H*vary(.46,.3,1.1); cx,cy=W*random.uniform(.4,.6),H*random.uniform(.49,.51)
    dw=vary(21,14,70); dh=dw*random.uniform(.72,.95); gap=max(2,dw*.07); ox,oy=random.random(),random.random()
    turn,tilt,off=random.uniform(0,2*math.pi),random.uniform(-2.5,-1.9),random.uniform(-.35,.15); out=[]
    for j in range(-int(R/dh)-2,int(R/dh)+3):
        for i in range(-int(R/dw)-2,int(R/dw)+3):
            x0,y0=cx+(i-ox)*dw+gap/2,cy+(j-oy)*dh+gap/2; x1,y1=x0+dw-gap,y0+dh-gap
            if math.hypot(min(max(cx,x0),x1)-cx,min(max(cy,y0),y1)-cy)>=R: continue
            whole=all(math.hypot(x-cx,y-cy)<R*.97 for x in(x0,x1) for y in(y0,y1)); spark=random.random(); bad=random.random()<.05
            out.append((whole,x0,y0,x1,y1,spark,bad and whole))
    return out,(cx,cy,R),(turn,tilt,off)
def wafer():
    """A silicon wafer under a lamp: its thin films shine in bands of color, and a stripe of light crosses it."""
    out,(cx,cy,R),(turn,tilt,off)=dies(); stops=cols('#22d3ee','#3b82f6','#8b5cf6','#ec4899','#f59e0b'); base,bg='#121722','#05070b'
    def tint(x,y,spark):
        u,v=(x-cx)/R,(y-cy)/R; t=.5+.5*math.sin(math.atan2(v,u)+2.4*math.hypot(u,v)+turn); band=math.exp(-((u*math.cos(tilt)+v*math.sin(tilt))-off)**2*5)
        return mix(base,ramp(stops,t),.16+.62*band+.08*spark)
    o=[f'<defs><clipPath id="disc"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}"/></clipPath></defs>',f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="{base}"/>','<g clip-path="url(#disc)">']
    for whole,x0,y0,x1,y1,spark,bad in out:
        c=tint((x0+x1)/2,(y0+y1)/2,spark); w,h=x1-x0,y1-y0
        rect=lambda a,b,p,q,f: poly([(a,b),(p,b),(p,q),(a,q)],f)
        if not whole: o.append(rect(x0,y0,x1,y1,mix(base,c,.45))); continue
        o.append(rect(x0,y0,x1,y1,c)); o.append(rect(x0+w*.2,y0+h*.22,x1-w*.2,y1-h*.22,mix(c,base,.4)))
        s,pad=w*.06,'#%02x%02x%02x'%tuple(min(255,round(int(c[i:i+2],16)*1.5+10)) for i in(1,3,5)) # brighter than the die
        for k in range(5): # bond pads around the edge
            x=x0+w*(.14+.72*k/4); o+=[rect(x-s/2,y0+h*.06,x+s/2,y0+h*.06+s,pad),rect(x-s/2,y1-h*.06-s,x+s/2,y1-h*.06,pad)]
        for k in range(1,4):
            y=y0+h*(.14+.72*k/4); o+=[rect(x0+w*.05,y-s/2,x0+w*.05+s,y+s/2,pad),rect(x1-w*.05-s,y-s/2,x1-w*.05,y+s/2,pad)]
        if bad: o.append(f'<circle cx="{(x0+x1)/2:.1f}" cy="{(y0+y1)/2:.1f}" r="{h*.16:.1f}" fill="#0a0c10"/>')
    n=R*.03 # the notch that marks the crystal's direction
    o+=['</g>',f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R-1:.1f}" fill="none" stroke="{mix(base,stops[1],.5)}" stroke-width="2"/>',poly([(cx-n,cy+R+2),(cx,cy+R-n*1.3),(cx+n,cy+R+2)],bg)]
    return o
def moire_poles(standard,rand,w,h):
    """Two poles, how many rays each sends out (even: half are lit), and where each fan of rays starts turning.
    The standard one has the poles side by side in the middle."""
    if standard: return (w*.4,h*.5),(w*.6,h*.5),180,0.0,0.0
    mx,my=w*rand.uniform(.4,.6),h*rand.uniform(.4,.6); d=w*rand.uniform(.06,.16); t=rand.uniform(-.35,.35); n=2*rand.randint(60,110)
    return (mx-d*math.cos(t),my-d*math.sin(t)),(mx+d*math.cos(t),my+d*math.sin(t)),n,rand.random(),rand.random()
def moire_wedge(c,n,spin,k,far):
    """Lit ray k of a pole: a thin wedge reaching past the picture."""
    a0,a1=2*math.pi*(k+2*spin)/n,2*math.pi*(k+1+2*spin)/n
    return [c,(c[0]+far*math.cos(a0),c[1]+far*math.sin(a0)),(c[0]+far*math.cos(a1),c[1]+far*math.sin(a1))]
def moire_sides(p1,p2,w,h):
    """The line through both poles splits the picture: north above it, south below. Returns a point on it, the direction
    toward the south side, and how far the farthest corner is from it."""
    mx,my=(p1[0]+p2[0])/2,(p1[1]+p2[1])/2; ux,uy=p2[0]-p1[0],p2[1]-p1[1]; l=math.hypot(ux,uy); vx,vy=-uy/l,ux/l
    if vy<0: vx,vy=-vx,-vy
    reach=max(1,max((x-mx)*vx+(y-my)*vy for x in (0,w) for y in (0,h)))
    return (mx,my),(vx,vy),reach
def moire():
    """Two magnetic poles: each sends out a fan of straight rays, and only where one fan's rays cross the other's gaps is lit,
    so the crossings make a moire of diamonds and ripples. North of the poles is one color, south a fade between two more."""
    seed(1); c=cols('#ff2a6d','#00b5b8','#0076f7'); north,south,deep=c[0],c[1%len(c)],c[2%len(c)]
    p1,p2,n,s1,s2=moire_poles(SEED is None and WILD is None,random,W,H)
    n=2*round(vary(n/2,30,140)); far=math.hypot(W,H)*2
    path=''.join('M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in moire_wedge(p,n,s,k,far))+'Z' for p,s in ((p1,s1),(p2,s2)) for k in range(0,n,2))
    (mx,my),(vx,vy),reach=moire_sides(p1,p2,W,H); ux,uy=vy,-vx
    side=lambda sgn:' '.join(f'{mx+a*ux*far+b*vx*far:.1f},{my+a*uy*far+b*vy*far:.1f}' for a,b in ((-1,0),(1,0),(1,sgn),(-1,sgn)))
    return [f'<defs><clipPath id="tn"><polygon points="{side(-1)}"/></clipPath><clipPath id="ts"><polygon points="{side(1)}"/></clipPath>'
            f'<linearGradient id="tg" gradientUnits="userSpaceOnUse" x1="{mx:.1f}" y1="{my:.1f}" x2="{mx+vx*reach:.1f}" y2="{my+vy*reach:.1f}">'
            f'<stop offset="0" stop-color="{south}"/><stop offset="1" stop-color="{deep}"/></linearGradient></defs>',
            f'<path d="{path}" fill="{north}" fill-rule="evenodd" clip-path="url(#tn)"/>',
            f'<path d="{path}" fill="url(#tg)" fill-rule="evenodd" clip-path="url(#ts)"/>']
PATTERNS=[('lowpoly-neon','#0a0614',lambda:lowpoly(['#0a0614','#1d1145','#5b1a7a','#b3246f','#1b6f9c'],2)),
('iso-cubes','#0b0d14',cubes),('hex-grid','#0a0f14',hexes),('circuit','#08130f',circuit),
('nord-peaks','#2e3440',peaks),('gruvbox-truchet','#1d2021',truchet),('linux-triangles','#1a0f19',tri),
('digital-rain','#020806',rain),('circuit-traces','#08130f',traces),('spirals','#0d0a1a',spirals),('sunflower','#0d0a1a',sunflower),('cymatics','#070b14',cymatics),
('lightning','#05050d',lightning),('silicon-wafer','#05070b',wafer),('moire','#0d0221',moire)]
NAMES=[p[0] for p in PATTERNS]
# ---- Building from parts ------------------------------------------------------------------
# A template (templates/) gives a background and a list of places; atomic parts (assets/) fill them.
TEXT_RAMP=' .,:;-~=+*ox%#&@'
def load_parts():
    """Pillow and the two folders are only needed here, so plain pictures work without them."""
    global copy,Image,ImageChops,ImageDraw,ImageFilter,ImageFont,ASSETS,TEMPLATES,BLACK,Run,area,tone,LOOP
    import copy
    from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageFont
    import assets,templates
    from assets.base import BLACK,Run,area,tone
    from templates.base import LOOP
    ASSETS,TEMPLATES=assets.catalog(),templates.catalog()
TEXT_FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def mix_to(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def beads(slot, size):
    """A path, as a row of places for parts that are not paths themselves."""
    p, gap = slot.path, size * 2.1
    total = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
    n = max(1, round(total / gap)); want, run, k = [(v + .5) * total / n for v in range(n)], 0, 0
    for a, b in zip(p, p[1:]):
        d = math.dist(a, b)
        while k < n and want[k] <= run + d and d:
            f = (want[k] - run) / d; k += 1
            s = copy.copy(slot)
            s.x, s.y, s.r, s.path, s.corners = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, size, None, None
            s.turn, s.unit = math.atan2(b[1] - a[1], b[0] - a[0]), None
            yield s
        run += d

def fills(slot, cls):
    """Whether this part covers the slot's cell exactly, so nothing shows around it."""
    n = len(slot.corners)
    return cls.name == 'slab' or getattr(cls, 'fills', False) and len(cls.outline) == n or cls.name == 'cube' and n == 6

def tile(slot, template):
    """A plain, dimmer copy of the cell, for a part that does not fill it to stand on."""
    back = copy.copy(slot); back.role, back.color, back.height, back.glow = template.back_role, mix_to(slot.color, template.ground, template.back_dim), 0, 0.0
    return back

def fit(slot, cls):
    """The slot, resized so this part stays inside the cell. None if the part fills the cell exactly."""
    c, n = slot.corners, len(slot.corners)
    if fills(slot, cls): return None
    x, y = (sum(v) / n for v in zip(*c)); edges = []
    for (ax, ay), (bx, by) in zip(c, c[1:] + c[:1]):
        d = math.hypot(bx - ax, by - ay); nx, ny = (by - ay) / d, (ax - bx) / d
        e = nx * (ax - x) + ny * (ay - y); edges.append((nx, ny, e) if e > 0 else (-nx, -ny, -e))
    s = copy.copy(slot); s.x, s.y, s.corners = x, y, None
    s.r = min(e for *_, e in edges) * (.7 if issubclass(cls, Run) else .96)
    if getattr(cls, 'outline', None):
        k, m = math.cos(s.turn), math.sin(s.turn)
        out = [(a * k - b * m, a * m + b * k) for a, b in cls.outline]
        s.r = .96 * min(e / max(nx * a + ny * b for a, b in out) for nx, ny, e in edges)
    s.height = min(s.height, s.r * .5)
    return s

def spread(chosen, template):
    """Parts that span several places: keep the most colorful of them that have room, and drop the rest."""
    put, drop = {}, set()
    big = [(k, s, c) for k, (s, c) in enumerate(chosen) if c.span and not s.path and not s.unit]
    for k, s, c in sorted(big, key=lambda v: min(v[1].color) - max(v[1].color)):
        z = template.SIZE[s.layer]
        r = 75 * z if template.back_role == 'ground' else min(max(s.r * c.span, 120 * z), 200 * z)
        near = put.setdefault((s.layer, s.role), {}); i, j = int(s.x // (2 * r)), int(s.y // r)
        if any(abs(x - s.x) < 2 * r and abs(y - s.y) < r * 1.05 for a in (-1, 0, 1) for b in (-2, -1, 0, 1, 2) for x, y in near.get((i + a, j + b), ())): drop.add(k); continue
        near.setdefault((i, j), []).append((s.x, s.y))
        s = copy.copy(s); s.r, s.turn, s.corners = r, 0, None
        chosen[k] = s, c
    return [v for k, v in enumerate(chosen) if k not in drop]

class Scene:
    """A template whose slots have been filled with assets."""
    def __init__(self, template, swaps, layers=None):
        self.t, self.items, pick = template, [], random.Random('mix')
        roles = {s.role for s in template.slots}; main = 'main' if 'main' in roles else 'wire'
        chosen = []
        for s in template.slots:
            names = layers[s.layer] if layers and s.role == main and layers[s.layer] != ['own'] else swaps.get(s.role) or [s.asset]
            cls = ASSETS[pick.choice(names)]
            # a part that does not fill its cell stands on a tile that does, so the cells still cover the picture
            if not template.share and s.corners and not fills(s, cls): chosen.append((tile(s, template), ASSETS['slab']))
            chosen.append((s, cls))
        if not template.share: chosen = spread(chosen, template)
        for s, cls in chosen:
            small = template.share and s.cell is not None and s.corners and fit(s, cls)
            if small: self.items += [ASSETS['slab'](tile(s, template)), cls(small)]   # with equal shares, the part shrinks to fit too
            elif s.path and not issubclass(cls, Run): self.items += [cls(b) for b in beads(s, max(s.width * 1.6, min(s.r, 9 * s.width) * .45))]
            else: self.items.append(cls(s))
        w, a = template.w, math.radians(template.pitch)
        self.c, self.s, self.dist = math.cos(a), math.sin(a), w * 1.5
        self.kept = {}                       # what each part looked like last time, in case it has not moved

    def project(self, p):
        t = self.t
        if not t.pitch: return p[0], p[1] - p[2] * t.lean
        x, y = p[0] - t.w / 2, p[1] - t.h / 2
        k = self.dist / (self.dist - p[2] * self.c - y * self.s) * 1.05
        return t.w / 2 + x * k, t.h / 2 + (y * self.c - p[2] * self.s) * k

    def shapes(self, time, layer=None):
        t, lean, flat, kept = self.t, self.t.lean, not self.t.pitch, self.kept
        for k, item in enumerate(self.items):
            s = item.slot
            if layer is not None and s.layer != layer: continue
            if not s.path and not s.corners:
                x, y = self.project((s.x, s.y, 0)); m = s.r * 3 + s.height
                if not (-m < x < t.w + m and -m < y < t.h + m): continue
            pose = t.pose(s, time)
            if s.move: pose.light *= 1 + .3 * s.move * math.sin(4 * math.pi * time / LOOP)
            if t.flat: pose.lift = pose.tx = pose.ty = 0
            if t.share: pose.lift = 0        # nothing may move out of its cell
            now, (last, out) = (pose.lift, pose.tx, pose.ty, pose.light, pose.turn), kept.get(k, (None, None))
            if now != last:
                out = []
                for kind, pts, a, b in item.shapes(pose):
                    q = [(x, y - z * lean) for x, y, z in pts] if flat else [self.project(p) for p in pts]
                    if kind == 'face' and not b and area(q) <= 0: continue        # a side facing away
                    out.append((kind, q, a, b, s))
                if t.flat and s.edge and hasattr(item, 'base') and s.role not in ('tile', 'ground'):
                    ring = [self.project((x, y, 0)) for x, y in item.base]
                    out.append(('line', ring + ring[:2], 1.6 * t.SIZE[s.layer], tuple(v * pose.light for v in s.edge), s))
                kept[k] = now, out
            yield from out

def whole(c): return tuple(max(0, min(255, int(v))) for v in c)

def by_channel(img, job):
    """The same as job(img), one color channel to a core. Pillow lets go of Python while it filters and resizes."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as pool: return Image.merge(img.mode, list(pool.map(job, img.split())))

def picture(sc, time, size, smooth=2):
    t, W, H = sc.t, size[0] * smooth, size[1] * smooth
    k, img = W / t.w, sc.t.paint((W, H))
    deepest = max((i.slot.layer for i in sc.items), default=0)
    for layer in sorted({i.slot.layer for i in sc.items}, reverse=True):
        everything = list(sc.shapes(time, layer))
        soft = t.blur[layer - 1] * H if layer and layer <= len(t.blur) else 0
        tiles = [x for x in everything if x[-1].role == 'tile']
        for shapes in ([tiles, [x for x in everything if x[-1].role != 'tile']] if tiles else [everything]): # tiles lie under the rest
            if t.shadows and not layer or t.deep:          # what stands up casts a shadow, and what glows spills light
                small = (W // 4, H // 4); f = k / 4
                dark, glow = Image.new('L', small, 0), Image.new('RGB', small, 0)
                dd, dg = ImageDraw.Draw(dark), ImageDraw.Draw(glow)
                for sh in shapes:
                    s = sh[-1]; o = s.height * .7 + t.deep * t.SIZE[layer] * (layer < deepest)
                    if sh[0] == 'line':
                        if t.casts: dd.line([((x + o) * f, (y + o * 1.6) * f) for x, y in sh[1]], 170, max(1, round(sh[2] * 1.4 * f)))
                        if s.glow and t.shadows: dg.line([(x * f, y * f) for x, y in sh[1]], whole(v * .3 for v in s.color), max(1, round(sh[2] * 4 * f)))
                    else:
                        if t.casts: dd.polygon([((x + o) * f, (y + o * 1.6) * f) for x, y in sh[1]], 190)
                        if s.glow and t.shadows: dg.polygon([(x * f, y * f) for x, y in sh[1]], whole(v * .3 for v in s.color))
                dark = dark.filter(ImageFilter.GaussianBlur(t.h * .004 * f)).resize((W, H)); glow = glow.filter(ImageFilter.GaussianBlur(t.h * .009 * f)).resize((W, H))
                img.paste(BLACK, (0, 0), dark); img = ImageChops.screen(img, glow)
            d = ImageDraw.Draw(img)
            if t.share:                      # equal cells round to hairline cracks: color the seams first, then cover them
                for kind, q, a, b, _ in shapes:
                    if kind == 'face': d.line([(x * k, y * k) for x, y in q + q[:1]], whole(tone(a)), 3)
            for kind, q, a, b, _ in shapes:
                pts = [(x * k, y * k) for x, y in q]
                if kind == 'face': d.polygon(pts, whole(tone(a)))
                else: d.line(pts, whole(b), max(1, round(a * k)), joint='curve')
        if soft: img = Image.blend(by_channel(img, lambda c: c.filter(ImageFilter.GaussianBlur(soft))), Image.new('RGB', img.size, whole(t.ground)), .15)
    img = t.finish(img)
    return by_channel(img, lambda c: c.resize(size, Image.LANCZOS)) if smooth > 1 else img

def ink(c): return whole(v * 1.35 + 10 for v in c)
def stroke(a, b, kx, ky):
    dx, dy = (b[0] - a[0]) * kx * 7, (b[1] - a[1]) * ky * 12
    return '-' if abs(dy) < abs(dx) * .4 else '|' if abs(dx) < abs(dy) * .4 else '/' if dx * dy < 0 else '\\'

def grid(sc, time, cols, rows):
    """Characters and colors: ends fill by brightness, sides and lines use a stroke along them."""
    kx, ky = cols / sc.t.w, rows / sc.t.h
    ids = Image.new('I', (cols, rows), 0); d, seen = ImageDraw.Draw(ids), [(' ', BLACK)]
    for kind, q, a, b, s in sc.shapes(time):
        pts = [(x * kx - .5, y * ky - .5) for x, y in q]
        if kind == 'face':
            d.polygon(pts, len(seen)); seen.append((q, a, b))
        else:
            if max(b) < 24: continue
            for u, v, m, n in zip(q, q[1:], pts, pts[1:]): d.line([m, n], len(seen)); seen.append((u, v, b, None))
    def look(v):                             # only for the shapes that ended up showing
        if len(v) == 2: return v
        if len(v) == 4: return stroke(v[0], v[1], kx, ky), whole(v[2])
        q, a, b = v; c = whole(tone(a)); lum = (.3 * c[0] + .59 * c[1] + .11 * c[2]) / 190
        return TEXT_RAMP[min(15, int(lum ** .7 * 16))] if b else stroke(q[0], q[1], kx, ky) if max(c) > 34 else ' ', c
    px = ids.load()
    found = [[px[x, y] for x in range(cols)] for y in range(rows)]
    show = {i: look(seen[i]) for i in {i for row in found for i in row}}
    return [[show[i] for i in row] for row in found]

def text_picture(sc, time, size, cw):
    ch = cw * 12 // 7; font = ImageFont.truetype(TEXT_FONT, cw * 1.6)
    img = Image.new('RGB', size, whole(v * .5 for v in sc.t.ground)); d = ImageDraw.Draw(img)
    for r, row in enumerate(grid(sc, time, size[0] // cw + 1, size[1] // ch + 1)):
        for k, (g, c) in enumerate(row):
            if g != ' ': d.text((k * cw, r * ch), g, ink(c), font)
    return img

# ---- Drawing: what the menu asks for ------------------------------------------------------
HERE=os.path.dirname(os.path.realpath(__file__))
class Problem(Exception):
    """Something in the choices that cannot be drawn; the menu shows the message."""
class Exists(Exception):
    """The pictures would overwrite these files."""
class Choices:
    """Everything the menu sets. Flat pictures use the first block; building from parts adds the second."""
    def __init__(s):
        s.templates=[]                        # empty means all of them
        s.size=None; s.seed=None; s.random=False; s.wild=False; s.scale=None; s.colors=None
        s.out=None; s.force=False
        s.from_parts=False
        s.asset=[]                            # NAME, NAME,NAME or ROLE=NAME,... as the filename spells them
        s.layer=[]                            # back to front, each NAME,NAME or own
        s.cymatics=None; s.proportional=False; s.ascii=False
    def names(s): return s.templates or NAMES
def check_size(v):
    m=re.fullmatch(r'\s*(\d{1,5})\s*[xX]\s*(\d{1,5})\s*',v)
    if not m: raise Problem('use WIDTHxHEIGHT, such as 3840x2160')
    w,h=int(m[1]),int(m[2])
    if not (64<=w<=16384 and 64<=h<=16384): raise Problem('each side must be 64 to 16384')
    return w,h
def check_scale(v):
    try: f=float(v)
    except ValueError: f=0
    if not .25<=f<=20: raise Problem('the scale must be a number from 0.25 to 20')
    return f
def check_colors(v):
    c=[x.strip() for x in v.replace(' ',',').split(',') if x.strip()]
    c=[x if x.startswith('#') else '#'+x for x in c]
    if not c or not all(re.fullmatch(r'#[0-9a-fA-F]{6}',x) for x in c): raise Problem('use hex colors, such as #0f2027, #2c5364')
    return c
def main_role(roles): return 'main' if 'main' in roles else 'wire'
def roles_of(n): return list(dict.fromkeys(s.role for s in TEMPLATES[n](300,200).slots)) # every size has the same roles
def swaps_for(names,parts):
    """Turn asset values into {template: {role: [assets]}}, checking every name."""
    swaps={n:{} for n in names}
    for n in names:
        roles=set(roles_of(n))
        for x in parts:
            role,_,list_=x.rpartition('='); role=role or main_role(roles); list_=[p.strip() for p in list_.split(',')]
            if role not in roles: raise Problem(f'{n} has no role "{role}" (it has: {", ".join(sorted(roles))})')
            for p in list_:
                if p not in ASSETS: raise Problem(f'no part "{p}"')
            swaps[n][role]=list_
    return swaps
def draw(v,log=print):
    """Draw the chosen templates into the output folder, flat or from parts. Returns the files written."""
    v=copy_of(v); out=os.path.expanduser(v.out) if v.out else os.path.join(HERE,'generated')
    return build(v,v.names(),out,log) if v.from_parts else flat(v,v.names(),out,log)
def copy_of(v):
    c=Choices(); c.__dict__.update({k:(list(x) if isinstance(x,list) else x) for k,x in v.__dict__.items()}); return c
def pick_seed(v,log):
    if v.random or (v.wild and v.seed is None): v.seed=random.SystemRandom().randrange(10**9); log(f'seed: {v.seed}')
def refuse_old(paths,force):
    old=[p for p in paths if os.path.exists(p)]
    if old and not force: raise Exists(old)
def build(v,names,out,log=print):
    """Draw the named templates from parts."""
    load_parts()
    w,h=v.size or (2508,1174); scale=v.scale or 1; swaps=swaps_for(names,v.asset)
    th=1174/scale; tw=th*w/h # parts keep their size compared with the picture, whatever its size
    if tw*th>16384*8192: raise Problem('that is too many shapes to draw; use a larger scale')
    if v.wild: raise Problem('a wild layout does not work when building from parts yet')
    if len(v.layer)>3: raise Problem('three layers at most')
    layers=[[p.strip() for p in x.split(',')] for x in reversed(v.layer)] # front first, as slots count them
    for l in layers:
        for p in l:
            if p not in ASSETS and l!=['own']: raise Problem(f'no part "{p}" for a layer')
    if layers and any('=' not in x or x.startswith('main=') for x in v.asset): raise Problem('layers name the parts themselves; with layers, swap only another role, such as via=star')
    tag=''.join('-'+x.replace('=','-').replace(',','-').replace(' ','') for x in v.asset)+f'-{w}x{h}'+('-seed{}' if v.seed is not None or v.random else '')+(f'-x{scale:g}' if scale!=1 else '')+('-'+'-'.join(c[1:] for c in v.colors[:4]) if v.colors else '')+(''.join('-layer-'+x.replace(',','-').replace(' ','') for x in v.layer))+(f'-cymatics{v.cymatics}' if v.cymatics is not None else '')+('-proportional' if v.proportional else '')+('-ascii' if v.ascii else '')+'-model.png'
    if not v.random: refuse_old([os.path.join(out,n+tag.format(v.seed)) for n in names],v.force)
    pick_seed(v,log); tag=tag.format(v.seed)
    def scene(n):
        own=v.cymatics is not None and n=='cymatics' # that template already is a sound, so the number picks which
        t=TEMPLATES[n](tw,th,v.cymatics if own else v.seed,v.colors)
        if v.proportional:
            try: t.proportional()
            except NotImplementedError: raise Problem(f'{n} cannot be divided into equal shares yet')
            log(f'{n}: {t.share} equal parts, 1/{t.share} of the picture each')
        if layers: t.layers(len(layers))
        if v.cymatics is not None and not own: t.vibrate(v.cymatics)
        if layers: t.flatten()
        return Scene(t,swaps[n],layers)
    os.makedirs(out,exist_ok=True); done=[]
    for n in names:
        p=os.path.join(out,n+tag); sc=scene(n)
        (text_picture(sc,0,(w,h),8) if v.ascii else picture(sc,0,(w,h))).save(p)
        log(p); done.append(p)
    return done
def flat(v,names,out,log=print,stock=False):
    """Draw the named templates the original way, as SVG. With stock, redraw the standard set and contact sheet."""
    global W,H,SEED,COLORS,WILD,ANGLE
    w,h=v.size or (2508,1174); scale=v.scale or 1
    W,H=(w/scale,h/scale) if scale!=1 else (w,h)
    if W*H>16384*8192: raise Problem('that is too many shapes to draw; use a smaller size or a larger scale')
    tag=f'-{w}x{h}'+('-seed{}' if v.seed is not None or v.random or v.wild else '')+('-wild' if v.wild else '')+(f'-x{scale:g}' if scale!=1 else '')+('-'+'-'.join(c[1:] for c in v.colors[:4]) if v.colors else '')
    def jobs(seed): return [(k,name,bg,f,os.path.join(out,f'{k:02d}-{name}.png' if stock else f'{name}{tag.format(seed)}.png')) for k,(name,bg,f) in enumerate(PATTERNS,1) if name in names]
    if not stock and not v.random and not (v.wild and v.seed is None): refuse_old([p for *_,p in jobs(v.seed)],v.force)
    pick_seed(v,log); SEED,COLORS,WILD,ANGLE=v.seed,v.colors,None,None
    import gi
    gi.require_version("GdkPixbuf","2.0")
    from gi.repository import GdkPixbuf
    os.makedirs(out,exist_ok=True); tiles=[]
    for k,name,bg,f,p in jobs(v.seed):
        if v.wild: WILD=wild_random(name); ANGLE=WILD.uniform(0,2*math.pi)
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{bg}"/>{"".join(f())}</svg>'
        l=GdkPixbuf.PixbufLoader.new_with_type('svg'); l.write(svg.encode()); l.close()
        l.get_pixbuf().savev(p,'png',[],[]); tiles.append((f'{k} {name}',p)); log(p)
    if stock:
        from PIL import Image, ImageDraw, ImageFont
        sheet=Image.new('RGB',(1640,(len(tiles)+1)//2*424),'#0a0614'); d=ImageDraw.Draw(sheet); font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',20)
        for k,(t,p) in enumerate(tiles):
            im=Image.open(p).convert('RGB').resize((812,380),Image.LANCZOS); x,y=4+(k%2)*820,4+(k//2)*424; sheet.paste(im,(x,y)); d.text((x+6,y+386),t,fill='#39ff88',font=font)
        p=os.path.join(out,'contact-sheet.png'); sheet.save(p); log(p)
    return [p for *_,p in jobs(v.seed)]
def redraw_stock(log=print):
    """Redraw the published pictures in backgrounds/, overwriting them."""
    return flat(Choices(),NAMES,os.path.join(HERE,'backgrounds'),log,stock=True)

# ---- The menu -----------------------------------------------------------------------------
# Arrow keys move, Enter changes a row, left and right flip a switch, q leaves. Only curses, from the standard library.
import curses
class Menu:
    def __init__(s,scr):
        s.scr,s.v,s.at,s.note,s.made=scr,Choices(),0,'',[]
        s.swaps={}                              # role: [parts], for roles other than the main one
        s.parts=[]                              # the main role's parts; empty means the template's own
        curses.curs_set(0); scr.keypad(True)
        if hasattr(curses,'set_escdelay'): curses.set_escdelay(25)   # Esc answers at once, not after curses' default second
        if curses.has_colors():
            curses.use_default_colors()
            for k,c in enumerate((curses.COLOR_GREEN,curses.COLOR_CYAN,curses.COLOR_YELLOW,curses.COLOR_RED),1): curses.init_pair(k,c,-1)
    def color(s,k,extra=0): return (curses.color_pair(k) if curses.has_colors() else 0)|extra
    # -- what each row shows, and what Enter does
    def rows(s):
        v=s.v; r=[]
        r.append(('Templates',', '.join(v.templates) if v.templates else f'all {len(NAMES)}',s.set_templates,'Which templates to draw'))
        r.append(('Drawing','from parts' if v.from_parts else 'flat',s.flip_parts,'Flat is the original look. From parts builds the template out of small models, with layers and more'))
        r.append(('Size','x'.join(map(str,v.size)) if v.size else '2508x1174',s.set_size,'Picture size in pixels, such as 3840x2160'))
        r.append(('Seed','random' if v.random else str(v.seed) if v.seed is not None else 'standard',s.set_seed,'Picks the variation. The same seed and choices give the same picture again'))
        if not v.from_parts: r.append(('Wild layout','on' if v.wild else 'off',s.flip_wild,'Also randomize shape size, layout and color direction'))
        r.append(('Shape scale',f'{v.scale:g}' if v.scale else '1',s.set_scale,'Bigger than 1 makes the shapes bigger and fewer'))
        r.append(('Colors',', '.join(v.colors) if v.colors else "the template's own",s.set_colors,'Your own palette, as hex colors; the dark background usually stays'))
        if v.from_parts:
            r.append(('Parts','set by the layers' if v.layer else ', '.join(s.parts) if s.parts else "the template's own",s.set_parts,'The parts that fill the template; pick several to mix them'))
            r.append(('Swap a role',', '.join(f'{k}={"+".join(p)}' for k,p in s.swaps.items()) or 'none',s.set_swaps,'Put another part in one kind of place, such as star in place of vias'))
            r.append(('Layers',' / '.join(x.replace(',','+') for x in v.layer) if v.layer else 'none',s.set_layers,'Up to three layers of depth, back to front; back layers are smaller and hazier'))
            r.append(('Cymatics',f'sound {v.cymatics}' if v.cymatics is not None else 'off',s.set_cymatics,'Vibrate the template: parts on the still lines of a standing wave light up'))
            r.append(('Proportional','on' if v.proportional else 'off',s.flip_proportional,'Divide the picture into equal shares, one part in each'))
            r.append(('Text characters','on' if v.ascii else 'off',s.flip_ascii,'Draw the picture with text characters'))
        r.append(('Output folder',v.out or 'generated/',s.set_out,'Where the pictures go'))
        r.append(None)
        r.append(('Draw','',s.go,'Draw the pictures'))
        r.append(('Redraw the standard set','',s.stock,'Redraw every picture in backgrounds/ and the contact sheet'))
        if v.from_parts: r.append(('Parts and roles','',s.show_parts,'Every part, and the kinds of place in each template'))
        r.append(('Quit','',None,''))
        return r
    def loop(s):
        while True:
            rows=s.rows(); live=[k for k,x in enumerate(rows) if x]; s.at=min(s.at,len(live)-1)
            s.paint(rows,live[s.at]); key=s.scr.getch(); s.note=''
            if key in (curses.KEY_UP,ord('k')): s.at=(s.at-1)%len(live)
            elif key in (curses.KEY_DOWN,ord('j'),9): s.at=(s.at+1)%len(live)
            elif key==ord('q'): return
            elif key in (10,13,32,curses.KEY_ENTER,curses.KEY_LEFT,curses.KEY_RIGHT):
                label,_,act,_=rows[live[s.at]]
                if act is None: return
                try: act()
                except Problem as e: s.note='! '+str(e)
    def paint(s,rows,here):
        scr=s.scr; scr.erase(); H,W=scr.getmaxyx()
        s.put(0,2,'Geometric Wallpapers',s.color(1,curses.A_BOLD))
        y=2
        for k,x in enumerate(rows):
            if y>=H-3: break
            if x:
                label,value,_,_=x; on=k==here
                s.put(y,2,('> ' if on else '  ')+label.ljust(24 if not value and not on else 18),curses.A_REVERSE if on else curses.A_BOLD if not value else 0)
                if value: s.put(y,22,value,s.color(2))
            y+=1
        tip=rows[here][3]
        s.put(H-2,2,s.note or tip,s.color(4 if s.note.startswith('!') else 3))
        s.put(H-1,2,'up/down move   Enter change   q quit',curses.A_DIM)
        scr.refresh()
    def put(s,y,x,text,attr=0):
        H,W=s.scr.getmaxyx()
        if 0<=y<H and x<W-1:
            try: s.scr.addnstr(y,x,text,W-1-x,attr)
            except curses.error: pass
    # -- small dialogs
    def pick(s,title,items,chosen=(),many=True,tip=''):
        """A list to pick from. With many, Space ticks and Enter accepts; otherwise Enter picks one. Esc cancels (None)."""
        ticked=[x for x in items if x in chosen]; at,top=0,0
        while True:
            scr=s.scr; scr.erase(); H,W=scr.getmaxyx(); n=max(1,H-6)
            top=min(max(top,at-n+1),at); s.put(0,2,title,s.color(1,curses.A_BOLD)); s.put(1,2,tip,s.color(3))
            for k,x in enumerate(items[top:top+n]):
                i=top+k; mark=('[x] ' if x in ticked else '[ ] ') if many else ''
                s.put(3+k,2,('> ' if i==at else '  ')+mark+x,curses.A_REVERSE if i==at else 0)
            s.put(H-1,2,('Space tick   a none   Enter accept   Esc cancel' if many else 'Enter choose   Esc cancel'),curses.A_DIM); scr.refresh()
            key=scr.getch()
            if key in (curses.KEY_UP,ord('k')): at=(at-1)%len(items)
            elif key in (curses.KEY_DOWN,ord('j')): at=(at+1)%len(items)
            elif key==curses.KEY_PPAGE: at=max(0,at-n)
            elif key==curses.KEY_NPAGE: at=min(len(items)-1,at+n)
            elif key in (27,ord('q')): return None
            elif many and key==32: x=items[at]; ticked.remove(x) if x in ticked else ticked.append(x)
            elif many and key==ord('a'): ticked=[]
            elif key in (10,13,curses.KEY_ENTER): return ticked if many else items[at]
    def ask(s,question,now=''):
        """A line of text. Esc cancels (None)."""
        text=now; curses.curs_set(1)
        try:
            while True:
                H,W=s.scr.getmaxyx(); s.scr.move(H-2,0); s.scr.clrtoeol(); s.scr.move(H-1,0); s.scr.clrtoeol()
                s.put(H-2,2,question,s.color(3)); s.put(H-1,2,'> '+text); s.scr.move(H-1,min(W-2,4+len(text))); s.scr.refresh()
                key=s.scr.get_wch()
                if key in ('\n','\r',curses.KEY_ENTER): return text.strip()
                if key=='\x1b': return None
                if key in (curses.KEY_BACKSPACE,'\x7f','\b'): text=text[:-1]
                elif isinstance(key,str) and key.isprintable(): text+=key
        finally: curses.curs_set(0)
    def yes(s,question):
        H,W=s.scr.getmaxyx(); s.scr.move(H-2,0); s.scr.clrtoeol(); s.put(H-2,2,question+' (y/n)',s.color(4,curses.A_BOLD)); s.scr.refresh()
        while True:
            k=s.scr.getch()
            if k in (ord('y'),ord('Y')): return True
            if k in (ord('n'),ord('N'),27): return False
    def page(s,title,lines,wait=True):
        """Show lines, scrolling; Esc goes back."""
        top=0
        while True:
            scr=s.scr; scr.erase(); H,W=scr.getmaxyx(); n=max(1,H-4); top=max(0,min(top,len(lines)-n))
            s.put(0,2,title,s.color(1,curses.A_BOLD))
            for k,x in enumerate(lines[top:top+n]): s.put(2+k,2,x,s.color(4) if x.startswith('!') else 0)
            if not wait: scr.refresh(); return
            s.put(H-1,2,'up/down scroll   Esc back to the menu',curses.A_DIM); scr.refresh()
            key=scr.getch()
            if key in (curses.KEY_UP,ord('k')): top-=1
            elif key in (curses.KEY_DOWN,ord('j')): top+=1
            elif key==curses.KEY_PPAGE: top-=n
            elif key==curses.KEY_NPAGE: top+=n
            elif key==27: return
    def parts_ready(s):
        try: load_parts(); return True
        except ImportError as e: raise Problem(f'building from parts needs Pillow ({e})')
    # -- rows
    def set_templates(s):
        x=s.pick('Templates',NAMES,s.v.templates,tip='Tick the ones to draw. None ticked draws all of them.')
        if x is not None: s.v.templates=x; s.swaps={k:p for k,p in s.swaps.items() if k in s.roles()}
    def flip_parts(s):
        if not s.v.from_parts: s.parts_ready()
        s.v.from_parts=not s.v.from_parts
    def set_size(s):
        x=s.ask('Size in pixels, WIDTHxHEIGHT (empty for 2508x1174):','x'.join(map(str,s.v.size)) if s.v.size else '')
        if x is not None: s.v.size=check_size(x) if x else None
    def set_seed(s):
        x=s.pick('Seed',['standard: each template\'s usual picture','random: a new one each time','a number of your own'],many=False,tip='Nearby numbers are unrelated: 43 is not a small change from 42.')
        if x is None: return
        if x.startswith('standard'): s.v.seed,s.v.random=None,False
        elif x.startswith('random'): s.v.seed,s.v.random=None,True
        else:
            n=s.ask('Seed, a whole number:',str(s.v.seed) if s.v.seed is not None else '')
            if n:
                if not n.isdigit(): raise Problem('the seed must be a whole number, such as 42')
                s.v.seed,s.v.random=int(n),False
    def flip_wild(s): s.v.wild=not s.v.wild
    def set_scale(s):
        x=s.ask('Shape scale, 0.25 to 20 (empty for 1):',f'{s.v.scale:g}' if s.v.scale else '')
        if x is not None: f=check_scale(x) if x else 1; s.v.scale=None if f==1 else f
    def set_colors(s):
        x=s.ask("Hex colors, such as #0f2027 #2c5364 #39ff88 (empty for the template's own):",' '.join(s.v.colors or []))
        if x is not None: s.v.colors=check_colors(x) if x else None
    def set_parts(s):
        if s.v.layer: raise Problem('the layers name the parts; clear the layers to choose parts here')
        x=s.pick('Parts',list(ASSETS),s.parts,tip="Tick one, or several to mix them. None ticked uses the template's own parts.")
        if x is not None: s.parts=x; s.sync()
    def roles(s):
        """The roles every chosen template has, apart from the main one, which the Parts row sets."""
        names=s.v.names(); common=[r for r in roles_of(names[0]) if all(r in roles_of(n) for n in names)]
        return [r for r in common if not any(r==main_role(roles_of(n)) for n in names)]
    def set_swaps(s):
        roles=s.roles()
        if not roles: raise Problem('the chosen templates share no other kind of place to swap')
        while True:
            items=[f'{r}: {"+".join(s.swaps[r]) if r in s.swaps else "its own"}' for r in roles]+['Done']
            x=s.pick('Swap a role',items,many=False,tip='Pick a kind of place, then the parts to put there.')
            if x is None or x=='Done': break
            r=x.split(':')[0]; p=s.pick(f'Parts for {r}',list(ASSETS),s.swaps.get(r,[]),tip='None ticked keeps its own.')
            if p is not None:
                if p: s.swaps[r]=p
                else: s.swaps.pop(r,None)
        s.sync()
    def set_layers(s):
        while True:
            L=s.v.layer; names={1:['only'],2:['back','front'],3:['back','middle','front']}.get(len(L),[])
            items=[f'{names[k]}: {x.replace(",","+")}' for k,x in enumerate(L)]+(['Add a layer'] if len(L)<3 else [])+(['Remove the front layer'] if L else [])+['Done']
            x=s.pick('Layers',items,many=False,tip='Back to front. The back layers are smaller, dimmer and out of focus.')
            if x is None or x=='Done': break
            if x.startswith('Remove'): L.pop(); continue
            k=len(L) if x.startswith('Add') else items.index(x)
            p=s.pick('Parts for this layer',['own']+list(ASSETS),L[k].split(',') if k<len(L) else [],tip="Tick one or several. own uses the template's own parts.")
            if p:
                if 'own' in p: p=['own']
                L[k:k+1]=[','.join(p)]
        s.sync()
    def set_cymatics(s):
        x=s.ask('Cymatics: a whole number picks the wave, such as 5 (empty for off):',str(s.v.cymatics) if s.v.cymatics is not None else '5')
        if x is None: return
        if x and not x.isdigit(): raise Problem('the sound must be a whole number, such as 5')
        s.v.cymatics=int(x) if x else None
    def flip_proportional(s): s.v.proportional=not s.v.proportional
    def flip_ascii(s): s.v.ascii=not s.v.ascii
    def set_out(s):
        x=s.ask('Output folder (empty for generated/ next to this script):',s.v.out or '')
        if x is not None: s.v.out=x or None
    def sync(s):
        """Spell the parts and swaps the way the files name them."""
        s.v.asset=([','.join(s.parts)] if s.parts and not s.v.layer else [])+[f'{r}={",".join(p)}' for r,p in s.swaps.items()]
    def show_parts(s):
        s.parts_ready()
        lines=['Parts']+[f'  {n:16}{c.kind}' for n,c in ASSETS.items()]+['','Kinds of place in each template']+[f'  {n:18}'+', '.join(roles_of(n)) for n in NAMES]
        s.page('Parts and roles',lines)
    # -- drawing
    def run(s,title,job):
        lines=['Drawing...']
        def log(x): lines.append(x); s.page(title,lines,wait=False)
        log('')
        try: made=job(log); s.made+=made; lines[0]=f'Done: {len(made)} picture{"s"*(len(made)!=1)}.'
        except Exists: raise
        except Problem as e: lines[0]='! '+str(e)
        except Exception as e: lines[0]=f'! It failed: {type(e).__name__}: {e}'
        s.page(title,lines)
    def go(s):
        if s.v.from_parts: s.parts_ready(); s.sync()
        v=copy_of(s.v)
        while True:
            try: return s.run('Drawing',lambda log: draw(v,log))
            except Exists as e:
                old=e.args[0]
                if not s.yes(f'{os.path.basename(old[0])}{f" and {len(old)-1} more" if len(old)>1 else ""} already exist{"s"*(len(old)==1)}. Overwrite?'): return
                v.force=True
    def stock(s):
        if s.yes('This overwrites every picture in backgrounds/. Go ahead?'): s.run('Redrawing the standard set',redraw_stock)
def main():
    if not (sys.stdin.isatty() and sys.stdout.isatty()): sys.exit('generate.py: the menu needs a terminal')
    made=[]
    def start(scr): m=Menu(scr); m.loop(); made.extend(m.made)
    curses.wrapper(start)
    if made: print('\n'.join(['Pictures drawn:']+made))
if __name__=='__main__': main()
