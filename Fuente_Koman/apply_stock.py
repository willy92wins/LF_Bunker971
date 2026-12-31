"""Bind stock proxy references to clean, local Koman MLODs in the isolated build tree.
Only the path and transformation are emitted. Never copy or include the vanilla P3Ds.
"""
from pathlib import Path
from collections import Counter
import py3d,math,io,json,re

FLOORS=('l01','l02','l03','l04')
def require(test,why):
    if not test:raise ValueError(why)
def recipe(recipe_file,drive):
    doc=json.loads(Path(recipe_file).read_bytes())
    require(doc['format']=='LF971_Koman_R3.1' and set(doc['floors'])==set(FLOORS),'Wrong layout file')
    for key,info in doc['library'].items():
        name=info['path']
        require(re.fullmatch(r'dz/structures(?:_bliss)?/(?:furniture|military|underground|residential)/(?:[a-z0-9_]+/)*[a-z0-9_]+\.p3d',name) and Path(name).stem==key,name)
        src=Path(drive)/name
        require(src.is_file() and src.stat().st_size>64,str(src))
        with src.open('rb') as f:require(f.read(4) in (b'ODOL',b'MLOD'),name)
    for t,placements in doc['floors'].items():
        count=Counter()
        for i,r in enumerate(placements,1):
            k=r['asset']
            count[k]+=1
            require(r['id']==t+'_'+str(i).zfill(3) and r['path']==doc['library'][k]['path'],(t,i))
            require(count[k]==r['sequence'] and count[k]<=999,(t,k,i))
            require(len(r['position'])==3 and all(math.isfinite(x) and abs(x)<32 for x in r['position']) and math.isfinite(r['yaw']),r['id'])
    return doc
def enabled(r,j,library):
    if j in (0,1):return True
    if j==2:return bool(r['far'])
    return j in library[r['asset']]['physical']
def attach(model_file,placements,library):
    name=Path(model_file)
    with name.open('rb') as f:m=py3d.P3D(f)
    require(len(m.lods)==9 and all(abs(m.lods[j].resolution/res-1)<.00001 for j,res in ((0,1.),(1,6.),(2,16.),(4,1e13),(7,6e15),(8,7e15))),str(name))
    for j,l in enumerate(m.lods):
        require(not any(s.lower().startswith('proxy:') for s in l.selections),'Use source MLODs without baked proxies')
        for r in placements:
            if not enabled(r,j,library):continue
            angle=math.radians(r['yaw'])
            si=math.sin(angle);co=math.cos(angle)
            axes=[[co,0.,si],[0.,1.,0.],[-si,0.,co]]
            x,y,z=r['position']
            path=chr(92)+r['path'][:-4].replace('/',chr(92))
            l.add_proxy(path,r['sequence'],origin=(x,z,y),rotation=axes,space='engine',scale=.137)
            if j<3:
                for v in l.faces[-1].vertices:v.uv_sets[1]=(0.,0.)
            if j==4:
                for p in l.points[-3:]:p.mass=.001
    out=io.BytesIO()
    m.write(out)
    name.write_bytes(out.getvalue())
    return [sum(int(enabled(r,j,library)) for r in placements) for j in range(len(m.lods))]
