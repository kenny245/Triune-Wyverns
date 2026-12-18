"""Compile for the installed Forge production (SRG) API. No downloads and no repacking game archives."""
import os, json, shutil, subprocess, zipfile, tempfile, hashlib
from pathlib import Path
from rig import ROOT,MC,PROFILE,VERSION,IAF,CITADEL
DEP=MC/"libraries"
FORGE="1.18.2-40.3.12"
CLIENT="1.18.2-20220404.173914"
OUT=ROOT/"dist"
WORK=ROOT/".work"
MOD="TriuneWyverns-2.0.0-forge-1.18.2.jar"
def artifact(pixel):
    return OUT / ("Minecraft" if pixel else "Realism") / ("TriuneWyverns-MC-2.0.0-forge-1.18.2.jar" if pixel else MOD)

def jdk():
    paths=[Path(os.environ.get('JAVA17_HOME','')),Path(r"D:\MCLDownload\ext\jre-v64-220420\jdk17"),Path(os.environ.get("JAVA_HOME","")),Path(r"D:\java")]
    for p in paths:
        if (p/'bin/javac.exe').is_file():return p/'bin'
    return Path(shutil.which("javac")).parent

def info():return json.loads((PROFILE/(VERSION+".json")).read_text(encoding='utf-8-sig'))

def libs():
    out=[]
    for item in info()["libraries"]:
        ok="rules" not in item
        for rule in item.get("rules",[]):
            if rule.get("os",{}).get("name","windows")=="windows":
                ok=rule['action']=='allow'
        if not ok or "natives" in item:continue
        group,artifact,ver,*extra=item['name'].split(':')
        n=artifact+"-"+ver+("."+extra[0] if extra else "")+".jar"
        file=DEP/item.get("downloads",{}).get("artifact",{}).get("path",group.replace('.','/')+f'/{artifact}/{ver}/{n}')
        if not file.is_file():raise FileNotFoundError(file)
        out.append(file)
    return out

def classpath():
    jars=[DEP/f"net/minecraft/client/{CLIENT}/client-{CLIENT}-srg.jar",IAF,CITADEL]
    for j in ("forge","fmlcore","fmlloader","javafmllanguage","mclanguage","lowcodelanguage"):
        for f in (DEP/f"net/minecraftforge/{j}/{FORGE}").glob("*.jar"):
            jars.insert(0,f)
    return jars+libs()

def compile_jar(src,out,additional=(),resources=None):
    WORK.mkdir(exist_ok=True)
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        cp=os.pathsep.join(map(str, list(additional)+classpath()))
        files=list((src/'java').rglob("*.java"))
        subprocess.run([jdk()/'javac.exe','--release','17','-encoding','UTF-8','-proc:none','-g:source,lines','-classpath',cp,'-d',tmp,*files],check=True)
        with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as jar:
            for base in (Path(tmp),resources or src/'resources'):
                for file in sorted(base.rglob('*')):
                    if file.is_file():
                        name=file.relative_to(base).as_posix()
                        zi=zipfile.ZipInfo(name,(2026,1,1,0,0,0))
                        jar.writestr(zi,file.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    print(out.name,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
def build(pixel=False):
    if not (ROOT/"src/main/resources/assets/triunewyverns/meshes/fire.twm").exists():
        raise SystemExit("Generate textures and meshes first with atelier/patina.py and atelier/pack.py.")
    if pixel:
        dest=ROOT/"block/resources"
        source=ROOT/"src/main/resources"
        (dest/"META-INF").mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source/'pack.mcmeta',dest/'pack.mcmeta')
        metadata=(source/'META-INF/mods.toml').read_text(encoding="utf-8")
        (dest/'META-INF/mods.toml').write_text(metadata.replace("三相飞龙 · Triune Wyverns","三相飞龙 · 方块版 Triune Wyverns"),encoding="utf-8")
        if not (dest/"assets/triunewyverns/meshes/fire.twm").is_file():raise ValueError("Build the block meshes first")
        compile_jar(ROOT/'src/main',artifact(True),resources=dest)
    else:compile_jar(ROOT/'src/main',artifact(False))

if __name__=="__main__":
    import sys
    if "--block" not in sys.argv:build()
    if "--sculpt" not in sys.argv:build(True)
