"""Build Refugio 971 Koman (including the original floorless shed). Requires Python 3 and DayZ Tools."""
from pathlib import Path
import hashlib, json, os, shutil, struct, subprocess, sys
from datetime import datetime

ROOT = Path(__file__).resolve().parent
TOOLS = Path(os.environ.get("DAYZ_TOOLS_BIN", r"C:\Program Files (x86)\Steam\steamapps\common\DayZ Tools\Bin"))

def check(condition, msg):
    if not condition:
        raise RuntimeError(msg)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate_pbo(file, prefix, source):
    blob = file.read_bytes()
    check(b"prefix\x00" + prefix.encode() + b"\x00" in blob[:256], "Wrong PBO prefix")
    # FileBank -property emits an extension header followed by uncompressed files.
    check(blob[:5] == b"\x00sreV", "Unexpected PBO property header")
    i = blob.index(b"\x00\x00", 21) + 2
    table = []
    while blob[i]:
        j = blob.index(0, i)
        name = blob[i:j].decode("ascii").replace("\\", "/").lower()
        kind, _, _, _, size = struct.unpack_from("<5I", blob, j+1)
        check(kind == 0 and size > 0, "Invalid FileBank member " + name)
        table.append((name, size))
        i = j + 21
    i += 21
    found = {}
    for name, size in table:
        check(name not in found, "Repeated entry " + name)
        found[name] = blob[i:i+size]
        i += size
    check(set(found) == set(source), "Wrong PBO table " + str(list(found)))
    for name, data in source.items():
        check(found[name] == data, "Readback does not match " + name)
    return dict(name=file.name, sha256=digest(blob), size=len(blob), entries={n:digest(d) for n,d in found.items()})

def build(source, stage):
    prefix = source.name
    dest = stage / prefix
    check(source.is_dir() and not dest.exists(), "Use a fresh destination")
    dest.mkdir(parents=True, exist_ok=False)
    def run(label, *cmd, root=stage):
        output = subprocess.run(cmd, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                timeout=1100, creationflags=subprocess.CREATE_NO_WINDOW)
        (stage/(prefix+"_"+label+".log")).write_bytes(output.stdout)
        check(output.returncode == 0, output.stdout.decode("utf8", "replace")[-1200:])
    cfg = TOOLS/"CfgConvert"/"CfgConvert.exe"
    pack = TOOLS/"PboUtils"/"FileBank.exe"
    run("config", cfg, "-bin", "-dst", dest/"config.bin", source/"config.cpp")
    readback = stage/(prefix+"_compiled.cpp")
    run("check", cfg, "-txt", "-dst", readback, dest/"config.bin")
    data = readback.read_text("utf8", errors="replace")
    check(prefix+"/scripts/5_Mission" in data and "missionScriptModule" in data, "Missing 5_Mission module")
    check(prefix=="LF971_Koman" and "class Holes" in data and "tiles[]={{232,993},{232,998}};" in "".join(data.split()), "Missing tiles")
    check(prefix+"/scripts/4_World" in data and "worldScriptModule" in data and "Underground_Panel.p3d" in data and "Land_lfb971_reader" in data,"Missing access control or reader")
    scripts = sorted((source/"scripts").glob("*/*.c"))
    check(len(scripts) == 2, "No scripts")
    source_bytes = {"config.bin":(dest/"config.bin").read_bytes()}
    for f in scripts:
        rel = f.relative_to(source)
        target = dest/rel
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(f,target)
        source_bytes[rel.as_posix().lower()] = f.read_bytes()
    check("class Land_lfb971_shed" in data and "lfb971_shed.p3d" in data, "Missing model")
    check(all(k.lower() in data.lower() for k in ('door1','door1_action','doorWoodSmallOpen','doorWoodSmallClose','class Doors')), "Missing door")
    pdrive = Path(os.environ.get("DAYZ_PROJECT_DRIVE", "P:/"))
    check((pdrive/"bin/config.cpp").is_file(), "Mount your extracted DayZ work drive first")
    # Keep temporary vanilla dependency copies in the staging area only.
    work = stage/"input"
    addon = work/prefix
    shutil.copytree(source, addon)
    deps = json.loads((source/"stock.json").read_text("utf8"))
    for rel in deps:
        part = Path(rel)
        check(not part.is_absolute() and ".." not in part.parts and part.parts[0].lower()=="dz", rel)
        src = pdrive/rel
        dx = work/rel
        dx.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dx)
        check(src.stat().st_size==dx.stat().st_size,rel)
    (dest/"data").mkdir()
    for f in (source/"data").glob("*.rvmat"):
        shutil.copyfile(f,dest/"data"/f.name)
        source_bytes["data/"+f.name.lower()] = f.read_bytes()
    (dest/"models").mkdir()
    run("binarize",TOOLS/"Binarize"/"binarize.exe","-silent","-always","-noLogs",
        "-maxProcesses=1",f'-binpath={pdrive/"bin"}',f'-addon={addon}',addon/"models",
        dest/"models","*.p3d",root=work)
    model = "models/lfb971_shed.p3d"
    binary = (dest/model).read_bytes()
    check(binary[:4]==b"ODOL" and len(binary)>10000,"Model was not binarized")
    check(all(n in binary.lower() for n in (b"door1", b"door1_action",b"lf971_koman_timberdoor")), "Lost door during binarization")
    source_bytes[model]=binary
    run("bank", pack, "-property", "prefix="+prefix, "-property", "product=dayz ugc", prefix)
    result = validate_pbo(stage/(prefix+".pbo"), prefix, source_bytes)
    (stage/(prefix+"_receipt.json")).write_text(json.dumps(result, indent=2), encoding="utf8")
    print(prefix, result["size"], result["sha256"])
    return result

if __name__ == "__main__":
    stage = ROOT/"build"/datetime.now().strftime("koman_%Y%m%d_%H%M%S")
    build(ROOT/"src"/"LF971_Koman", stage)
    print(stage)
