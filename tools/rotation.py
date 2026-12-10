"""Single-writer snapshot store. Atomic manifest is the publication boundary."""
import gzip, hashlib, json, os, shutil, sqlite3, tempfile
from pathlib import Path

def digest(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def validate(p):
    with tempfile.TemporaryDirectory() as d:
        db=Path(d)/"restore.sqlite"
        with gzip.open(p,"rb") as src, db.open("wb") as dst: shutil.copyfileobj(src,dst)
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as c:
            if c.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]: raise ValueError("integrity")
            if c.execute("PRAGMA foreign_key_check").fetchone(): raise ValueError("foreign keys")
            counts=dict(c.execute("SELECT zone,count(*) FROM territory GROUP BY zone"))
            if set(counts)!={"ispagnac","jalberterie","savignac"} or min(counts.values())<=0: raise ValueError("territories")
        return counts

def promote(root,candidate):
    root.mkdir(parents=True,exist_ok=True)
    pointer=root/"active.json"
    old=json.loads(pointer.read_text()) if pointer.exists() else []
    counts=validate(candidate)
    if old and any(counts[z]<0.8*n for z,n in old[0]["counts"].items()): raise ValueError("abnormal decrease")
    sha=digest(candidate)
    if old and old[0]["sha256"]==sha: return old
    name=sha+".sqlite.gz"
    dest=root/name
    with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:
        temp=Path(f.name)
        try:
            with candidate.open("rb") as src: shutil.copyfileobj(src,f)
            f.flush(); os.fsync(f.fileno())
            if digest(temp)!=sha: raise ValueError("copy integrity")
            os.replace(temp,dest)
        finally: temp.unlink(missing_ok=True)
    new=[{"file":name,"sha256":sha,"counts":counts}]+[x for x in old if x["sha256"]!=sha][:1]
    with tempfile.NamedTemporaryFile(mode="w",dir=root,delete=False) as f:
        json.dump(new,f); f.flush(); os.fsync(f.fileno()); temp=Path(f.name)
    os.replace(temp,pointer)
    for p in root.glob("*.sqlite.gz"):
        if p.name not in {x["file"] for x in new}: p.unlink()
    return new

def restore(root,target):
    for entry in json.loads((root/"active.json").read_text()):
        p=root/entry["file"]
        try:
            if digest(p)!=entry["sha256"]: continue
            validate(p)
            with gzip.open(p,"rb") as src,target.open("wb") as dst: shutil.copyfileobj(src,dst)
            return entry
        except (OSError,ValueError,sqlite3.Error,EOFError): continue
    raise ValueError("No valid backup")
