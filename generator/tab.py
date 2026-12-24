import json,os
from paths import PROJECT
p=os.path.join(PROJECT,'try_it.tab.txt'); t=json.load(open(p))
B=lambda x,y,z,s:{"block":[x,y,z],"at":s}
import sys
KEY=sys.argv[1]
def b(x0,x1,y0,y1,z0,z1): return {KEY:[x1-x0,y1-y0,z1-z0],"at":[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]}
t["design"]={"loose":["airframe"],"standIns":{
 "airframe":[b(-30,30,-60,8.6,-23,8),b(-30,30,25.4,110,-22,8),b(-30,-3.3,8.6,25.4,-23.4,8),b(3.3,30,8.6,25.4,-23.4,8),b(-3.3,3.3,8.6,25.4,-14,8),b(-14,14,-150,-60,-16,8),b(-100,-30,30,85,-2,1),b(30,100,30,85,-2,1)],
 "stand":[{"box":[80,110,"stand.base_t"],"at":[0,17,"stand.base_t / 2"]},{"box":[8,30,"stand.height - 23.85 mm - stand.base_t"],"at":[0,17,"(stand.height - 23.85 mm + stand.base_t) / 2"]},{"box":[5.8,15.8,9.2],"at":[0,17,"stand.height - 19.25 mm"]}],
 "canopy":[],"cockpit":[],"sensor_window":[],"nozzle":[],"lift_fan":[],"hinge_pin":[]}}
t["joints"]["door_open"]["friction"]="0.02 N·mm"
json.dump(t,open(p,"w"),ensure_ascii=False,indent=1)
