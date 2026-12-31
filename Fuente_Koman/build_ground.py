"""Rebuild the four Koman interiors, leaving the outdoor modules untouched. Use an empty, isolated build tree."""
from pathlib import Path
import sys,os,subprocess,re,shutil,json,struct
from datetime import datetime
import py3d
from apply_stock import recipe,attach,FLOORS
from build_koman import TOOLS,ROOT,check,validate_pbo,digest
ADDON='LF_Bunker971'
PDRIVE=Path(os.environ.get('DAYZ_PROJECT_DRIVE','P:/'))
STOCK=ROOT.parent/'@Refugio971_Koman/Addons'/f'{ADDON}.pbo'
def members(p):
    data=p.read_bytes()
    check(data[:5]==b"\0sreV" and b"prefix\0LF_Bunker971\0" in data[:256],'Wrong input PBO')
    i=data.index(b'\0\0',21)+2
    table=[]
    while data[i]:
        j=data.index(0,i)
        name=data[i:j].decode('ascii').replace('\\','/').lower()
        kind,_,_,_,size=struct.unpack_from('<5I',data,j+1)
        check(kind==0 and size>0 and name.startswith(('data/','models/','config.bin')) and ':' not in name and '..' not in name,name)
        table.append((name,size))
        i=j+21
    i+=21
    out={}
    for name,size in table:
        check(name not in out and i+size<=len(data),'PBO table mismatch')
        out[name]=data[i:i+size];i+=size
    check(set(n for n in out if n.endswith('.p3d'))=={'models/lfb971_'+s+'.p3d' for s in ('l01','l02','l03','l04','exit','main')},'Not the six-model asset')
    return out
def make(stage,pbo=STOCK):
    doc=recipe(ROOT/'decoracion.json',PDRIVE)
    print('Reading source archive',flush=True)
    original=members(pbo)
    stage.mkdir(exist_ok=False,parents=True)
    src=ROOT/'src'/ADDON
    dest=stage/ADDON
    work=stage/'input'
    folder=work/ADDON
    shutil.copytree(src,folder,ignore=shutil.ignore_patterns('lfb971_main.p3d','lfb971_exit.p3d'))
    # Only the four clean working copies in the staging tree receive stock proxies.
    ref_counts={}
    for t in FLOORS:
        f=folder/'models'/('lfb971_'+t+'.p3d')
        check(f.resolve().is_relative_to(stage.resolve()) and not f.is_symlink(),'Unexpected source path')
        ref_counts[t]=attach(f,doc['floors'][t],doc['library'])
        print('Stock references',t,ref_counts[t],flush=True)
    check((PDRIVE/'bin/config.cpp').is_file(),'Set DAYZ_PROJECT_DRIVE to your extracted DayZ work drive')
    def execute(key,*args,base=work):
        log=stage/(key+'.log')
        result=subprocess.run(args,cwd=base,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=1100)
        msg=result.stdout+result.stderr
        log.write_bytes(msg)
        check(result.returncode==0,key+' '+str(result.returncode)+' '+msg.decode('utf8','replace')[-700:])
    stock=set(json.loads((src/'stock.json').read_text('utf8')))
    updated={p.relative_to(src).as_posix().lower():p.read_bytes() for p in (src/'data').iterdir() if p.suffix in ('.rvmat','.paa')}
    expected=dict(original)
    expected.update(updated)
    for k,b in expected.items():
        if k.startswith('data/'):
            (folder/k).write_bytes(b)
            if k.endswith('.rvmat'):
                text=b.decode('ascii')
                for rel in re.findall(r'(?i)texture\s*=\s*"([^"]+)"',text):
                    rel=rel.lower().replace('\\','/')
                    if rel.startswith('dz/'):stock.add(rel)
                    elif rel.startswith('lf_bunker971/'):check(rel.split('/',1)[1] in expected,'Missing '+rel)
                    elif not rel.startswith('#'):raise ValueError(rel)
    cfg=TOOLS/'CfgConvert'/'CfgConvert.exe'
    execute('config',cfg,'-bin','-dst',stage/'doors.bin',folder/'config.cpp')
    execute('readback',cfg,'-txt','-dst',stage/'doors.cpp',stage/'doors.bin')
    rt=(stage/'doors.cpp').read_text('utf8',errors='replace')
    check(rt.count('class Door1_Open')==2 and 'doorMetalGateOpen' in rt and 'doorMetalSmallOpen' in rt,'Door definitions missing')
    check(all(k in rt for k in ('DZ_Structures_Military','DZ_Structures_Residential','DZ_Structures_Furniture','DZ_Structures_Bliss_Underground','DZ_Structures_Bliss_Residential')),'Missing vanilla packages')
    expected['config.bin']=(stage/'doors.bin').read_bytes()
    for model in (folder/'models').glob('*.p3d'):
        with model.open('rb') as ip:m=py3d.P3D(ip)
        for lod in m.lods:
            for f in lod.faces:
                for q in (f.texture,f.material):
                    rel=q.replace('\\','/').lower()
                    if rel.startswith('dz/'):
                        stock.add(rel)
                        if 'penetration/' in rel and rel.endswith('.rvmat'):stock.add(rel[:-6]+'.bisurf')
                    if rel.startswith('lf_bunker971/'):check(rel.split('/',1)[1] in expected,'Missing '+rel)
    check(len(stock)>15,'Missing stock dependency list')
    print('Stock inputs', len(stock), flush=True)
    names=sorted(p.stem.removeprefix('lfb971_') for p in (src/'models').glob('lfb971_*.p3d'))
    check(set(names)=={'main','exit','l01','l02','l03','l04'},'All six updated meshes required')
    for rel in sorted(stock):
        check('..' not in rel and ':' not in rel and rel.startswith('dz/'),rel)
        d=work/rel
        d.parent.mkdir(exist_ok=True,parents=True)
        s=PDRIVE/rel
        if not s.is_file():raise RuntimeError('Missing vanilla dependency '+str(s))
        shutil.copyfile(s,d)
        check(d.stat().st_size==s.stat().st_size,rel)
    print('Stock references verified:',len(stock),flush=True)
    for k,b in expected.items():
        if k.startswith('models/') and k not in ('models/lfb971_main.p3d','models/lfb971_exit.p3d'):continue
        dst=dest/k;dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(b)
    (dest/'models').mkdir(exist_ok=True)
    # Binarize in an isolated source tree. No writing into P: or the DayZ folder.
    execute('binarize',TOOLS/'Binarize'/'binarize.exe','-silent','-always','-noLogs','-maxProcesses=1',
        f'-binpath={PDRIVE/"bin"}',f'-addon={folder}',folder/'models',dest/'models','*.p3d')
    for name in names:
        k='models/lfb971_'+name+'.p3d'
        b=(dest/k).read_bytes()
        check(b[:4]==b'ODOL' and len(b)>10000,'Not binarized')
        if name in ('main','exit'):
            check(('margin_'+name).encode() in b.lower(),'Missing ground treatment')
            check(b'c_elytrigia_green_ca.paa' in b.lower(),'Missing vegetation')
        else:
            for tag in {r['path'] for r in doc['floors'][name]}:
                check(tag[:-4].replace('/',chr(92)).encode('ascii') in b.lower(),'Missing ODOL link '+tag)
            check(b'avoidgrassupdate' in b.lower(),'Missing grass protection in '+name)
        check(name!='exit' or b'door1_open' in b.lower(),'Missing original hatch')
        if name=='exit':
            check(all(q in b.lower() for q in (b'key_low',b'signal_low',b'release_lower')) and all(q not in b.lower() for q in (b'key_top',b'signal_top',b'release_upper')),'Hatch control selection check')
        if name=='l01':
            check(all(q in b.lower() for q in (b'gate_w',b'gate_e',b'door1_open',b'key_in',b'gate_rail',b'reader_station',b'release_inside')),'Entrance animation missing')
        expected[k]=b
    execute('bank',TOOLS/'PboUtils'/'FileBank.exe','-property','prefix='+ADDON,'-property','product=dayz ugc',ADDON,base=stage)
    result=validate_pbo(stage/(ADDON+'.pbo'),ADDON,expected)
    result['stock']=sorted(stock)
    result['references']=ref_counts
    result['native_models']=sorted(i['path'] for i in doc['library'].values())
    for name in ('main','exit'):
        member='models/lfb971_'+name+'.p3d'
        check(result['entries'][member]==digest(original[member]),'Outer module changed')
    result['protected']={k:digest(original[k]) for k in original if not k.startswith('models/') and k != 'config.bin' and k not in updated}
    check(all(result['entries'][k]==sha for k,sha in result['protected'].items()),'Unexpected change in the original configuration or shared data')
    result['changed']=[k for k in expected if original.get(k)!=expected[k]]
    (stage/'bunker.json').write_text(json.dumps(result,indent=2),'utf8')
    print(result['name'],result['sha256'],len(result['entries']),result['changed'])
    return result
if __name__=='__main__':
    make(Path(os.environ.get('LF971_BUILD_ROOT',ROOT/'build'))/datetime.now().strftime('koman_%Y%m%d_%H%M%S'))
