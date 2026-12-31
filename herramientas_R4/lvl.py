import py3d,json,sys
src,root,fl=sys.argv[1:]
m=py3d.P3D(open(f'{src}/src/LF_Bunker971/models/lfb971_{fl}.p3d','rb'));l=m.lods[0]
json.dump(dict(src=src,P=[p.coords for p in l.points],F=[([v.point_index for v in f.vertices],[list(v.uv) for v in f.vertices],f.texture,f.material) for f in l.faces]),open(f'E:/Refugio971_R4/tmp/lvl_{root}_{fl}.json','w'))
