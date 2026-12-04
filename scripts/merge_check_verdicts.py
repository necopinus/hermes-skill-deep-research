#!/usr/bin/env python3
"""Merge Round-3 checker verdicts onto a claims register.

Reads drafts/check_*.jsonl (one JSON verdict per line) in a report directory and
merges them onto claims.jsonl per references/claims-registry-operations.md:
- each verdict merges onto a COPY of the original claim by claim_id (the original
  record is never replaced by the checker's response);
- verdict aliases normalized to confirmed/refuted/corrected;
- confirmed -> validated, refuted -> discarded (notes required),
  corrected -> original superseded with a superseded_by link, and the checker's
  corrected claim appended with the next sequential Cn (round 3, candidate,
  supersedes the original) so it must be re-checked by a new agent;
- checker temp IDs (e.g. "CK3-1") are renumbered to the register's Cn space.

Run scripts/claims_check.py afterwards. Verdicts with unknown claim_ids are
reported, not silently dropped.

Usage: python3 merge_check_verdicts.py --report-dir ~/workspace/research/<Topic>_Research_<date>
"""
import argparse
import glob
import json
import os
import sys

ALIAS = {
    "supported": "confirmed",
    "supported_with_caveat": "confirmed",
    "supported_caveat": "confirmed",
    "ok": "confirmed",
    "true": "confirmed",
    "false": "refuted",
    "wrong": "refuted",
    "fix": "corrected",
}
SCHEMA_KEYS = {
    "claim_id", "statement", "kind", "source_id", "source_url",
    "evidence_quote", "quote_locator", "provenance_tier", "fetched_at",
    "authored_by", "round", "lifecycle", "supersedes", "superseded_by", "check",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report-dir", required=True)
    args = ap.parse_args()
    claims_path = os.path.join(args.report_dir, "claims.jsonl")
    check_glob = os.path.join(args.report_dir, "drafts", "check_*.jsonl")

    claims = [json.loads(l) for l in open(claims_path) if l.strip()]
    by_id = {c["claim_id"]: c for c in claims}
    next_id = len(claims) + 1

    verdicts = []
    for path in sorted(glob.glob(check_glob)):
        for ln, line in enumerate(open(path), 1):
            line = line.strip()
            if not line:
                continue
            try:
                verdicts.append(json.loads(line))
            except json.JSONDecodeError as e:
                sys.exit(f"BAD JSON {path}:{ln}: {e}")

    seen = {}
    stats = {"confirmed": 0, "refuted": 0, "corrected": 0, "unknown_claims": 0}
    new_claims = []
    for v in verdicts:
        cid = v.get("claim_id")
        if cid in seen:
            sys.exit(f"claim {cid} checked twice: {seen[cid]} and {v.get('checker')}")
        seen[cid] = v.get("checker")
        if cid not in by_id:
            stats["unknown_claims"] += 1
            print(f"WARNING: verdict for unknown claim {cid} ({v.get('checker')})")
            continue
        verdict = str(v.get("verdict", "")).lower().strip()
        verdict = ALIAS.get(verdict, verdict)
        if verdict not in ("confirmed", "refuted", "corrected"):
            sys.exit(f"bad verdict {verdict!r} for {cid}")
        claim = by_id[cid]
        check = {
            "checker": v.get("checker", "unknown"),
            "checked_at": v.get("checked_at", ""),
            "verdict": verdict,
            "notes": v.get("notes", ""),
            "corrected_claim_id": None,
        }
        claim["check"] = check
        stats[verdict] += 1
        if verdict == "confirmed":
            claim["lifecycle"] = "validated"
        elif verdict == "refuted":
            claim["lifecycle"] = "discarded"
            if not check["notes"]:
                sys.exit(f"refuted verdict for {cid} without notes")
        else:
            cc = v.get("corrected_claim")
            if not cc:
                sys.exit(f"corrected verdict for {cid} without corrected_claim record")
            new_id = f"C{next_id}"
            next_id += 1
            rec = {k: cc[k] for k in (
                "statement", "kind", "source_id", "source_url", "evidence_quote")}
            rec.update({
                "claim_id": new_id,
                "quote_locator": cc.get("quote_locator"),
                "provenance_tier": cc["provenance_tier"],
                "fetched_at": cc["fetched_at"],
                "authored_by": cc.get("authored_by", v.get("checker", "R3")),
                "round": 3,
                "lifecycle": "candidate",
                "supersedes": cid,
            })
            extra = set(rec) - SCHEMA_KEYS
            if extra:
                sys.exit(f"corrected claim for {cid} leaks non-schema keys: {extra}")
            claim["lifecycle"] = "superseded"
            claim["superseded_by"] = new_id
            check["corrected_claim_id"] = new_id
            new_claims.append(rec)

    unchecked = [c["claim_id"] for c in claims if "check" not in c]
    if unchecked:
        print(f"WARNING: {len(unchecked)} claims have no check verdict: {unchecked[:20]}")

    with open(claims_path, "w") as f:
        for c in claims + new_claims:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    print(f"verdicts merged: {stats}")
    print(f"corrected claims appended (round 3, candidate): {len(new_claims)}")
    lifecycles = {}
    for c in claims + new_claims:
        lifecycles[c["lifecycle"]] = lifecycles.get(c["lifecycle"], 0) + 1
    print(f"register now: {len(claims) + len(new_claims)} claims, {lifecycles}")


if __name__ == "__main__":
    main()
