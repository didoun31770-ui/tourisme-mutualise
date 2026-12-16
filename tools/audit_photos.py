#!/usr/bin/env python3
"""Audit photographique indépendant des fiches touristiques existantes."""
import argparse, collections, json, pathlib, urllib.parse

def audit(root, zone):
    folder = root / zone
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    bands = manifest["bands"]
    totals = collections.Counter()
    urls = set()
    domains = collections.Counter()
    sample_missing = []
    for band in bands:
        rows = json.loads((folder / band["file"]).read_text(encoding="utf-8"))
        if len(rows) != band["count"]:
            raise ValueError(f"Band count mismatch: {band['file']}")
        for row in rows:
            totals["records"] += 1
            detail = json.loads((folder / row["detail"]).read_text(encoding="utf-8"))
            candidates = detail.get("normalized", {}).get("mediaCandidates") or []
            if not candidates:
                totals["without_candidates"] += 1
                if len(sample_missing) < 20:
                    sample_missing.append({"id": row["id"], "label": row.get("label")})
            else:
                totals["with_candidates"] += 1
            for media in candidates:
                url = media.get("url", "")
                if not isinstance(url, str) or urllib.parse.urlsplit(url).scheme not in ("http", "https"):
                    totals["invalid_url_format"] += 1
                    continue
                totals["media_references"] += 1
                urls.add(url)
                domains[urllib.parse.urlsplit(url).netloc.lower()] += 1
                if media.get("credits"):
                    totals["with_credits"] += 1
                else:
                    totals["without_credits"] += 1
    assert totals["records"] == totals["with_candidates"] + totals["without_candidates"]
    return {"zone": zone, "source": "existing published export", "totals": dict(totals),
            "unique_media_urls": len(urls), "top_media_hosts": domains.most_common(15),
            "sample_missing": sample_missing,
            "notes": ["No media downloaded", "No HTTP validation of remote URLs",
                      "No rights clearance inferred from credits", "No source JSON changed"]}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=pathlib.Path, required=True)
    p.add_argument("--zone", choices=["savignac", "ispagnac", "jalberterie"], default="savignac")
    p.add_argument("--output", type=pathlib.Path, required=True)
    args = p.parse_args()
    result = audit(args.root, args.zone)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "sample_missing"}, ensure_ascii=False))
