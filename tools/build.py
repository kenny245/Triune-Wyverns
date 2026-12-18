"""Compile against an installed Forge 1.20.1 production (SRG) client, without downloads."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

from rig import ROOT, MC, PROFILE, VERSION, GAME, IAF, CITADEL, KINDS

DEP = MC / "libraries"
CLIENT = f"{GAME}-20230612.114412"
OUT = ROOT / "dist"
WORK = ROOT / ".work"
MAIN = ROOT / "src/main"
RES = MAIN / "resources"


def artifact(pixel):
    version = tomllib.loads((RES / "META-INF/mods.toml").read_text("utf-8"))["mods"][0]["version"]
    stem = "TriuneWyverns-MC" if pixel else "TriuneWyverns"
    return OUT / ("Minecraft" if pixel else "Realism") / f"{stem}-{version}-forge-{GAME}.jar"


def javac():
    name = "javac.exe" if os.name == "nt" else "javac"
    for variable in ("JAVA17_HOME", "JAVA_HOME"):
        if os.environ.get(variable):
            path = Path(os.environ[variable]) / "bin" / name
            if path.is_file():
                return path.resolve()
    found = shutil.which(name)
    if not found:
        raise FileNotFoundError("Set JAVA17_HOME to a JDK 17 installation or put javac on PATH.")
    return Path(found).resolve()


def profile_libraries():
    path = PROFILE / f"{VERSION}.json"
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found. Set MC_HOME and MC_PROFILE to a Forge {GAME} installation.")
    info = json.loads(path.read_text(encoding="utf-8-sig"))
    yield from info["libraries"]
    # Official Forge installations inherit the vanilla libraries. Some launchers merge them.
    parent = info.get("inheritsFrom")
    if parent:
        if parent != GAME:
            raise ValueError(f"Expected Minecraft {GAME}, got {parent}")
        base = MC / "versions" / parent / f"{parent}.json"
        yield from json.loads(base.read_text(encoding="utf-8-sig"))["libraries"]


def classpath(test=False):
    libraries = list(profile_libraries())
    forge = next((item["name"].split(":")[2] for item in libraries
                  if item["name"].startswith(("net.minecraftforge:fmlloader:", "net.minecraftforge:forge:"))), "")
    if not forge.startswith(f"{GAME}-47."):
        raise ValueError(f"{VERSION} is not a Forge 47.x profile for Minecraft {GAME}")
    jars = [IAF, CITADEL]
    for module, suffix in (("forge", "-client"), ("forge", "-universal"), ("fmlcore", ""),
                           ("fmlloader", ""), ("javafmllanguage", "")):
        jars.append(DEP / "net/minecraftforge" / module / forge / f"{module}-{forge}{suffix}.jar")
    jars.append(DEP / f"net/minecraft/client/{CLIENT}/client-{CLIENT}-srg.jar")

    for item in libraries:
        group, module, version, *classifier = item["name"].split(":")
        # BufferBuilder uses LWJGL's native memory allocator even without a GL context.
        if test and (group, module) == ("org.lwjgl", "lwjgl") and not classifier:
            jars.extend(sorted((DEP / "org/lwjgl/lwjgl" / version).glob(f"lwjgl-{version}-natives-*.jar")))
        # Skip platform-specific entries for OSes not installed in this game directory.
        if "natives" in item or "rules" in item or (classifier and classifier[0].startswith("natives-")):
            continue
        if group == "net.minecraftforge" and module == "forge":
            continue  # Both production classifiers were selected above.
        name = "-".join([module, version, *classifier]) + ".jar"
        default = f"{group.replace('.', '/')}/{module}/{version}/{name}"
        jars.append(DEP / item.get("downloads", {}).get("artifact", {}).get("path", default))
    for path in dict.fromkeys(jars):
        if not path.is_file():
            raise FileNotFoundError(f"Missing build dependency: {path}")
        yield path


def resource_files(pixel):
    root = (ROOT / "block/resources") if pixel else RES
    metadata = (RES / "META-INF/mods.toml").read_text("utf-8")
    if pixel:
        metadata = metadata.replace("三相飞龙 · Triune Wyverns", "三相飞龙 · 方块版 Triune Wyverns")
    if (root / "META-INF/mods.toml").read_text("utf-8") != metadata:
        raise ValueError("Block and realism mod metadata disagree")
    if json.loads((root / "pack.mcmeta").read_text("utf-8"))["pack"]["pack_format"] != 15:
        raise ValueError("Minecraft 1.20.1 requires resource pack format 15")
    yield "META-INF/LICENSE", ROOT / "LICENSE"
    files = [root / "META-INF/mods.toml", root / "pack.mcmeta"]
    assets = root / "assets/triunewyverns"
    for kind in KINDS:
        files.append(assets / "meshes" / f"{kind}.twm")
        for suffix in (("", "_1", "_2", "_3") if pixel else ("",)):
            files.append(assets / "textures/entity" / f"{kind}{suffix}.png")
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(path)
        yield path.relative_to(root).as_posix(), path


def build(editions, test=False):
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        classes = Path(tmp)
        cp = os.pathsep.join(map(str, classpath(test)))
        sources = sorted((MAIN / "java").rglob("*.java"))
        compiler = javac()
        options = [compiler, "--release", "17", "-encoding", "UTF-8", "-proc:none", "-g:source,lines"]
        subprocess.run([*options, "-classpath", cp, "-d", classes, *sources], check=True)
        compiled = [(f.relative_to(classes).as_posix(), f) for f in sorted(classes.rglob("*.class"))]
        checks = classes / "tests"
        if test:
            tests = sorted((ROOT / "src/test/java").rglob("*.java"))
            subprocess.run([*options, "-classpath", str(classes) + os.pathsep + cp,
                            "-d", checks, *tests], check=True)
        for pixel in editions:
            out = artifact(pixel)
            out.parent.mkdir(exist_ok=True, parents=True)
            entries = compiled + list(resource_files(pixel))
            with zipfile.ZipFile(classes / out.name, "w") as jar:
                for name, path in entries:
                    entry = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
                    jar.writestr(entry, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            if test:
                java = compiler.with_name("java.exe" if os.name == "nt" else "java")
                test_cp = os.pathsep.join([str(checks), str(classes / out.name), cp])
                subprocess.run([java, "-classpath", test_cp, "wyverns.MeshSmokeTest"], cwd=tmp, check=True)
            (classes / out.name).replace(out)
            print(out.name, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="Check mesh binding and vertex transforms in each JAR")
    editions = parser.add_mutually_exclusive_group()
    editions.add_argument("--block", action="store_true", help="Build only the Minecraft block edition")
    editions.add_argument("--sculpt", action="store_true", help="Build only the realism edition")
    args = parser.parse_args()
    build([True] if args.block else [False] if args.sculpt else [True, False], args.test)
