"""Run under the shared workflow concurrency group, with a clean main checkout."""
import json, subprocess, tempfile, sys
from pathlib import Path
from rotation import validate, digest

def gh(*args):
    return subprocess.check_output(["gh",*args],text=True).strip()

def git(*args):
    subprocess.run(["git",*args],check=True)

def publish(candidate):
    pointer=Path("snapshots/active.json")
    old=json.loads(pointer.read_text()) if pointer.exists() else []
    counts=validate(candidate)
    if old and any(counts[z]<0.8*n for z,n in old[0]["counts"].items()): raise ValueError("abnormal decrease")
    sha=digest(candidate)
    tag="snapshot-"+sha
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)
        archive=folder/"tourism.sqlite.gz"
        import shutil
        shutil.copyfile(candidate,archive)
        sums=folder/"SHA256SUMS"
        sums.write_text(sha+"  tourism.sqlite.gz\n")
        tags={x["tagName"] for x in json.loads(gh("release","list","--limit","100","--json","tagName"))}
        if tag not in tags:
            gh("release","create",tag,str(archive),str(sums),"--title","Verified tourism snapshot","--notes","Verified territorial data snapshot","--latest=false")
        download=folder/"download"
        download.mkdir()
        gh("release","download",tag,"--dir",str(download))
        if digest(download/archive.name)!=sha: raise ValueError("remote checksum")
        validate(download/archive.name)
    new=[{"tag":tag,"sha256":sha,"counts":counts}]+[x for x in old if x["tag"]!=tag][:1]
    if new!=old:
        pointer.parent.mkdir(exist_ok=True)
        pointer.write_text(json.dumps(new,indent=2)+"\n")
        git("add",str(pointer))
        git("commit","-m","Promote verified tourism snapshot")
        git("push","origin","HEAD:main")
    for entry in old:
        if entry["tag"] not in {x["tag"] for x in new}:
            gh("release","delete",entry["tag"],"--yes","--cleanup-tag")
    print("Active generations:",len(new))

if __name__=="__main__":
    publish(Path(sys.argv[1]))
