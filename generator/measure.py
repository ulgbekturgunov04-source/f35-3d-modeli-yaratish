from paths import REFS
from PIL import Image
import numpy as np
t=np.asarray(Image.open(REFS+"/top.jpg").convert("L")).astype(int)
m=t<246
xs=np.where(m.sum(0)>2)[0]; ys=np.where(m.sum(1)>2)[0]
x0,x1=xs[0],xs[-1]; cy=(ys[0]+ys[-1])/2; k=(x1-x0)/325.0
print("top",x0,x1,ys[0],ys[-1],"k",k,"span mm",(ys[-1]-ys[0])/k)
def Y(px): return -162.5+(px-x0)/k
print("y : halfwidth (from outer)")
r=[]
for y in list(np.arange(-160,164,5)):
    c=int(x0+(y+162.5)*k); col=np.where(m[:,min(c,x1)])[0]
    r.append(f"{y:.0f}:{(col[-1]-col[0])/2/k:.1f}")
print(" ".join(r))
s=np.asarray(Image.open(REFS+"/side.jpg").convert("L")).astype(int); ms=s<246
xs=np.where(ms.sum(0)>1)[0]; ys=np.where(ms.sum(1)>1)[0]; a,b=xs[0],xs[-1]; ks=(b-a)/325.0
print("side",a,b,ys[0],ys[-1],"k",ks,"height",(ys[-1]-ys[0])/ks)
nose=np.where(ms[:,a+1])[0].mean(); print("nose row",nose)
r=[]
for y in np.arange(-162,163,6):
    c=int(a+(y+162.5)*ks); col=np.where(ms[:,min(c,b)])[0]
    r.append(f"{y:.0f}:{(nose-col[0])/ks:.1f}/{(nose-col[-1])/ks:.1f}")
print(" ".join(r))
f=np.asarray(Image.open(REFS+"/front.jpg").convert("L")).astype(int); mf=f<246
xs=np.where(mf.sum(0)>1)[0]; ys=np.where(mf.sum(1)>1)[0]; a,b=xs[0],xs[-1]; kf=(b-a)/222.9; cx=(a+b)/2
print("front",a,b,ys[0],ys[-1],"k",kf,"height",(ys[-1]-ys[0])/kf)
r=[]
for row in range(ys[0],ys[-1]+1,4):
    c=np.where(mf[row])[0]; 
    # runs
    runs=np.split(c,np.where(np.diff(c)>1)[0]+1); 
    r.append(f"{(ys[-1]-row)/kf:.1f}:"+",".join(f"{(q[0]-cx)/kf:.1f}..{(q[-1]-cx)/kf:.1f}" for q in runs))
print("\n".join(r))
