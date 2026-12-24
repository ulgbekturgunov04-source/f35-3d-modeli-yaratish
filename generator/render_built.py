import json,base64,numpy as np,subprocess,sys
from view import VIEWS
from paths import OUT_DIR,VIEWER
d=json.load(open(OUT_DIR+"/built.json")); out=[]
sh=d["shapes"]
for b in d["bodies"]:
    s=sh[b["shape"]]; P=np.frombuffer(base64.b64decode(s["positions"]),np.float32).reshape(-1,3); N=np.frombuffer(base64.b64decode(s["normals"]),np.float32).reshape(-1,3); raw=base64.b64decode(s["indices"])
    n=sum(f["count"] for f in s["faces"])*3; I=np.frombuffer(raw,np.uint32 if len(raw)//n==4 else np.uint16).astype(np.uint32)
    M=np.array(b["matrix"]).reshape(4,4).T; P2=(P@M[:3,:3].T+M[:3,3]).astype(np.float32); N2=(N@M[:3,:3].T).astype(np.float32)
    g={}
    for f in s["faces"]: g.setdefault(f.get("color") or b["color"],[]).append(I[f["first"]*3:(f["first"]+f["count"])*3])
    for c,q in g.items(): out.append(dict(v=base64.b64encode(P2.tobytes()).decode(),n=base64.b64encode(N2.tobytes()).decode(),t=base64.b64encode(np.concatenate(q).tobytes()).decode(),color=c,op=.4 if "canopy" in b["id"] and c=="#7d5f38" else 1))
json.dump(out,open(OUT_DIR+"/scene.json","w"))
V=dict(VIEWS); Z=95-5.9
v=[]
for k in sys.argv[2:]:
    q=list(V[k]) if k in V else list(map(float,k.split(","))); q[2]+=Z; q[5]+=Z; v.append(",".join(map(str,q)))
print(subprocess.run(["node",VIEWER+"/render.mjs",OUT_DIR+"/scene.json",sys.argv[1]]+v,cwd=VIEWER,capture_output=True,text=True).stderr[-500:])
