"""Package the two deliveries and their production sources without test or preview data."""
import hashlib
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
KINDS = ("fire", "ice", "lightning")


def digest(path):
    with path.open("rb") as inp:
        return hashlib.file_digest(inp, "sha256").hexdigest()


def release_files(pixel):
    folder = OUT / ("Minecraft" if pixel else "Realism")
    from build import artifact
    (viewer,) = folder.glob("*.html")
    files = [folder / "请先读我.md", artifact(pixel), viewer]
    if pixel:
        for sub,pattern,expected in [
            ("Blockbench","*.bbmodel",9), ("GLB","*.glb",3), ("Textures","*.png",12)
        ]:
            found = list((folder/sub).rglob(pattern))
            if len(found) != expected:
                raise ValueError(f"Unexpected file count in {sub}: {len(found)}")
            files.extend(found)
    else:
        files.extend(folder / "Models" / f"{kind}.{ext}" for kind in KINDS for ext in ("blend","glb"))
    return folder,files


def source_files():
    files = [ROOT / item for item in (".gitignore","LICENSE","README.md","requirements.txt")]
    for folder in ("block","atelier"):
        files.extend((ROOT / folder).glob("*.py"))
    files.append(ROOT / "atelier/viewer.html")
    files.extend(ROOT / "tools" / item for item in ("build.py","rig.py","package_release.py"))
    for folder in ("src/main/java","src/test/java"):
        files.extend((ROOT / folder).rglob("*.java"))
    files.extend(ROOT / "models/maps" / f"{kind}_height.png" for kind in KINDS)
    for folder in ("src/main/resources","block/resources"):
        base = ROOT / folder
        files.extend([base/"pack.mcmeta", base/"META-INF/mods.toml"])
        art = base / "assets/triunewyverns"
        files.extend((art/"meshes").glob("*.twm"))
        files.extend((art/"textures/entity").glob("*.png"))
    return ROOT,files


def pack(target, prefix, base, files):
    entries = {prefix+"/"+p.relative_to(base).as_posix(): p for p in files}
    if len(entries)!=len(files) or not all(p.is_file() and p.resolve().is_relative_to(base) for p in files):
        raise ValueError("Missing, duplicate or external release file")
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        archive = Path(tmp)/target.name
        with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for name,p in sorted(entries.items()):
                direct = p.suffix.lower() in {".png",".jar",".blend"}
                z.write(p,name,compress_type=zipfile.ZIP_STORED if direct else zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(archive) as z:
            if sorted(z.namelist())!=sorted(entries) or z.testzip() is not None:
                raise ValueError("Archive integrity check failed")
            for name,p in entries.items():
                with z.open(name) as stream:
                    if hashlib.file_digest(stream,"sha256").hexdigest()!=digest(p):
                        raise ValueError(f"Damaged entry {name}")
        archive.replace(target)
    print(target.name,len(entries),"verified files",target.stat().st_size,"bytes")


def main():
    OUT.mkdir(exist_ok=True)
    flags=set(sys.argv[1:]) or {"mc","real","src"}
    for flag,title in (("mc","三相飞龙-方块版"),("real","三相飞龙-写实版"),("src","三相飞龙-项目源码")):
        if flag not in flags:
            continue
        base,files=source_files() if flag=="src" else release_files(flag=="mc")
        pack(OUT/(title+".zip"),"TriuneWyverns" if flag=="src" else title,base,files)
    manifest=OUT/"SHA256SUMS.txt"
    lines=[digest(p)+"  "+p.relative_to(OUT).as_posix() for p in sorted(OUT.rglob("*"))
           if p.is_file() and p!=manifest]
    manifest.write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
