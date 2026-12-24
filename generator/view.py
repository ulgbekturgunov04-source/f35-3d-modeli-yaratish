import json,base64,subprocess,numpy as np,os
from paths import OUT_DIR,VIEWER
def dump(items,path):
    out=[]
    for mf,col,*o in items:
        me=mf.to_mesh(); V=np.asarray(me.vert_properties[:,:3],np.float32); T=np.asarray(me.tri_verts,np.uint32)
        out.append(dict(v=base64.b64encode(V.tobytes()).decode(),t=base64.b64encode(T.tobytes()).decode(),color=col,op=o[0] if o else 1))
    json.dump(out,open(path,"w"))
VIEWS={"iso":(-330,-430,230,0,5,2,19),"front":(0,-900,25,0,0,12,10),"side":(-900,0,5,0,0,12,14),"top":(1,0,1000,0,0,0,14),"under":(-300,-330,-330,0,5,0,20),"rear":(260,480,170,0,20,5,20),"nose":(-150,-330,90,-8,-95,8,24),"intake":(-150,-260,40,-18,-62,2,14),"back":(0,900,60,0,0,5,15),"deck":(-90,-190,150,0,-30,18,32)}
def shoot(items,out,views):
    p=OUT_DIR+"/scene.json"; dump(items,p)
    r=subprocess.run(["node",VIEWER+"/render.mjs",p,out]+[",".join(map(str,VIEWS[v] if isinstance(v,str) else v)) for v in views],cwd=VIEWER,capture_output=True,text=True)
    if r.stderr or r.stdout: print(r.stdout[-800:],r.stderr[-800:])
