"""Read-only audit of existing territorial exports. Aggregate output only."""
import json, sys
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit

def audit(root):
    ids=Counter()
    urls=set()
    media_count=0
    report={}
    for zone in ("ispagnac","jalberterie","savignac"):
        base=root/zone
        index=json.loads((base/"index.json").read_text())
        assert index["radiusKm"]==60
        seen=set()
        counts=Counter()
        for row in index["records"]:
            uid=row["id"]
            assert uid not in seen
            seen.add(uid)
            ids[uid]+=1
            path=(base/row["detail"]).resolve()
            assert path.is_relative_to(base.resolve())
            raw=path.read_text()
            assert "data:"+"image/" not in raw.lower() and ";"+"base64," not in raw.lower()
            detail=json.loads(raw)
            assert detail["fiche"]["uuid"]==uid
            counts["detail_bytes"]+=path.stat().st_size
            media=detail["normalized"]["mediaCandidates"]
            counts["illustrated"]+=bool(media)
            for m in media:
                url=m["url"]
                assert urlsplit(url).scheme in ("http","https")
                urls.add(url)
                media_count+=1
                counts["media_references"]+=1
                counts["with_credits"]+=bool(m.get("credits"))
                counts["with_rights_period"]+=bool(m.get("rightsPeriods"))
                counts["rights_verified_flag"]+=m.get("rightsVerified") is True
        assert seen
        report[zone]={"records":len(seen),"total_bytes":sum(p.stat().st_size for p in base.rglob("*") if p.is_file()),**counts}
    return {"territories":report,"unique_records":len(ids),"total_records":sum(ids.values()),"shared_records":sum(n>1 for n in ids.values()),"unique_media_urls":len(urls),"media_references":media_count,"note":"URL uniqueness is not image-content uniqueness; rights flags are not legal verification. No HTTP probes or image downloads."}

if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
