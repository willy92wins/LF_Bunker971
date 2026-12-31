"""R3 (r3src) -> R4 (Fuente_Koman): quita piezas propias por su caja y coloca vanilla."""
import py3d,json,re,io,sys
from collections import Counter
from pathlib import Path
SRC=Path('E:/Refugio971_R4/tmp/r3src');DST=Path('E:/Refugio971_R4/Fuente_Koman')
objs=json.load(open('C:/Users/guill/AppData/Local/Temp/claude/s/096788906070/scratchpad/objs.json'))
KILL={
'l01':r'1\.(078|087|088|094|098|101|110|015|047|093|138) ',
'l02':r'2\.(077|078|079|080|081|082|083|084|085|086|087|088|020|047|089|091|092|093|094|108|111|125|140|143|144|145|146|152|155|158|164|170|176|182|183|184|185|186|194) ',
'l03':r'3\.(017|044|114|116|125|131) ',
'l04':r'4\.(010|081|084|094|095|104|116|140) '}
E=.03
def boxes(fl):
    r=re.compile(KILL[fl]);return [(o['n'],o['min'],o['max']) for o in objs if o['root']=='lfb971_'+fl and o['t']=='MESH' and r.match(o['n'])]
def prune(l,bx,hit):
    P=[p.coords for p in l.points];n=len(P);par=list(range(n))
    def f(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    key={}
    for i,p in enumerate(P):
        k=tuple(round(c,3) for c in p);par[f(i)]=f(key.setdefault(k,i))
    for fc in l.faces:
        a=f(fc.vertices[0].point_index)
        for v in fc.vertices[1:]:par[f(v.point_index)]=a
    g={}
    for i in range(n):g.setdefault(f(i),[]).append(i)
    dead=set()
    for ids in g.values():
        lo=[min(P[i][k] for i in ids) for k in(0,2,1)];hi=[max(P[i][k] for i in ids) for k in(0,2,1)]
        for nm,a,b in bx:
            if all(lo[k]>=a[k]-E and hi[k]<=b[k]+E for k in range(3)):dead.update(ids);hit[nm]+=1;break
    if not dead:return 0
    mp={};pts=[]
    for i,p in enumerate(l.points):
        if i not in dead:mp[i]=len(pts);pts.append(p)
    fs=[x for x in l.faces if x.vertices[0].point_index not in dead]
    l.points[:]=pts;l.faces[:]=fs
    for x in fs:
        for v in x.vertices:v.point_index=mp[v.point_index]
    l.sharp_edges[:]=[(mp[a],mp[b]) for a,b in l.sharp_edges if a in mp and b in mp]
    for nm in list(l.selections):
        s=l.selections[nm]
        if s.points or s.faces: 
            keysF={id(x) for x in fs};
            if s.points and isinstance(next(iter(s.points)),int):s.points={mp[a]:w for a,w in s.points.items() if a in mp}
            else:
                ok={id(x) for x in pts};s.points={a:w for a,w in s.points.items() if id(a) in ok}
            assert not s.faces or not isinstance(next(iter(s.faces)),int)
            s.faces={a:w for a,w in s.faces.items() if id(a) in keysF}
        if not s.points and not s.faces:del l.selections[nm]
    c=[k for k in l.selections if re.fullmatch(r'Component\d+',k)]
    if c:   # renumerar seguidos
        new=type(l.selections)();j=0
        for k,v in l.selections.items():
            if k in c:j+=1;k='Component%02d'%j
            new[k]=v
        l.selections.clear();l.selections.update(new)
    return len(dead)
# ---- decoracion vanilla: planta -> (asset, x, y, z, yaw, papel)
N,S_,W,EA=0,180,90,-90
V='dz/structures/furniture/';U='dz/structures_bliss/underground/'
NEW={k:v for k,v in dict(
 radar_electronics=V+'radar_equipment/',radar_rack=V+'radar_equipment/',radar_rack_quad=V+'radar_equipment/',
 fusebox=V+'various/',school_map=V+'school_equipment/',blackboard=V+'school_equipment/',
 anatomy_poster_1=V+'school_equipment/',anatomy_poster_2=V+'school_equipment/',tac_board=V+'school_equipment/',
 wall_board=V+'decoration/wallboards/wall_board/',wall_board_02=V+'decoration/wallboards/wall_board_02/',wall_board_03=V+'decoration/wallboards/wall_board_03/',
 whiteboard=U+'storage/proxy/',conference_table_a=V+'tables/conference_table_a/',underground_panel=U+'entrance/',
 shells=U+'storage/proxy/',shells2=U+'storage/proxy/',shells_single=U+'storage/proxy/',ammoboxes_stacked=U+'storage/proxy/').items()}
exec(open('E:/Refugio971_R4/tmp/layout.py',encoding='utf8').read())
def main():
    lib=json.load(open('lib.json'));doc=json.load(open(SRC/'decoracion.json',encoding='utf8'))
    for fl,adds in ADD.items():
        rows=[r for r in doc['floors'][fl] if r['id'] not in DROP]
        for a,x,y,z,yaw,role in adds:
            if a not in doc['library']:
                p=NEW[a]+a+'.p3d';i=lib[p]
                doc['library'][a]=dict(lo=[i['min'][0],i['min'][2],i['min'][1]],hi=[i['max'][0],i['max'][2],i['max'][1]],physical=[7,8] if a in('school_map',) else [4,7,8],path=p)
            rows.append(dict(id='',source=0,asset=a,path=doc['library'][a]['path'],sequence=0,position=[round(x,4),round(y,4),round(z,4)],yaw=yaw,role=role,support='r4',far=a not in('shells_single','radio_b')))
        c=Counter()
        for i,r in enumerate(rows,1):c[r['asset']]+=1;r['id']=f'{fl}_{i:03d}';r['sequence']=c[r['asset']]
        doc['floors'][fl]=rows
    used={r['asset'] for v in doc['floors'].values() for r in v}
    doc['library']={k:v for k,v in doc['library'].items() if k in used}
    (DST/'decoracion.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
    if '--deco' in sys.argv:return
    for fl in KILL:
        bx=boxes(fl);m=py3d.P3D(open(SRC/f'src/LF_Bunker971/models/lfb971_{fl}.p3d','rb'));rep=[];H=[]
        for j,l in enumerate(m.lods):
            h=Counter()
            rep.append(prune(l,bx,h) if j!=5 else 0);H.append(h)
        b=io.BytesIO();m.write(b);(DST/f'src/LF_Bunker971/models/lfb971_{fl}.p3d').write_bytes(b.getvalue())
        print(fl,len(bx),'puntos fuera por LOD',rep,'sin malla LOD0:',[n for n,_,_ in bx if not H[0][n]],'colision quitada:',len(H[4]),'sin colision:',[n for n,_,_ in bx if not H[4][n]])
main()
