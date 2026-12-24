import json,base64,numpy as np
from paths import OUT_DIR
d=json.load(open(OUT_DIR+'/built.json')); tot=0; m=0
for b in d['bodies']:
    s=d['shapes'][b['shape']]; P=np.frombuffer(base64.b64decode(s['positions']),np.float32).reshape(-1,3).astype(float); raw=base64.b64decode(s['indices']); n=sum(f['count'] for f in s['faces'])*3
    I=np.frombuffer(raw,np.uint32 if len(raw)//n==4 else np.uint16).reshape(-1,3); M=np.array(b['matrix']).reshape(4,4).T; P=P@M[:3,:3].T+M[:3,3]
    a,q,c=P[I[:,0]],P[I[:,1]],P[I[:,2]]; v=np.einsum('ij,ij->i',a,np.cross(q,c))/6; com=((a+q+c)/4*v[:,None]).sum(0)/v.sum()
    if 'stand' not in b['id']: tot=tot+com*b['grams']; m+=b['grams']
    print(b['id'],round(b['grams'],1),com.round(1))
print('flying part',m,(tot/m).round(2))
