"""Build a read-only Savignac staging candidate and editorial crosswalk.
No media files are stored. References absent from the current API stay separate.
"""
import argparse
import collections
import datetime
import difflib
import json
import math
import re
import shutil
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import datatourisme_index_extended as indexer
from export_verify import write, segment
from build_staging import build
from export_verify import export

CENTER = (43.48883, 1.00875)
PRIORITY = {"patrimoine", "nature", "itineraires", "sports", "baignade", "loisirs", "terroir"}
HOST = "cdt31.media.tourinsoft.eu"

def clean(value):
    return " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", str(value or "").lower()).encode("ascii", "ignore").decode()))

def load_rows(base):
    index = json.loads((base / "index.json").read_text())
    rows = {r["id"]: r for r in index["records"]}
    assert len(rows) == len(index["records"])
    return rows

def details(base, state, uid):
    row = state[uid]
    path = (base / row["detail"]).resolve()
    assert path.is_relative_to(base.resolve())
    data = json.loads(path.read_text())
    assert data["fiche"]["uuid"] == uid
    return data

def candidates(data):
    return {m["url"]: m for m in data["normalized"].get("mediaCandidates", [])}

def eligible(m, today):
    u = urllib.parse.urlsplit(m["url"])
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        return False
    if not m.get("credits") or not any(str(c).strip() for c in m["credits"]):
        return False
    if re.search(r"\.(gpx|kml|kmz|pdf|mp4|webm|mov|mp3|wav|ogg)$", u.path, re.I):
        return False
    for p in m.get("rightsPeriods", []):
        try:
            if p.get("start") and datetime.date.fromisoformat(str(p["start"])[:10]) > today:
                return False
            if p.get("end") and datetime.date.fromisoformat(str(p["end"])[:10]) < today:
                return False
        except ValueError:
            return False
    return True

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def probe(url):
    # Explicit trusted host, HTTPS and default port only. HEAD, no redirects.
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname != HOST or u.username or u.password or u.port not in (None, 443):
        return "not_probed_host"
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Tourisme-mutualise-link-audit/1.0"})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=5) as response:
            return "image_header" if response.headers.get_content_type().startswith("image/") else "other_content_type"
    except urllib.error.HTTPError as e:
        return "http_" + str(e.code)
    except (OSError, ValueError):
        return "unconfirmed"

def crosswalk(editorial, rows, info):
    result = []
    for item in editorial:
        city, name = clean(item.get("commune")), clean(item.get("nom"))
        geo = item.get("geo") or {}
        lat, lon = geo.get("latitude"), geo.get("longitude")
        matches = []
        for uid, row in rows.items():
            label = clean(row.get("label"))
            if not name or not label:
                continue
            n = info[uid]
            locality = n["localities"]
            same_city = bool(city and city in locality)
            loc = row.get("location") or {}
            near = isinstance(lat, (int, float)) and isinstance(lon, (int, float)) and abs(loc.get("lat", 999)-lat) <= .02 and abs(loc.get("lon", 999)-lon) <= .03
            similarity = difflib.SequenceMatcher(None, name, label).ratio()
            if similarity < .65 or not (same_city or near):
                continue
            score = similarity + .3*same_city + .2*near
            matches.append((score, uid, row.get("label"), n["eligible"], same_city, bool(near)))
        matches.sort(key=lambda t: (-t[0], t[1]))
        result.append({"editorial_id":item["id"], "name":item["nom"], "commune":item.get("commune"), "visible_site":item.get("visible_site") is True, "suggestions":[{"uuid":m[1],"label":m[2],"score":round(m[0],3),"eligible_media":m[3],"same_city":m[4],"near_coordinates":m[5]} for m in matches[:5]]})
    return result

def run(a):
    today = datetime.datetime.now(datetime.timezone.utc).date()
    a.output.mkdir(parents=True, exist_ok=False)
    base = a.active / "savignac"
    old = load_rows(base)
    historic = load_rows(a.historic)
    raw = json.loads(a.raw.read_text())
    seen = set()
    inside, exceptions = [], []
    for record in raw["records"]:
        f = record["fiche"]
        uid = f["uuid"]
        if uid in seen:
            raise ValueError("Duplicate API UUID")
        seen.add(uid)
        loc = indexer.location(f, CENTER)
        if loc is None or not 0 <= loc["distanceKm"] <= 60:
            exceptions.append({"uuid":uid,"label":indexer.label(f.get("label")),"location":loc})
        else:
            inside.append(record)
    assert inside
    # Keep untouched original raw JSON in workflow artifact, with all exceptions.
    # An out-of-range record cannot be represented in the existing band contract.
    work = a.output.parent / "candidate-work"
    work.mkdir(exist_ok=False)
    raw_root = work / "raw"
    write(raw_root / "savignac.json", {**raw, "records":inside})
    fresh_root = work / "fresh"
    assert indexer.ZONES["savignac"] == CENTER
    indexer.ZONES = {"savignac": CENTER}
    indexer.build(fresh_root, raw_root)
    newbase = fresh_root / "savignac"
    meta = json.loads((newbase / "index.json").read_text())
    segment(newbase, meta, meta["records"])
    fresh = load_rows(newbase)
    assert set(fresh) == {r["fiche"]["uuid"] for r in inside}
    count = collections.Counter()
    by_group = collections.defaultdict(collections.Counter)
    withheld = []
    info = {}
    pending_probes = []
    for uid, row in fresh.items():
        data = details(newbase, fresh, uid)
        current = candidates(data)
        prior = candidates(details(base, old, uid)) if uid in old else {}
        legacy = candidates(details(a.historic, historic, uid)) if uid in historic else {}
        valid = [m for m in current.values() if eligible(m, today)]
        groups = row["taxonomy"]["groups"]
        for group in groups:
            by_group[group].update({"records":1,"with_media":bool(current),"with_eligible_reference":bool(valid)})
        count.update({"records":1,"with_media":bool(current),"with_eligible_reference":bool(valid),"additional_urls_vs_active":len(set(current)-set(prior)) if uid in old else 0,"records_gaining_urls_vs_active":bool(set(current)-set(prior)) if uid in old else 0,"newly_illustrated_vs_active":bool(current) and not prior if uid in old else 0})
        addresses = data["normalized"].get("addresses", [])
        localities = {clean(x.get("addressLocality")) for x in addresses if isinstance(x,dict)}
        info[uid] = {"eligible":len(valid),"localities":localities}
        missing = {}
        for origin, collection in [("active",prior),("historic",legacy)]:
            for url,m in collection.items():
                if url not in current:
                    if url not in missing:
                        missing[url] = {"media":m,"origins":[]}
                    missing[url]["origins"].append(origin)
        if missing:
            withheld.append({"uuid":uid,"label":row["label"],"references":list(missing.values())})
        if valid and PRIORITY.intersection(groups):
            pending_probes.append((row["location"]["distanceKm"],uid,valid[0]["url"],"fresh_priority"))
    absent = [{"uuid":uid,"label":old[uid]["label"],"location":old[uid]["location"],"references":list(candidates(details(base,old,uid)).values())} for uid in sorted(set(old)-set(fresh))]
    editorial = json.loads(a.editorial.read_text())
    matches = crosswalk(editorial, fresh, info)
    # First prioritize editorial suggestions, then nearest priority-category fiches.
    photo_probes = []
    for entry in matches:
        if not entry["visible_site"]:
            continue
        for match in entry["suggestions"][:1]:
            uid = match["uuid"]
            valid = [m for m in candidates(details(newbase, fresh, uid)).values() if eligible(m,today)]
            if valid:
                photo_probes.append((uid,valid[0]["url"],"editorial_suggestion"))
    photo_probes += [(uid,url,kind) for _,uid,url,kind in sorted(pending_probes)]
    checks, checked = [], set()
    for uid,url,kind in photo_probes:
        if url in checked:
            continue
        try:
            u = urllib.parse.urlsplit(url)
            if u.hostname != HOST or u.port not in (None,443):
                continue
        except ValueError:
            continue
        checked.add(url)
        checks.append({"uuid":uid,"url":url,"source":kind,"status":probe(url)})
        if len(checks) >= 30:
            break
    for entry in withheld:
        if len(checks) >= 40:
            break
        for record in entry["references"]:
            m = record["media"]
            url = m["url"]
            if url in checked or not eligible(m,today):
                continue
            try:
                u = urllib.parse.urlsplit(url)
                if u.hostname != HOST or u.port not in (None,443):
                    continue
            except ValueError:
                continue
            checked.add(url)
            checks.append({"uuid":entry["uuid"],"url":url,"source":"historical_only","status":probe(url)})
            break
    report = {"center":CENTER,"active_records":len(old),"historic_records":len(historic),"api_records":len(seen),"in_radius_records":len(fresh),"outside_or_missing_location":exceptions,"new_vs_active":len(set(fresh)-set(old)),"absent_vs_active":len(set(old)-set(fresh)),"coverage":dict(count),"categories":dict(by_group),"historic_or_active_media_absent_from_fresh":sum(len(r["references"]) for r in withheld),"editorial_records":len(editorial),"editorial_public":sum(x["visible_site"] for x in matches),"editorial_with_suggestions":sum(bool(x["suggestions"]) for x in matches),"editorial_public_with_suggestions":sum(x["visible_site"] and bool(x["suggestions"]) for x in matches),"head_probe_results":dict(collections.Counter(x["status"] for x in checks)),"method":"Staging only; editorial matches are suggestions, not confirmed links. HEAD image content type is indicative, not a browser test. Earlier missing URLs retained separately, not silently published."}
    write(a.output / "report.json", report)
    write(a.output / "editorial-crosswalk.json", matches)
    write(a.output / "withheld-media.json", withheld)
    write(a.output / "absent-active-records.json", absent)
    write(a.output / "link-probes.json", checks)
    shutil.copyfile(a.raw, a.output / "savignac-raw.json")
    # Replace only Savignac; the other two territories must remain identical.
    candidate = work / "source"
    candidate.mkdir()
    for zone in ("ispagnac","jalberterie"):
        shutil.copytree(a.active / zone, candidate / zone)
    shutil.move(str(newbase),str(candidate / "savignac"))
    db = work / "candidate.sqlite"
    build(candidate, db, a.revision)
    export(db, work / "roundtrip", candidate)
    import gzip, hashlib
    archive = a.output / "candidate.sqlite.gz"
    with db.open("rb") as src, archive.open("wb") as target:
        with gzip.GzipFile(fileobj=target, mode="wb", mtime=0) as compressed:
            shutil.copyfileobj(src, compressed)
    with archive.open("rb") as f:
        checksum = hashlib.file_digest(f,"sha256").hexdigest()
    write(a.output / "candidate-checksum.json", {"sha256":checksum,"source":a.revision})
    print(json.dumps({k:v for k,v in report.items() if k != "outside_or_missing_location"}, ensure_ascii=False))
    print("Geography exceptions preserved in report and complete raw artifact:",len(exceptions))

def self_test():
    today = datetime.date(2026,12,17)
    m = {"url":"https://cdt31.media.tourinsoft.eu/a.jpg","credits":["Office"],"rightsPeriods":[]}
    assert eligible(m,today)
    assert not eligible({**m,"credits":[]},today)
    assert not eligible({**m,"rightsPeriods":[{"end":"2026-01-01"}]},today)
    assert not eligible({**m,"url":"https://example.test/a.gpx"},today)
    assert probe("https://example.test/a.jpg") == "not_probed_host"
    assert clean("Cathédrale Sainte-Marie") == "cathedrale sainte marie"
    assert crosswalk([{"id":1,"nom":"Cathédrale Sainte-Marie","commune":"Lombez"}],{"u":{"label":"Cathédrale Sainte-Marie","location":{}}},{"u":{"eligible":1,"localities":{"lombez"}}})[0]["suggestions"][0]["uuid"] == "u"
    print("Self-tests passed")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--self-test",action="store_true")
    for arg in ("active","historic","raw","editorial","output"):
        p.add_argument("--"+arg,type=Path)
    p.add_argument("--revision")
    a = p.parse_args()
    if a.self_test:
        self_test()
    else:
        run(a)
