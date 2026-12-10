import json,sqlite3,sys
from pathlib import Path
from audit import audit

def write(path,obj):
    raw=json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False)
    if "data:"+"image/" in raw.lower() or ";"+"base64," in raw.lower(): raise ValueError("Encoded resource")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(raw,encoding="utf-8")

def segment(base,meta,rows):
    bands={n:[] for n in (5,10,20,30,40,50,60)}
    for row in rows:
        d=row["location"]["distanceKm"]
        if not 0<=d<=60: raise ValueError("Invalid distance")
        bands[next(n for n in bands if d<=n)].append(row)
    manifest={"radiusKm":60,"generated":meta["generated"],"bands":[]}
    for n,records in bands.items():
        name=f"band-{n}.json"
        write(base/name,records)
        manifest["bands"].append({"maxKm":n,"file":name,"count":len(records),"bytes":(base/name).stat().st_size})
    write(base/"manifest.json",manifest)

def export(database,target,source=None,segment_path=None):
    target.mkdir(exist_ok=False)
    with sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True) as db:
        for zone in ("ispagnac","jalberterie","savignac"):
            base=target/zone
            meta=json.loads(db.execute("SELECT value FROM metadata WHERE key=?",("index:"+zone,)).fetchone()[0])
            rows=[]
            for idx,detail in db.execute("SELECT t.index_json,v.detail FROM territory t JOIN variant v USING(id,digest) WHERE zone=?",(zone,)):
                row=json.loads(idx)
                path=(base/row["detail"]).resolve()
                if not path.is_relative_to(base.resolve()): raise ValueError("Invalid path")
                write(path,json.loads(detail))
                rows.append(row)
            rows.sort(key=lambda r:(r["location"]["distanceKm"] if r["location"] else float("inf"),r["id"]))
            write(base/"index.json",{**meta,"records":rows})
            segment(base,meta,rows)
            if source is None: continue
            original=source/zone
            expected={p.relative_to(original) for p in original.rglob("*.json")}
            actual={p.relative_to(base) for p in base.rglob("*.json")}
            assert expected==actual,(zone,expected-actual,actual-expected)
            for path in expected:
                assert json.loads((base/path).read_text())==json.loads((original/path).read_text()),(zone,str(path))
            print(zone,len(rows),"records; identical JSON content:",len(expected),"files")
    print(json.dumps(audit(target),indent=2))

if __name__=="__main__":
    export(*(Path(x) for x in sys.argv[1:]))
