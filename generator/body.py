from shape import *
ys=stations()
def raw(off=0.0):
    C=loft(True,ys,off); F=loft(False,ys[ys<=-20],off)
    ah,_=lip_ahead(); ah=ah^box(7,60,-200,-45,-40,12); cut=ah-F
    keep=box(-90,90,-66,200,-60,90)+box(20.6,60,-78,-60,-40,12)+box(-60,-20.6,-78,-60,-40,12)
    C=(C^keep)-cut-mir(cut)
    C=C+F.trim_by_plane((0,-1,0),66.0)
    for s in (wing(off),tail(off),fin(off),pod((28.9,86,9.6),(30.6,135,9.2),2.0,2.2,off=off)): C=C+s+mir(s)
    k=.0 if not off else -off
    bay=CS([[(-13.6,113.9),(13.6,113.9),(16.7,133.4),(16.7,150),(-16.7,150),(-16.7,133.4)]]).extrude(120).translate((0,0,-60))
    return C-bay
def duct():
    C=loft(True,ys,-0.8); F=loft(False,ys[ys<=-20],0.35); d=C^box(8,60,-90,-30,-9.0,13)
    return d-F
if __name__=="__main__":
    from view import *
    from paths import OUT_DIR
    b=raw(); d=duct(); b=b-d-mir(d); import numpy as np
    def sil(s,axis,k,y0=-162.5):
        return s
    chk(b); print(b.num_tri(),b.volume(),b.bounding_box(), len(b.decompose()))
    shoot([(b,"#73797d")],OUT_DIR+"/body.png",["iso","front","side","top","intake","rear"])
