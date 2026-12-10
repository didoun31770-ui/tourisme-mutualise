import sqlite3,json,sys,hashlib
from pathlib import Path
from audit import audit

def build(root,target,revision):
    report=audit(root)
    if target.exists(): raise FileExistsError(target)
    db=sqlite3.connect(target)
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
        CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        CREATE TABLE poi(id TEXT PRIMARY KEY);
        CREATE TABLE variant(id TEXT REFERENCES poi(id), digest TEXT, detail TEXT NOT NULL, PRIMARY KEY(id,digest));
        CREATE TABLE territory(zone TEXT,id TEXT,digest TEXT,index_json TEXT NOT NULL,PRIMARY KEY(zone,id),FOREIGN KEY(id,digest) REFERENCES variant(id,digest));
        CREATE TABLE media(url TEXT PRIMARY KEY);
        CREATE TABLE poi_media(id TEXT,digest TEXT,url TEXT REFERENCES media(url),annotation TEXT NOT NULL,PRIMARY KEY(id,digest,url),FOREIGN KEY(id,digest) REFERENCES variant(id,digest));
        """)
        with db:
            db.execute("INSERT INTO metadata VALUES (?,?)",("source_revision",revision))
            for zone in ("ispagnac","jalberterie","savignac"):
                base=root/zone
                index=json.loads((base/"index.json").read_text())
                db.execute("INSERT INTO metadata VALUES (?,?)",("index:"+zone,json.dumps({k:v for k,v in index.items() if k!="records"},ensure_ascii=False)))
                for row in index["records"]:
                    uid=row["id"]
                    detail=json.loads((base/row["detail"]).read_text())
                    raw=json.dumps(detail,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
                    digest=hashlib.sha256(raw.encode()).hexdigest()
                    db.execute("INSERT OR IGNORE INTO poi VALUES (?)",(uid,))
                    db.execute("INSERT OR IGNORE INTO variant VALUES (?,?,?)",(uid,digest,raw))
                    db.execute("INSERT INTO territory VALUES (?,?,?,?)",(zone,uid,digest,json.dumps(row,ensure_ascii=False)))
                    for m in detail["normalized"]["mediaCandidates"]:
                        db.execute("INSERT OR IGNORE INTO media VALUES (?)",(m["url"],))
                        db.execute("INSERT OR IGNORE INTO poi_media VALUES (?,?,?,?)",(uid,digest,m["url"],json.dumps(m,ensure_ascii=False)))
            for table,key in (("poi","unique_records"),("territory","total_records"),("media","unique_media_urls")):
                assert db.execute("SELECT count(*) FROM "+table).fetchone()[0]==report[key]
            assert db.execute("PRAGMA integrity_check").fetchone()==("ok",)
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
            for zone in ("ispagnac","jalberterie","savignac"):
                base=root/zone
                for index_json,detail_json in db.execute("SELECT t.index_json,v.detail FROM territory t JOIN variant v USING(id,digest) WHERE zone=?",(zone,)):
                    row=json.loads(index_json)
                    assert json.loads(detail_json)==json.loads((base/row["detail"]).read_text())
            print(json.dumps({"audit":report,"variants":db.execute("SELECT count(*) FROM variant").fetchone()[0],"conflicting_ids":db.execute("SELECT count(*) FROM (SELECT id FROM variant GROUP BY id HAVING count(*)>1)").fetchone()[0]},indent=2))
    except BaseException:
        db.close()
        target.unlink(missing_ok=True)
        raise
    finally:
        db.close()
    print("SQLite bytes:",target.stat().st_size)

if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
