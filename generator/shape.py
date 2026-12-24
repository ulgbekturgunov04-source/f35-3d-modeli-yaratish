"""Surface of a simplified F-35B display model, 1:48, mm. x right, y aft, z up; nose tip at y=-162.5, z=0."""
import numpy as np, manifold3d as m
from scipy.interpolate import PchipInterpolator as P, splprep, splev, CubicSpline
M=m.Manifold; CS=m.CrossSection
def tab(rows):
    a=np.array(rows,float); return P(a[:,0],a[:,1:],axis=0)
# --- fore fuselage, canopy and spine: y, half width, zc, top, bottom, p top, p bottom
# lower/nose body: y, half width, zc, deck top, bottom, p top, p bottom
NB=tab([
 (-162.5,0.35, 0.0, 0.35,-0.35,2.0,2.0),(-160,1.55,-0.1,1.4,-1.5,2.0,2.0),(-155,4.0,-0.3,3.7,-3.9,2.0,2.0),
 (-150,6.3,-0.5,5.7,-5.9,2.0,2.0),(-145,8.3,-0.7,7.4,-7.6,2.0,2.0),(-140,9.7,-0.9,8.8,-9.0,2.0,2.0),
 (-135,10.6,-1.0,10.0,-10.0,2.0,2.05),(-130,11.3,-1.0,11.2,-10.6,2.0,2.1),(-126,11.9,-1.0,12.1,-10.9,2.0,2.1),
 (-120,12.5,-0.9,12.9,-11.1,2.0,2.1),(-110,13.7,-0.6,13.6,-11.3,2.0,2.1),(-100,14.7,-0.2,14.1,-11.8,2.05,2.1),
 (-90,15.8,0.2,14.4,-12.4,2.1,2.0),(-80,17.2,0.9,14.2,-12.8,2.1,1.85),(-72,18.9,1.6,13.4,-13.2,2.1,1.65),
 (-65,20.2,2.0,12.0,-13.5,2.1,1.55),(-58,20.2,2.0,10.0,-13.7,2.0,1.5),(-45,19.0,2.0,8.0,-13.8,2.0,1.6),
 (0,16,2.0,8.0,-13.8,2.0,2.0),(60,15.6,2.0,8,-14.8,2,2),(78,15.3,2.0,8,-15.6,2,2),(90,14.9,2.0,8,-15.0,2,2),(102,14.3,2.0,8,-13.3,2,2),(114,13.9,2.0,8,-11.6,2,2),(136,13.9,2.0,8,-11.6,2,2)])
# canopy bubble and spine: y, half width, zc, top, p
UB=tab([
 (-128,2.0,2.0,8.5,2.0),(-126,4.2,3.0,11.6,2.0),(-123,6.6,3.6,14.2,2.0),(-120,8.5,4.0,16.6,2.0),(-114,10.9,4.0,20.0,2.0),(-108,11.9,4.0,23.4,2.0),
 (-102,12.6,4.0,26.1,2.0),(-96,13.2,4.0,27.8,2.02),(-90,13.8,3.6,28.6,2.06),(-84,14.4,3.2,28.6,2.12),(-78,15.2,3.6,28.2,2.25),(-72,16.3,4.4,27.8,2.42),
 (-66,17.6,5.2,27.3,2.65),(-60,18.4,6.0,26.9,2.9),(-50,18.6,6.9,26.4,3.1),(-35,18.5,7.6,25.6,3.2),(-15,18.3,7.4,24.4,3.1),(0,18.0,6.8,23.7,2.9),
 (25,17.4,5.4,22.6,2.7),(50,16.6,4.0,22.1,2.45),(75,15.7,3.0,21.2,2.25),(90,14.9,2.4,19.6,2.1),(102,14.3,2.1,17.6,2.05),(114,13.9,2.0,15.8,2.0),(136,13.9,2.0,15.8,2.0)])
# --- intake cheeks, shoulders and tail booms: right half outline from spine to belly
CH={-95:[(14,9.7),(20.7,8.9),(29.2,5.2),(33.6,2.6),(34.9,-0.6),(34.3,-4.2),(31.2,-7.8),(27.6,-9.7),(18,-10.0),(8,-10.0)],
 -64:[(15,10.4),(21.5,9.2),(29.4,5.6),(33.9,2.8),(35.1,-0.6),(34.5,-4.2),(31.2,-7.9),(27.6,-9.8),(18,-10.1),(8,-10.1)],
 -52:[(17,12.6),(23.5,10.6),(30,7.2),(34.3,3.6),(35.5,-0.4),(34.8,-4.6),(31.4,-9.6),(27.6,-12.6),(19,-13.1),(8,-13.1)],
 -38:[(18,14.2),(25,12.0),(31.2,8.9),(35.4,4.9),(36.3,-0.2),(35.2,-5.4),(31.8,-11.2),(27.6,-15.4),(20,-16.3),(8,-16.3)],
 -22:[(18,15.0),(25.6,12.9),(32.4,10.0),(37.2,6.4),(38.4,2.0),(36.2,-4.2),(32.4,-10.8),(28,-16.0),(20.5,-17.3),(8,-17.3)],
 -8: [(18,15.2),(26,13.3),(33.6,10.6),(39.6,7.6),(41.6,3.8),(38.8,-2.6),(33.6,-9.6),(28.2,-15.6),(21,-17.4),(8,-17.4)],
 8:  [(18,15.0),(26.4,13.3),(34.6,10.7),(42.0,7.9),(45.2,3.6),(42.4,-2.4),(35.0,-8.0),(28.6,-15.0),(21,-17.5),(8,-17.5)],
 30: [(18,14.4),(26.4,13.0),(34.8,10.6),(42.6,7.9),(46.0,3.6),(43.4,-2.6),(35.6,-7.6),(28.6,-14.6),(21,-17.7),(8,-17.7)],
 52: [(17.6,13.6),(26,12.6),(34.6,10.4),(42.0,7.7),(45.2,3.6),(42.4,-2.2),(35.2,-6.8),(27.8,-13.8),(20.5,-17.6),(8,-17.6)],
 72: [(16.6,12.6),(25,11.8),(33.4,10.0),(40.4,7.4),(43.0,3.8),(39.6,-0.8),(33.4,-5.2),(26,-11.8),(18.5,-16.6),(7,-17.1)],
 88: [(15.6,11.6),(24,11.2),(32.2,9.8),(38.8,7.2),(40.6,4.2),(36.8,0.4),(31,-3.6),(24,-9.0),(16.5,-14.0),(6,-15.6)],
 102:[(14.8,10.6),(23,10.6),(30.8,9.3),(36.8,7.0),(38.4,4.6),(34.8,1.6),(29,-1.9),(22,-6.0),(14,-10.0),(5,-12.0)],
 116:[(14,9.8),(21.6,10.0),(29,8.9),(35.0,6.6),(36.6,4.6),(33.6,2.3),(28,-0.4),(21,-3.0),(13,-4.6),(5,-5.0)],
 136:[(14,8.4),(20.6,8.6),(27,7.6),(32.6,5.9),(34.0,4.5),(31.6,3.0),(26.4,1.2),(20,-0.6),(13,-1.4),(5,-1.6)]}
_k=sorted(CH); CHT=P(np.array(_k,float),np.array([CH[k] for k in _k],float),axis=0)
CEN=lambda y: np.interp(y,[-162.5,-60,60,136],[0,1.5,2.5,3.2])
def bumps(x,y,top):
    """small fairings, as height added to the skin"""
    g=lambda x0,y0,wx,wy,h,p=2: h*np.exp(-(np.abs((np.abs(x)-x0)/wx)**p)-np.abs((y-y0)/wy)**p)
    if top:
        b=g(0,-132.5,3.4,3.6,1.5,4)+g(0,-31.5,1.6,2.4,.9)
        s=np.clip((y-16)/30,0,1); b=b+1.9*np.exp(-((np.abs(x)-25.2)/3.0)**4)*np.where((y>16)&(y<62),np.exp(-((y-28)/ (9+0*y) )**2*(y<28))*np.exp(-((y-28)/15)**2*(y>=28)),0)
        return b
    return 0.45*np.exp(-((np.abs(x)-13.5)/5.2)**4)*np.exp(-((y-0)/44)**8)
def polar(X,Z,zc,th):
    a=np.arctan2(X,Z-zc); r=np.hypot(X,Z-zc); o=np.argsort(a); return np.interp(th,a[o],r[o])
def upper_xz(y,n=1200):
    w,zc,zt,p=UB(max(y,-128)); t=np.linspace(0,np.pi,n); c,s=np.cos(t),np.sin(t)
    X=w*np.abs(s)**(2/p); Z=zc+np.sign(c)*np.abs(c)**(2/p)*np.where(t<np.pi/2,zt-zc,min(zc+6,8)); return X,Z
def spine_xz(y,n=1200):
    w,zc,zt,zb,pt,pb=NB(y); t=np.linspace(0,np.pi,n); c,s=np.cos(t),np.sin(t)
    p=np.where(t<np.pi/2,pt,pb); X=w*np.abs(s)**(2/p); Z=zc+np.sign(c)*np.abs(c)**(2/p)*np.where(t<np.pi/2,zt-zc,zc-zb); return X,Z
def cheek_xz(y,n=900):
    q=CHT(np.clip(y,-95,136)); q=np.vstack([[0,q[0,1]],q,[0,q[-1,1]]])
    tck,u=splprep(q.T,s=0,k=3); X,Z=splev(np.linspace(0,1,n),tck); return np.maximum(X,0),np.array(Z)
TH=np.linspace(0,np.pi,1801)
def radius(y,cheek=True):
    zc=CEN(y); X,Z=spine_xz(y); r=polar(X,Z,zc,TH)
    if y>-128:
        X,Z=upper_xz(y); r2=polar(X,Z,zc,TH); k=np.interp(y,[-128,-120,-90,-60],[1.0,1.6,2.6,4]); h=np.maximum(k-np.abs(r-r2),0)/k; r=np.maximum(r,r2)+h*h*k/4
    if cheek:
        X,Z=cheek_xz(y); r2=polar(X,Z,zc,TH); k=np.where(TH<np.pi/2,7.0,5.0)
        if y>100: k=k*np.interp(y,[100,116],[1,.35])
        k=k*np.interp(y,[-66,-50],[.06,1]); h=np.maximum(k-np.abs(r-r2),0)/k; r=np.maximum(r,r2)+h*h*k/4
    X=r*np.sin(TH); Z=zc+r*np.cos(TH)
    Z=Z+np.where(TH<np.pi/2,bumps(X,y,True)*np.clip(np.cos(TH)*3,0,1),-bumps(X,y,False)*np.clip(-np.cos(TH)*3,0,1))
    return X,Z
def resample(X,Z,na,nb):
    i=int(np.argmax(X)); i=min(max(i,40),len(X)-40); out=[]
    for A,B,n in((X[:i+1],Z[:i+1],na),(X[i:],Z[i:],nb)):
        d=np.hypot(np.diff(A),np.diff(B)); t=np.arctan2(np.diff(B),np.diff(A)); k=np.abs(np.gradient(np.unwrap(t)))
        w=d+ .9*np.convolve(k,np.ones(41)/41,'same'); s=np.r_[0,np.cumsum(w)]; s/=s[-1]
        q=np.interp(np.linspace(0,1,n+1),s,np.arange(len(A))); out.append((np.interp(q,np.arange(len(A)),A),np.interp(q,np.arange(len(A)),B)))
    return np.r_[out[0][0],out[1][0][1:]],np.r_[out[0][1],out[1][1][1:]]
def stations():
    return np.unique(np.round(np.r_[-162.5,-162.2,-161.6,-160.8,np.arange(-159.5,-140,1.5),np.arange(-140,-126,1.2),np.arange(-126,-71,.8),np.arange(-71,-60,1.6),np.arange(-60,10,2),np.arange(10,64,1.5),np.arange(64,136.1,2),136],3))
def loft(cheek,ys,off=0.0,na=46,nb=38):
    R=[]
    for y in ys:
        X,Z=radius(y,cheek); X,Z=resample(X,Z,na,nb); R.append(np.c_[X,np.full_like(X,y),Z])
    H=np.array(R); H[:,0,0]=0; H[:,-1,0]=0
    L=H[:,-2:0:-1].copy(); L[...,0]*=-1; V=np.concatenate([H,L],1)       # closed rows
    ns,nr=V.shape[:2]
    if off:
        du=np.roll(V,-1,1)-np.roll(V,1,1); dv=np.gradient(V,axis=0); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12
        cen=np.array([0,0,0]); 
        # orient outward
        c=V.mean(1,keepdims=True); s=np.sign((N*(V-c)).sum(2,keepdims=True).mean()); V=V+N*s*off; 
        V[:,0,0]=0; V[:,nr//2 if False else na+nb,0]=0
    vid=np.arange(ns*nr).reshape(ns,nr); a=vid[:-1]; b=vid[1:]; a2=np.roll(a,-1,1); b2=np.roll(b,-1,1)
    # shorter diagonal
    A,B_,C,D=[V.reshape(-1,3)[q.ravel()] for q in(a,a2,b2,b)]
    sh=np.linalg.norm(A-C,axis=1)<=np.linalg.norm(B_-D,axis=1)
    a,a2,b,b2=[q.ravel() for q in(a,a2,b,b2)]
    T=np.concatenate([np.where(sh[:,None],np.c_[a,a2,b2],np.c_[a,a2,b]),np.where(sh[:,None],np.c_[a,b2,b],np.c_[a2,b2,b])])
    VV=np.vstack([V.reshape(-1,3),V[0].mean(0),V[-1].mean(0)]); i0,i1=ns*nr,ns*nr+1; f=vid[0]; e=vid[-1]
    T=np.vstack([T,np.c_[np.full(nr,i0),np.roll(f,-1),f],np.c_[np.full(nr,i1),e,np.roll(e,-1)]])
    return solid(VV,T)
def solid(V,T):
    me=m.Mesh(np.asarray(V,np.float32),np.asarray(T,np.uint32)); s=M(me)
    if s.volume()<0: s=M(m.Mesh(np.asarray(V,np.float32),np.asarray(T,np.uint32)[:,::-1]))
    assert s.status()==m.Error.NoError,(s.status()); return s
# --- wings, tailplanes, fins: sections (origin point, chord vector start->end, thickness) with a slim smooth foil
def foil(n=26,te=0.10):
    b=np.linspace(0,np.pi,n); u=(1-np.cos(b))/2
    y=(0.2969*np.sqrt(u)-0.126*u-0.3516*u**2+0.2843*u**3-0.1036*u**4)*5
    y=0.55*y+0.45*2*np.sqrt(np.clip(u*(1-u),0,1))**1.15*0.5*1.0; y=y/y.max()/2      # fuller aft, max=.5
    return u,np.maximum(y,0)+te*np.minimum(u*6,1)*0.0,te
def surface_solid(secs,n=26,off=0.0,edge=0.16):
    """secs: list of (LE xyz, TE xyz, thickness, normal); returns closed solid"""
    u,h,_=foil(n); R=[]
    for le,te,t,nn in secs:
        le,te,nn=map(lambda q:np.array(q,float),(le,te,nn)); nn/=np.linalg.norm(nn)
        base=le+(te-le)*u[:,None]; hh=np.maximum(h*t,edge*np.clip(u/0.01,0,1)**.5) ; hh=np.maximum(hh+off,0.02)
        hh[0]=max(edge*.6+off,0.02)
        R.append(np.vstack([base+nn*hh[:,None],(base-nn*hh[:,None])[::-1]]))
    V=np.array(R); ns,nr=V.shape[:2]; vid=np.arange(ns*nr).reshape(ns,nr); a=vid[:-1]; b=vid[1:]; a2=np.roll(a,-1,1); b2=np.roll(b,-1,1)
    T=[np.c_[a.ravel(),a2.ravel(),b2.ravel()],np.c_[a.ravel(),b2.ravel(),b.ravel()]]
    for row,fl in((vid[0],0),(vid[-1],1)):
        c=[]
        for i in range(n-1):
            p,q,r,s=row[i],row[i+1],row[nr-2-i],row[nr-1-i]; c+=[(p,q,r),(p,r,s)]
        c=np.array(c); T.append(c[:,::-1] if fl==0 else c)
    T=np.vstack(T)
    s=M(m.Mesh(V.reshape(-1,3).astype(np.float32),T.astype(np.uint32)))
    if s.volume()<0 or s.status()!=m.Error.NoError: s=M(m.Mesh(V.reshape(-1,3).astype(np.float32),T[:,::-1].astype(np.uint32)))
    assert s.status()==m.Error.NoError,s.status(); return s
def mir(s): return s.mirror((1,0,0))
# wing plan
WLE=lambda x: np.interp(x,[24,37,48.3,110.9],[-44,-17.5,9.6,51.4]); WTE=lambda x: 101.4-(x-37.7)*0.2391
WZ=lambda x: np.interp(x,[24,40,110.9],[6.9,5.9,5.4]); WT=lambda x: np.interp(x,[24,40,60,110.9],[6.2,5.6,4.4,1.75])
def wing(off=0.0):
    xs=np.r_[24,30,34,37,39,42,45,48.3,52,np.linspace(58,110.9,12)]
    S=[((x,WLE(x),WZ(x)-.25),(x,WTE(x),WZ(x)-.75),WT(x),(0,0,1)) for x in xs]
    return surface_solid(S,34,off)
TLE=lambda x:129.7-(75.5-x)*.672; TTE=lambda x:148.3+(75.5-x)*.2595
TZ=lambda x:4.5+(x-20)*.05
def tail(off=0.0):
    S=[]
    for x in np.r_[16.7,20.9,27,33,36,40,np.linspace(46,75.5,8)]:
        le=TLE(max(x,30)); te=TTE(x) if x>=20.9 else np.interp(x,[16.7,20.9],[133.6,162.5])
        if x<20.9: le=min(le,te-8)
        S.append(((x,le,TZ(x)),(x,te,TZ(x)-.1),np.interp(x,[16,34,75.5],[3.6,3.3,1.15]),(0,0,1)))
    s=surface_solid(S,30,off)
    # inner edge runs aft and slightly outward from the boom
    k=CS([[(16.6,60),(90,60),(90,175),(21.0,175),(21.0,162.6),(16.7,133.4)]]).extrude(40).translate((0,0,-15)); return s^k
FC=np.radians(21.8); FN=np.array([np.cos(FC),0,-np.sin(FC)]); FU=np.array([np.sin(FC),0,np.cos(FC)])
FR=np.array([28.0,0,9.0]); FH=(54.6-9.0)/np.cos(FC)
FLE=lambda h: 78.6+(117.5-78.6)*h/FH; FTE=lambda h: 125.4+(146.9-125.4)*h/FH
def fin(off=0.0):
    S=[]
    for h in np.r_[-4.5,-2,0,1.5,np.linspace(4,FH,9)]:
        o=FR+FU*h; S.append((o+[0,FLE(h),0],o+[0,FTE(h),0],np.interp(h,[-4.5,0,4,FH],[4.4,3.7,3.1,1.0]),FN))
    return surface_solid(S,28,off)
def pod(p,q,r0,rz,n=40,off=0.0,ns=26):
    """slim spindle between two points along y"""
    t=np.linspace(0,1,ns); R=(np.sin(np.pi*t**.8))**.8; R=np.maximum(R,.02); a=np.linspace(0,2*np.pi,n,endpoint=False); V=[]
    for ti,ri in zip(t,R):
        c=np.array(p)+(np.array(q)-np.array(p))*ti; V.append(np.c_[c[0]+(r0*ri+off)*np.cos(a),np.full(n,c[1]),c[2]+(rz*ri+off)*np.sin(a)])
    V=np.array(V); vid=np.arange(ns*n).reshape(ns,n); A=vid[:-1]; B=vid[1:]; A2=np.roll(A,-1,1); B2=np.roll(B,-1,1)
    T=np.vstack([np.c_[A.ravel(),A2.ravel(),B2.ravel()],np.c_[A.ravel(),B2.ravel(),B.ravel()],[(vid[0][0],vid[0][i+1],vid[0][i]) for i in range(1,n-1)],[(vid[-1][0],vid[-1][i],vid[-1][i+1]) for i in range(1,n-1)]])
    return solid(V.reshape(-1,3),T)
def box(x0,x1,y0,y1,z0,z1): return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def half(nrm,d,size=600):
    """half space n.p >= d as a big block"""
    return M.cube((size,size,size),True).trim_by_plane(tuple(nrm),d)
def lip_ahead():
    """what is ahead of the swept intake lip, right side"""
    # upper lip, inner and outer panels, through measured corners
    A,B,C,D=np.array([20.7,-64.5,8.9]),np.array([29.6,-73.8,5.2]),np.array([35.3,-53.0,-4.3]),np.array([34.7,-66.8,2.2]); E,G=np.array([29.6,-62.8,-9.8]),np.array([10,-60.5,-9.8])
    def plane(p,q,r):
        n=np.cross(q-p,r-p); n/=np.linalg.norm(n); n=n if n[1]<0 else -n; return n,n@p
    def ahead(*pl):
        s=M.cube((400,400,400),True)
        for n,d in pl: s=s.trim_by_plane(tuple(n),d)
        return s
    # removed = ahead of upper panels AND... the lip is the forward-most of its panels
    up1=ahead(plane(A,B,C)); up2=ahead(plane(B,D,C)); low=ahead(plane(C,E,G))
    return (up1+up2)^low, (up1,up2,low)
def chk(b):
    """model silhouettes at a few stations, to compare with the measured ones"""
    for y in (-150,-130,-114,-102,-90,-72,-48,-24,0,24,48,78,102,108):
        c=b.trim_by_plane((0,1,0),y-.05).trim_by_plane((0,-1,0),-(y+.05)); bb=c.bounding_box(); ce=c^M.cube((36,2,200)).translate((-18,y-1,-100)); cb=ce.bounding_box()
        print(f"y{y}: half width {bb[3]:.1f}  z {cb[5]:.1f}/{cb[2]:.1f}",end=" | ")
    print()
