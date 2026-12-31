import json,math,re,sys
D=json.load(open('Fuente_Koman/decoracion.json',encoding='utf8'));O=json.load(open('C:/Users/guill/AppData/Local/Temp/claude/s/096788906070/scratchpad/objs.json'))
sys.argv=['x','--deco'];src=open('tmp/edit.py',encoding='utf8').read();K=eval(re.search(r"KILL=(\{.*?\})\n",src,re.S)[1])
def bb(r):
    i=D['library'][r['asset']];c,s=math.cos(math.radians(r['yaw'])),math.sin(math.radians(r['yaw']));X=[];Y=[]
    for x in(i['lo'][0],i['hi'][0]):
        for y in(i['lo'][1],i['hi'][1]):X.append(r['position'][0]+c*x-s*y);Y.append(r['position'][1]+s*x+c*y)
    return [min(X),min(Y),r['position'][2]+i['lo'][2]],[max(X),max(Y),r['position'][2]+i['hi'][2]]
for fl,rows in D['floors'].items():
    own=[(o['n'],o['min'],o['max']) for o in O if o['root']=='lfb971_'+fl and o['t']=='MESH' and not o['n'].startswith(('COLL','ROAD','l0')) and not re.match(K[fl],o['n']) and not re.search('slab|Floor|bay|Ceiling|marking|Wash area|lane',o['n'],re.I)]
    al=[(r['id']+' '+r['asset'],*bb(r),r) for r in rows];new=[a for a in al if a[3]['support']=='r4']
    for n,lo,hi,r in new:
        for m in [(q,a,b) for q,a,b,_ in al if q!=n]+own:
            ov=[min(hi[k],m[2][k])-max(lo[k],m[1][k]) for k in range(3)]
            if min(ov)>.03:print(fl,n,'x',m[0],[round(v,2) for v in ov])
