"""Adds the landing gear and the glued pieces to the Try it scenes in ../project (or F35_OUT). Safe to run again."""
import json,os
from paths import PROJECT
p=os.path.join(PROJECT,"try_it.tab.txt"); t=json.load(open(p))
# a snug wire: enough to hold a leg folded, with room to spare
t["joints"]["shassi"]={"friction":"1.5 N·mm","sound":"plain"}; t["joints"]["shassi_eshiklari"]={"friction":"1 N·mm","sound":"plain"}
# the scene fills in hollow shapes, so it would push the gear out of its bays; the exact clash check covers these instead
t["design"]["flexible"]=["nose_wire","left_wire","right_wire","nose_gear","main_gear_left","main_gear_right","nose_door_left","nose_door_right","main_door_left","main_door_right"]
# the airframe's own boxes stand in for all eight glued pieces, so the others add nothing to touch
from split import PINS
t["design"]["standIns"].update({k:[] for k in ("front_body","left_wing","right_wing","left_tail","right_tail","left_fin","right_fin","left_key","right_key",*(f"{s}_{q}_wires" for s in ("left","right") for q in PINS))})
far={"from":["-42 deg","9 deg"],"at":[0,"-8 mm","82 mm"],"span":"420 mm"}
near={"from":["-52 deg","-5 deg"],"at":["airframe",0,"-30 mm","-16 mm"],"span":"250 mm"}
move=lambda at,secs,joint,to,**k:{"t":at,"for":secs,"drive":joint,"to":to,**k}
# on a real model the snug wires and the glue hold these still, so a holding motor stands in for them
STAY=lambda at,joint,to:{"t":at,"for":"0.1 s","drive":joint,"to":to,"hold":"999 s"}
gear={"title":"Shassi","duration":"12 s","expect":["airframe on stand","design stays upright","joint of shassi under 3 deg","joint of shassi_eshiklari over 88 deg"],"inputs":["85 mm <= stand.height <= 115 mm"],
 "joints":{"door_open":{"start":0,"friction":"0.02 N·mm","sound":"plain"}},"camera":far,
 "steps":[{"t":"0.6 s","for":"1.4 s","camera":near,"button":"Shassini yigʻish"},
  move("2 s","1.8 s","shassi","90 deg",hold="999 s"),move("4.2 s","1.2 s","shassi_eshiklari",0,hold="999 s"),
  move("6.4 s","1.2 s","shassi_eshiklari","92 deg",hold="999 s",button="Shassini tushirish"),move("7.9 s","1.8 s","shassi",0,hold="999 s"),
  {"t":"10.2 s","for":"1.4 s","camera":far}]}
t["scenes"]=[s for s in t["scenes"] if s["title"]!="Shassi"]+[gear]
for s in t["scenes"]: s["steps"]=[STAY(0,"shassi",0),STAY(0,"shassi_eshiklari","92 deg")]+[k for k in s["steps"] if not (k.get("drive") in ("shassi","shassi_eshiklari") and k["t"]==0)]
json.dump(t,open(p,"w"),ensure_ascii=False,indent=1)
