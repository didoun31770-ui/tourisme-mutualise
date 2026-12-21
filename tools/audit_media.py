"""Audit the validated candidate's media; no edits to SQLite or public data.
Inventory all references, keep prior-only candidates separate, and run a small
HEAD-only sample on recognized institutional Tourinsoft media hosts.
"""
import collections as C
import datetime as dt
import hashlib
import json
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TODAY = dt.datetime.now(dt.timezone.utc).date()
NON_IMAGE = re.compile(r"\.(gpx|kml|kmz|pdf|mp4|webm|mov|mp3|wav|ogg|zip|docx?|xlsx?)$",re.I)
MAX_PROBES, PER_HOST = 48, 8
def objects(v):
    return [x for x in (v if isinstance(v,list) else [v]) if isinstance(x,dict)]
def strings(v):
    if isinstance(v,str): return [v.strip()] if v.strip() else []
    if isinstance(v,list): return [s for x in v for s in strings(x)]
    if isinstance(v,dict): return strings(v.get("@fr",v.get("fr",v.get("@value",""))))
    return []
def url_parts(v):
    try:
        u=urllib.parse.urlsplit(v)
        if u.scheme in ("https","http") and u.hostname and not u.username and not u.password and u.port in (None,443,80):
            return u
    except (ValueError,TypeError):
        pass
    return None
def review(m):
    u=url_parts(m.get("url",""))
    if not u: return "invalid_url"
    if NON_IMAGE.search(u.path): return "not_image_extension"
    if not any(s.strip() for s in strings(m.get("credits"))): return "missing_credit"
    for p in objects(m.get("rightsPeriods")):
        try:
            if p.get("start") and dt.date.fromisoformat(str(p["start"])[:10])>TODAY: return "outside_rights_period"
            if p.get("end") and dt.date.fromisoformat(str(p["end"])[:10])<TODAY: return "outside_rights_period"
        except ValueError: return "unreadable_rights_period"
    if u.scheme!="https": return "http_only"
    return "candidate_with_credit_no_period_conflict"
def key(m):
    return json.dumps(m,sort_keys=True,ensure_ascii=False)
def raw_media(f):
    for k in ("hasMainRepresentation","hasRepresentation"):
        for m in objects(f.get(k)):
            annotations=objects(m.get("hasAnnotation"))
            credits=sorted(set(s for a in annotations for s in strings(a.get("credits"))))
            periods=[{"start":a.get("rightsStartDate"),"end":a.get("rightsEndDate")} for a in annotations if a.get("rightsStartDate") or a.get("rightsEndDate")]
            for res in objects(m.get("hasRelatedResource")):
                for url in strings(res.get("locator")):
                    yield {"url":url,"credits":credits,"rightsPeriods":periods,"origin":k,"resourceType":res.get("type")}
def rows(dbpath):
    with sqlite3.connect(dbpath.resolve().as_uri()+"?mode=ro",uri=True) as db:
        for zone,uid,idx,detail in db.execute("SELECT t.zone,t.id,t.index_json,v.detail FROM territory t JOIN variant v USING(id,digest) ORDER BY zone,id"):
            yield zone,uid,json.loads(idx),json.loads(detail)
def write(path,data):
    raw=json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)
    if "data:"+"image/" in raw.lower() or ";"+"base64," in raw.lower(): raise ValueError("Encoded media")
    path.write_text(raw,encoding="utf-8")
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
def trusted_host(url):
    u=url_parts(url)
    return u.hostname if u and u.scheme=="https" and u.port in (None,443) and u.hostname.endswith(".media.tourinsoft.eu") else None
def probe(url):
    if not trusted_host(url): return "not_probed_host"
    req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":"Tourisme-mutualise-link-audit/1.0"})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=6) as response:
            return "image_header" if response.headers.get_content_type().startswith("image/") else "other_content_type"
    except urllib.error.HTTPError as e:
        return "http_"+str(e.code)
    except (OSError,ValueError):
        return "unconfirmed"
def run(candidate, previous, archive, out):
    out.mkdir(parents=True,exist_ok=False)
    zones=C.defaultdict(C.Counter); groups=C.defaultdict(C.Counter); hosts=C.Counter()
    current={}; missing=[]; raw_omitted=[]; conflicts=[]; pool={}; old_only={}
    for z,uid,i,d in rows(candidate):
        n=d["normalized"]; cand=n.get("mediaCandidates") or []
        urls={m["url"] for m in cand}
        current.setdefault(uid,set()).update(urls)
        qualified=[m for m in cand if review(m)=="candidate_with_credit_no_period_conflict"]
        for counter in [zones[z]]+[groups[(z,g)] for g in i["taxonomy"]["groups"]]:
            counter.update({"records":1,"with_reference":bool(cand),"with_candidate_with_credit":bool(qualified),"without_reference":not cand,"without_candidate_with_credit":not qualified})
        for m in cand:
            url=m["url"]; status=review(m); zones[z]["references"]+=1; zones[z][status]+=1
            u=url_parts(url); hosts[u.hostname if u else "(invalid)"]+=1
            host=trusted_host(url)
            if host and status=="candidate_with_credit_no_period_conflict" and url not in pool:
                pool[url]=(z,uid,host,"current")
        raw=list(raw_media(d["fiche"]))
        alternate=C.defaultdict(list)
        for m in raw:
            if m["url"] not in urls:
                raw_omitted.append({"zone":z,"uuid":uid,"media":m})
            alternate[m["url"]].append(m)
        for url,variants in alternate.items():
            meta={key({"credits":m["credits"],"rightsPeriods":m["rightsPeriods"]}) for m in variants}
            if len(meta)>1:
                conflicts.append({"zone":z,"uuid":uid,"url":url,"variants":variants})
        if not qualified:
            localities=sorted({x.get("addressLocality") for x in objects(n.get("addresses")) if isinstance(x.get("addressLocality"),str)})
            missing.append({"zone":z,"uuid":uid,"label":i.get("label"),"localities":localities,"groups":i["taxonomy"]["groups"],"distanceKm":i["location"]["distanceKm"],"websites":n.get("websites",[]),"reason":"no_reference" if not cand else "no_candidate_with_credit"})
    # Prior-only references are never reinserted into current records.
    def keep(uid,m,origin):
        if uid not in current or m["url"] in current[uid]: return
        k=(uid,m["url"])
        a=old_only.setdefault(k,{"uuid":uid,"url":m["url"],"sources":[],"metadata":[]})
        if origin not in a["sources"]: a["sources"].append(origin)
        if m not in a["metadata"]: a["metadata"].append(m)
    for z,uid,i,d in rows(previous):
        for m in d["normalized"].get("mediaCandidates") or []: keep(uid,m,"previous_validated_snapshot")
    if archive.is_file():
        for entry in json.loads(archive.read_text()):
            for ref in entry["references"]: keep(entry["uuid"],ref["media"],"savignac_archived_campaign")
    # Sample old and current links separately, stratified across sources; no redirects.
    for a in old_only.values():
        u=a["url"]; host=trusted_host(u)
        if host and u not in pool and any(review(m)=="candidate_with_credit_no_period_conflict" for m in a["metadata"]):
            pool[u]=("historical",a["uuid"],host,"historical_only")
    buckets=C.defaultdict(list)
    for u,(z,uid,host,origin) in pool.items():
        buckets[(origin,host)].append((u,z,uid,host,origin))
    for k,b in buckets.items(): b.sort(key=lambda t:hashlib.sha256(t[0].encode()).hexdigest())
    host_count=C.Counter(); probes=[]; last={}
    for _ in range(PER_HOST):
        for k,b in sorted(buckets.items()):
            if len(probes)>=MAX_PROBES: break
            if not b or host_count[k[1]]>=PER_HOST: continue
            url,z,uid,host,origin=b.pop(0)
            time.sleep(max(0,1.0-(time.monotonic()-last.get(host,0))))
            result=probe(url); last[host]=time.monotonic(); host_count[host]+=1
            probes.append({"zone":z,"uuid":uid,"url":url,"host":host,"origin":origin,"result":result})
        if len(probes)>=MAX_PROBES: break
    missing.sort(key=lambda x:(x["zone"],x["distanceKm"],x["uuid"]))
    report={"date":TODAY.isoformat(),"zones":dict(zones),"groups":{z:{g:c for (zz,g),c in groups.items() if z==zz} for z in zones},"hosts":dict(hosts.most_common()),"raw_unrepresented_entries":len(raw_omitted),"conflicting_raw_metadata":len(conflicts),"historical_archive_available":archive.is_file(),"historical_unique_uuid_url_pairs":len(old_only),"historical_distinct_uuids":len({u for u,_ in old_only}),"historical_distinct_urls":len({u for _,u in old_only}),"official_site_queue":{z:sum(x["zone"]==z and bool(x["websites"]) for x in missing) for z in zones},"probe_results":{o:dict(C.Counter(x["result"] for x in probes if x["origin"]==o)) for o in ("current","historical_only")},"probe_hosts":dict(host_count),"limitations":"HEAD only, no visual check or permission guarantee; sample not representative of all 89169 URLs. Missing credits or restrictions stay flagged; raw conflicts require review. No data promoted."}
    write(out/"report.json",report)
    write(out/"missing-or-unconfirmed-media.json",missing)
    write(out/"raw-omitted-media.json",raw_omitted)
    write(out/"raw-media-conflicts.json",conflicts)
    write(out/"historical-only-media.json",list(old_only.values()))
    write(out/"head-probes.json",probes)
    print(json.dumps({k:v for k,v in report.items() if k not in ("groups","hosts")},ensure_ascii=False))
    print("Top hosts:",json.dumps(hosts.most_common(24)))
    for z in zones:
        print("Nearby non-illustrated official-site queue",z,json.dumps([x for x in missing if x["zone"]==z and x["websites"] and "hebergements" not in x["groups"]][:6],ensure_ascii=False))
if __name__=="__main__":
    if sys.argv[1:]==["--self-test"]:
        assert trusted_host("https://cdt31.media.tourinsoft.eu/a.jpg")
        assert not trusted_host("https://cdt31.media.tourinsoft.eu.example.org/a.jpg")
        assert not trusted_host("http://cdt31.media.tourinsoft.eu/a.jpg")
        assert review({"url":"https://cdt31.media.tourinsoft.eu/a.jpg","credits":["Office"]})=="candidate_with_credit_no_period_conflict"
        assert review({"url":"https://cdt31.media.tourinsoft.eu/a.pdf","credits":["Office"]})=="not_image_extension"
        assert review({"url":"https://cdt31.media.tourinsoft.eu/a.jpg","credits":[]})=="missing_credit"
        print("Media audit self-tests passed")
    else:
        run(*(Path(x) for x in sys.argv[1:]))
