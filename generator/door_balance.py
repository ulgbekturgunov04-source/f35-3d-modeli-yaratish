# where the open door's weight sits, by angle
from detail import *
d=door(); me=d.to_mesh(); V=np.asarray(me.vert_properties)[:,:3].astype(float); T=np.asarray(me.tri_verts); a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; v=np.einsum('ij,ij->i',a,np.cross(b,c))/6; com=((a+b+c)/4*v[:,None]).sum(0)/v.sum()
y,z=com[1]-HY,com[2]-HZ; print("vol",v.sum(),"com",com)
for t in(68,80,90,100): r=np.radians(t); print(t,"deg: weight %.1f mm behind the hinge, moment %.3f N mm"%(y*np.cos(r)+z*np.sin(r),(y*np.cos(r)+z*np.sin(r))*v.sum()*1.01e-6*9.81))
