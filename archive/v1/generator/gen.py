import math, bisect
# --- monotone cubic interpolation of the key stations -------------------------
def pchip(xs, ys):
    n=len(xs); h=[xs[i+1]-xs[i] for i in range(n-1)]; d=[(ys[i+1]-ys[i])/h[i] for i in range(n-1)]
    m=[0]*n
    for i in range(1,n-1):
        if d[i-1]*d[i]>0:
            w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]
            m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    m[0]=d[0]; m[-1]=d[-1]
    def f(x):
        x=min(max(x,xs[0]),xs[-1]); i=min(max(bisect.bisect_right(xs,x)-1,0),n-2)
        t=(x-xs[i])/h[i]
        return ((2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h[i]*m[i]+(-2*t**3+3*t*t)*ys[i+1]+(t**3-t*t)*h[i]*m[i+1])
    return f
def table(rows):
    cols=list(zip(*rows)); return [pchip(cols[0],c) for c in cols[1:]]
# y, half width, chine z, top z, bottom z, top fullness, bottom fullness
FORE=table([
 (-162.5,0.5,-5.0,-4.6,-5.5,2.0,2.0),
 (-155,  4.0,-4.6,-1.4,-8.2,2.0,2.0),
 (-145,  7.7,-4.0, 1.9,-11.0,2.0,2.1),
 (-130, 12.0,-3.0, 5.8,-14.4,2.0,2.2),
 (-115, 15.2,-1.9, 9.4,-17.2,2.1,2.4),
 (-100, 17.5,-0.9,12.6,-19.4,2.3,2.6),
 (-85,  19.0, 0.0,16.0,-21.2,2.6,2.8),
 (-70,  20.0, 0.8,20.2,-22.4,3.2,3.0),
 (-56,  20.4, 1.0,23.2,-23.2,4.2,3.0),
 (-44,  20.5, 1.0,23.8,-23.8,5.0,3.0),
 (-20,  20.2, 1.0,22.3,-23.8,5.0,3.0),
 (0,    19.5, 1.0,20.0,-23.4,4.4,3.0),
 (24,   18.0, 1.0,15.5,-22.0,3.6,3.0)])
MAIN=table([
 (-80, 34.6,0,10.4,-17.4,3.0,3.2),
 (-60, 36.0,0,13.0,-20.6,3.0,3.4),
 (-40, 36.6,0,15.2,-23.0,2.9,3.6),
 (-20, 37.0,0,17.0,-24.5,2.7,3.8),
 (0,   37.0,0,18.3,-25.0,2.6,3.8),
 (20,  36.6,0,18.0,-24.8,2.6,3.6),
 (40,  35.6,0,16.6,-23.4,2.6,3.4),
 (60,  34.2,0,15.2,-20.8,2.6,3.0),
 (80,  32.8,0,14.4,-18.0,2.5,2.7),
 (100, 31.8,0,13.9,-16.0,2.2,2.3),
 (118, 31.0,0,13.4,-14.4,2.1,2.1),
 (136, 30.4,0, 4.6,-5.2,2.0,2.0)])
def sec(T,y): return [f(y) for f in T]
def surf(T,y,x,top=True):
    w,zc,zt,zb,pt,pb=sec(T,y); u=min(abs(x)/w,1)
    return zc+(zt-zc)*(1-u**pt) if top else zc+(zb-zc)*(1-u**pb)
def arc(fn,x0,x1,n):
    # n points of z=fn(x) at even arc length
    N=400; P=[(x0+(x1-x0)*i/N,) for i in range(N+1)]; P=[(p[0],fn(p[0])) for p in P]
    s=[0]
    for a,b in zip(P,P[1:]): s.append(s[-1]+math.dist(a,b))
    out=[]
    for k in range(n):
        t=s[-1]*k/(n-1); i=min(max(bisect.bisect_left(s,t),1),N)
        r=(t-s[i-1])/((s[i]-s[i-1]) or 1); out.append((P[i-1][0]+(P[i][0]-P[i-1][0])*r,P[i-1][1]+(P[i][1]-P[i-1][1])*r))
    return out
def g(v): 
    s=f"{v:.3f}".rstrip('0').rstrip('.'); return '0' if s in('-0','') else s
def curve(pts,y): return "["+", ".join(f"[{g(x)}, {g(y)}, {g(z)}]" for x,z in pts)+"]"
def body(name,T,ys,n=21,comment=("","")):
    top=[];bot=[]
    for y in ys:
        w=sec(T,y)[0]
        top.append(curve(arc(lambda x:surf(T,y,x,True),w,-w,n),y))
        bot.append(curve(arc(lambda x:surf(T,y,x,False),-w,w,n),y))
    return (f"  let {name}_upper = [\n    "+",\n    ".join(top)+"\n  ]\n"
            f"  let {name}_lower = [\n    "+",\n    ".join(bot)+"\n  ]\n")
def even(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]

def pcurve(fn,n):
    # n points of a parametric curve fn(t)=(x,z), t 0..1, at even arc length
    N=600; P=[fn(i/N) for i in range(N+1)]; s=[0]
    for a,b in zip(P,P[1:]): s.append(s[-1]+math.dist(a,b))
    out=[]
    for k in range(n):
        t=s[-1]*k/(n-1); i=min(max(bisect.bisect_left(s,t),1),N); r=(t-s[i-1])/((s[i]-s[i-1]) or 1)
        out.append(tuple(P[i-1][j]+(P[i][j]-P[i-1][j])*r for j in (0,1)))
    return out
def lets(name,patches):
    return "".join(f"  let {name}_{k} = [\n    "+",\n    ".join(rows)+"\n  ]\n" for k,rows in patches.items())
# --- canopy: y, half width at the sill, dome top
CAN=table([(-117,2.2,9.6),(-113,5.6,13.0),(-107,8.4,17.4),(-100,10.0,21.4),(-92,11.0,25.0),(-84,11.4,27.2),(-76,11.3,27.9),(-68,10.8,27.0),(-60,9.8,25.2),(-54,8.8,24.0)])
def canopy(ys,grow=0.0,out=0.0,drop=0.0,n=15):
    up=[];lo=[]
    for y in ys:
        w,zt=sec(CAN,y); w+=grow; zs=surf(FORE,y,w)-0.35; h=zt+out-zs
        dome=lambda t:(w*math.cos(math.pi*t),zs+h*max(math.sin(math.pi*t),0)**0.9)
        up.append(curve(pcurve(dome,n),y))
        lo.append(curve([(-w+2*w*i/(n-1),zs-drop*(1-abs(2*i/(n-1)-1)**6)) for i in range(n)],y))
    return {"upper":up,"lower":lo}
# --- intake pocket
def duct(ys,n=11):
    T=[];B=[];I=[]
    for y in ys:
        k=1.1+max(0,(y+70))*0.07; xi=12.5
        f=lambda x:surf(MAIN,y,x)-k
        b=lambda x:surf(MAIN,y,x,False)+k
        lo,hi=xi,sec(MAIN,y)[0]
        for _ in range(60):
            m=(lo+hi)/2
            if f(m)>b(m): lo=m
            else: hi=m
        xe=lo; ze=(f(xe)+b(xe))/2
        t=arc(f,xi,xe,n); t[-1]=(xe,ze); bb=arc(b,xe,xi,n); bb[0]=(xe,ze)
        T.append(curve(t,y)); B.append(curve(bb,y))
        z0,z1=bb[-1][1],t[0][1]; I.append(curve([(xi,z0+(z1-z0)*i/(n-1)) for i in range(n)],y))
    return {"upper":T,"lower":B,"inner":I}
# --- door top follows the body
def door(ys,hw,zb,n=13):
    U=[];L=[];R=[];F=[]
    for y in ys:
        top=arc(lambda x:surf(FORE,y,x),hw,-hw,n); zt=top[0][1]
        U.append(curve(top,y)); m=5
        L.append(curve([(-hw,zt+(zb-zt)*i/(m-1)) for i in range(m)],y))
        F.append(curve([(-hw+2*hw*i/(n-1),zb) for i in range(n)],y))
        R.append(curve([(hw,zb+(zt-zb)*i/(m-1)) for i in range(m)],y))
    return {"top":U,"left":L,"floor":F,"right":R}
def foil(le,te,t,a,b,edge=0.3):
    # a: leading band width, b: trailing band width along the chord
    c=te-le; P=[(le,edge),(le+a,t*.72),(le+.34*c,t),(le+.66*c,t*.92),(te-b,t*.40 if t>1 else t*.6),(te,edge)]
    return "["+", ".join(f"[{g(y)}, {g(z)}]" for y,z in P+[(y,-z) for y,z in reversed(P)])+"]"
# --- engraved seams: thin closed channels that follow the skin -----------------
def ztop(x,y):
    v=[]
    if y<=24 and abs(x)<=sec(FORE,y)[0]: v.append(surf(FORE,y,x))
    if y>=-57 and abs(x)<=sec(MAIN,y)[0]: v.append(surf(MAIN,y,x))
    return max(v) if v else 0
def zbot(x,y):
    v=[]
    if y<=24 and abs(x)<=sec(FORE,y)[0]: v.append(surf(FORE,y,x,False))
    if y>=-57 and abs(x)<=sec(MAIN,y)[0]: v.append(surf(MAIN,y,x,False))
    return min(v) if v else 0
def channel(pts,z,up=1,width=0.5,depth=0.3,over=0.7,step=6.0):
    # pts: polyline of (x,y); returns one closed-section sew patch
    closed=pts[0]==pts[-1]; n=len(pts); dirs=[]
    for a,b in zip(pts,pts[1:]):
        L=math.dist(a,b); dirs.append(((b[0]-a[0])/L,(b[1]-a[1])/L))
    rows=[]
    def row(p,nx,ny,h):
        q=[]
        for s,d in((-1,0),(1,0),(1,1),(-1,1)):
            x=p[0]+s*nx*h; y=p[1]+s*ny*h
            q.append((x,y,z(x,y)+up*(over if d else -depth)))
        if up<0: q=[q[1],q[0],q[3],q[2]]
        c=[q[0],q[0],q[1],q[1],q[2],q[2],q[3],q[3],q[0]]
        return "["+", ".join(f"[{g(a)}, {g(b)}, {g(e)}]" for a,b,e in c)+"]"
    for i in range(n):
        d1=dirs[i-1] if (i>0 or closed) else dirs[0]
        d2=dirs[i] if i<n-1 else (dirs[0] if closed else dirs[-1])
        if i==0 and closed: d1=dirs[-1]
        n1=(-d1[1],d1[0]); n2=(-d2[1],d2[0]); mx,my=n1[0]+n2[0],n1[1]+n2[1]; L=math.hypot(mx,my); mx/=L; my/=L
        h=width/2/(mx*n2[0]+my*n2[1])
        r=row(pts[i],mx,my,h); rows.append(r)
        if closed or 0<i<n-1: rows.append(r)
        if i<n-1:
            L=math.dist(pts[i],pts[i+1]); k=max(1,round(L/step))
            for j in range(1,k):
                p=(pts[i][0]+(pts[i+1][0]-pts[i][0])*j/k,pts[i][1]+(pts[i+1][1]-pts[i][1])*j/k)
                rows.append(row(p,n2[0],n2[1],width/2))
    return rows
def zig(x0,x1,y,amp,n):
    return [(x0+(x1-x0)*i/n, y+(amp if i%2 else 0)) for i in range(n+1)]
