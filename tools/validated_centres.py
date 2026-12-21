"""Single source of truth for the three user-validated 60 km centers.
Coordinates only; no private street addresses. Guard the pinned collector and indexer.
"""
import ast
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

CENTERS = {
    "ispagnac": (44.371538, 3.534206),
    "jalberterie": (44.137673, 1.897659),
    "savignac": (43.48883, 1.00875),
}
PINNED = {"ispagnac": (44.37, 3.535), "jalberterie": (44.16, 1.89), "savignac": (43.52, .98)}
SCRIPTS = ("datatourisme_collect_radius.py", "datatourisme_index_extended.py")

def read_zones(code):
    matches = [node for node in ast.parse(code).body
               if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ZONES" for t in node.targets)]
    if len(matches) != 1:
        raise ValueError("Expected one top-level ZONES assignment")
    return ast.literal_eval(matches[0].value)

def patch_source(root):
    patches = []
    for name in SCRIPTS:
        path = root / "tools" / name
        code = path.read_text(encoding="utf-8")
        if read_zones(code) != PINNED:
            raise ValueError(f"{name}: pinned centers changed; review before collection")
        patched, count = re.subn(r"^ZONES\s*=\s*\{[^\n]*\}$", "ZONES = " + repr(CENTERS), code, flags=re.M)
        if count != 1 or read_zones(patched) != CENTERS:
            raise ValueError(f"{name}: validated centers not installed")
        compile(patched, str(path), "exec")
        patches.append((path, patched))
    for path, code in patches:
        path.write_text(code, encoding="utf-8")
    print("Collector and indexer centers:", json.dumps(CENTERS))

def distance_km(lat,lon,center):
    a,b=map(math.radians,center)
    c,d=map(math.radians,(lat,lon))
    h=math.sin((c-a)/2)**2+math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2
    return 6371*2*math.asin(math.sqrt(min(1,max(0,h))))

def verify_database(path):
    counts = dict.fromkeys(CENTERS,0)
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        if db.execute("PRAGMA integrity_check").fetchall()!=[("ok",)] or db.execute("PRAGMA foreign_key_check").fetchall():
            raise ValueError("Database integrity")
        for zone,uid,idx in db.execute("SELECT zone,id,index_json FROM territory"):
            row=json.loads(idx)
            loc=row["location"]
            lat,lon,d=loc["lat"],loc["lon"],loc["distanceKm"]
            if not all(math.isfinite(x) for x in (lat,lon,d)) or not (-90<=lat<=90 and -180<=lon<=180):
                raise ValueError((zone,uid,"bad coordinates"))
            expected=distance_km(lat,lon,CENTERS[zone])
            if not 0<=d<=60 or abs(d-round(expected,2))>0.00001:
                raise ValueError((zone,uid,"distance mismatch",d,round(expected,2)))
            counts[zone]+=1
    if not all(counts.values()):
        raise ValueError("Empty territory")
    print("Distances rechecked using validated centers:", json.dumps(counts))
    return counts

if __name__=="__main__":
    action, path = sys.argv[1:]
    if action=="patch":
        patch_source(Path(path))
    elif action=="verify":
        verify_database(Path(path))
    else:
        raise SystemExit("Use patch SOURCE or verify DATABASE")
