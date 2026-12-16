#!/usr/bin/env python3
"""Compare a fresh Savignac API collection to the existing export; read-only."""
import argparse, collections, json, math
from pathlib import Path
from datatourisme_normalize import normalize

CENTER=(43.48883,1.00875)
def km(lat,lon):
    a,b,c,d=map(math.radians,(CENTER[0],CENTER[1],lat,lon))
    h=math.sin((c-a)/2)**2+math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2
    return 12742*math.asin(min(1,math.sqrt(h)))
def loc(f):
    for p in f.get("isLocatedAt") or []:
        try:
            geo=p["geo"];return float(geo["latitude"]),float(geo["longitude"])
        except (KeyError,ValueError,TypeError):continue
    return None
def run(oldroot, fresh):
    manifest=json.loads((oldroot/"manifest.json").read_text())
    old={}
    for band in manifest["bands"]:
        rows=json.loads((oldroot/band["file"]).read_text())
        assert len(rows)==band["count"]
        for row in rows:
            old[row["id"]]=row
    raw=json.loads(fresh.read_text())
    incoming={r["fiche"]["uuid"]:r["fiche"] for r in raw["records"]}
    if len(incoming)!=len(raw["records"]):raise ValueError("Duplicate UUID in fresh collection")
    counts=collections.Counter()
    examples=[]
    for uid,f in incoming.items():
        p=loc(f)
        if p is None:counts["fresh_missing_coordinates"]+=1;continue
        distance=km(*p)
        if distance>60.01:counts["outside_60km"]+=1;continue
        counts["fresh_inside_60km"]+=1
        if uid not in old:counts["new_geographic_records"]+=1
        new_urls={m["url"] for m in normalize(f)["mediaCandidates"]}
        if uid in old:
            detail=json.loads((oldroot/old[uid]["detail"]).read_text())
            old_urls={m["url"] for m in detail["normalized"]["mediaCandidates"]}
            if not old_urls:counts["old_without_media_in_fresh_area"]+=1
            added=new_urls-old_urls
            if added:
                counts["records_with_additional_media"]+=1
                counts["new_media_urls_on_existing_records"]+=len(added)
                if not old_urls:counts["previously_without_media_now_with_media"]+=1
                if len(examples)<20:examples.append({"id":uid,"label":old[uid]["label"],"new_urls":len(added)})
            if old_urls-new_urls:counts["records_with_missing_previous_urls"]+=1
        else:
            counts["media_urls_on_new_geographic_records"]+=len(new_urls)
    counts["existing_records"]=len(old)
    counts["fresh_records"]=len(incoming)
    counts["old_records_absent_from_fresh"]=len(set(old)-set(incoming))
    return {"center":CENTER,"radius_km":60,"counts":dict(counts),"examples":examples,
            "policy":"staging only; no source files modified; no images downloaded; rights not verified"}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--oldroot",type=Path,required=True)
    p.add_argument("--fresh",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=run(a.oldroot,a.fresh)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result["counts"],ensure_ascii=False,indent=2))
