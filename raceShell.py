"""Bridge the open edges of the high-detail course models, in course coordinates."""
import os
from pathlib import Path
import numpy as np
from raceMaterials import groups

# Ordered survey points identify the original open rim. Always resolve them
# back to the actual positions from the player's data, including fractional Z.
RIMS = {
'tunnel01': [
 ((-62.81,5.69,-3.19),(-62.81,5.69,13.13)),
 ((-75.81,6.94,-4.06),(-75.94,6.94,14.06)),
 ((-121.81,-5,-3),(-121.87,-5,14.13)),
 ((-136.50,-8.5,-2.94),(-136.25,-8.5,13.13)),
 ((-170.62,-10.63,-3),(-170.62,-10.63,13.13))],
'bg-tun01':[
 ((-174.89,-11.06,.04),(-174.89,-11.06,10.41)),
 ((-213.75,-10.31,-9.56),(-199.38,-8,48.63)),
 ((-332.13,-.72,44.63),(-333,-.72,139.75)),
 ((-396.70,-4.16,125.91),(-375.39,-4.16,159.91)),
 ((-401.39,-7.345,153.54),(-397.58,-7.29,159.16))],
'bg-tun02':[
 ((-635.81,-24,214.75),(-625.44,-24,214.75)),
 ((-651.06,-17.13,196.81),(-588.06,-17.75,206.69)),
 ((-656.88,-17.44,178.75),(-548.25,-17.75,136.19)),
 ((-656.81,-17.13,78.13),(-534.44,-17.75,83.63)),
 ((-585,-17.38,-41.06),(-447.19,-17.31,36.63)),
 ((-432.75,-17.31,-101.19),(-447.19,-17.31,36.63)),
 ((-255.44,14.38,-103.5),(-255.94,12.25,4.38)),
 ((-174,7.44,-40.31),(-174,7.44,-29.94))],
'tunnel03':[
 ((-169.94,6.93,-43.06),(-169.94,6.93,-26.75)),
 ((-156.81,6.93,-44),(-156.94,6.93,-25.88)),
 ((-110.87,6.93,-44.06),(-110.94,6.93,-26.94)),
 ((-96.50,7.31,-43.06),(-96.25,7.31,-27)),
 ((-62.12,6.93,-43.06),(-62.13,6.93,-26.94))]
}

def surfaces():
    root=Path(os.getenv('ISLAND_SOURCE','../GameData'))/'LEGO'
    world=(root/'data/WORLD.WDB').read_bytes()
    lower=world.lower()
    race=(root/'Scripts/Race/CARRACE.SI').read_bytes()
    for name,rim in RIMS.items():
        points=np.vstack([t.reshape(-1,3) for _,p,_,t in groups(world,lower,race,name) if p.startswith('rock0')])
        def snap(q):
            d=np.linalg.norm(points-q,axis=1)
            assert d.min()<.04,(name,q)
            return points[d.argmin()]
        sections=[(snap(l),snap(r)) for l,r in rim]
        for (a,b),(c,d) in zip(sections,sections[1:]):
            for tri in ((a,b,c),(b,d,c)):
                if abs(np.cross(tri[1]-tri[0],tri[2]-tri[0])[1])>1e-5:
                    yield name,np.array(tri)

def register():
    from cast import G,track,matrix
    ceiling=np.stack([t for _,t in surfaces()])
    n=np.cross(ceiling[:,1]-ceiling[:,0],ceiling[:,2]-ceiling[:,0])
    ceiling[n[:,1]>0]=ceiling[n[:,1]>0,::-1]
    n*=np.where(n[:,1:2]>0,-1.,1.)/np.linalg.norm(n,axis=1,keepdims=True)
    v=np.zeros((len(n),3,8),'<f4')
    v[:,:,:3]=ceiling
    v[:,:,3:6]=n[:,None,:]
    G['~vault']=[('',bytes.fromhex('202634ff'),v.reshape(-1,8),np.arange(v.size//8),np.eye(4),(0,0,b''))]
    track('~vault',matrix(),0,1,730)
    # The old arena has eight narrow white ribs reaching into an open sky.
    # Fit a faceted blue night canopy behind them. The lower apron is
    # attached to the actual twenty-sided red rim, under the feet of the ribs.
    tris=[]
    for angle in np.arange(20)*np.pi*.1:
        old=None
        for y,radius in [(-.06,191.8),(.68,201.8),(60,189),(115,158),(154,123),(186,62),(196,0)]:
            left,right=[np.array([-622.82+radius*np.cos(a),y,301.53+radius*np.sin(a)])
                        for a in (angle,angle+np.pi*.1)]
            if old is not None:
                a,b=old
                tris.append([a,b,left])
                if radius:tris.append([b,right,left])
            old=left,right
    roof=np.array(tris)
    v=np.zeros((len(tris),3,8),'<f4')
    v[:,:,:3]=roof
    inside=np.array([-622.82,0,301.53])-roof
    v[:,:,3:6]=inside/np.linalg.norm(inside,axis=-1,keepdims=True)
    G['~planetarium']=[('',bytes.fromhex('203254ff'),v.reshape(-1,8),np.arange(v.size//8),np.eye(4),(0,0,b''))]
    track('~planetarium',matrix(),0,1,731)

if __name__=='__main__':
    for label,t in surfaces():
        assert np.isfinite(t).all()
    print('Verified all shaft rim locations.')
