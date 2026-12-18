#!/usr/bin/env python3
"""Build every pass configuration. usage: build.py [--out DIR] [--csv batch.csv] [--only F,G] [--roles hall,nurse]
CSV columns: family,role,variant,teacher,subject  (family = letter or name)."""
import argparse, csv, importlib, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from passlib import ROLES, export_config, safe

FAMS = {m.LETTER: m for m in (importlib.import_module(n) for n in
        ("fam_arch", "fam_ticket", "fam_cell", "fam_grip", "fam_pebble", "fam_key", "fam_tab"))}
BYNAME = {m.NAME.lower(): m for m in FAMS.values()}


def fam(key):
    key = key.strip()
    return FAMS.get(key.upper()) or BYNAME[key.lower()]


def validate_row(r):
    errs = []
    try: fam(r["family"])
    except KeyError: errs.append(f"unknown family {r['family']!r}")
    if r["role"] not in ROLES: errs.append(f"unknown role {r['role']!r}")
    if r["variant"] not in ("plain", "tracker", "window", "closed", "relief"): errs.append(f"unknown variant {r['variant']!r}")
    for k in ("teacher", "subject"):
        v = r.get(k, "")
        if not v or len(v) > 24: errs.append(f"{k} must be 1-24 characters")
        bad = [c for c in v if not (c.isalnum() or c in " .'\u2019-&")]
        if bad: errs.append(f"{k} has unsupported characters {bad}")
    return errs


def build_one(m, role, variant, teacher, subject, out):
    res = m.build(role, variant, teacher, subject)
    name = f"{m.LETTER}_{m.NAME}_{ROLES[role]['name']}_{variant.capitalize()}"
    if (teacher, subject) != ("Mr. Alex", "Science"):  # personalised
        name += "__" + safe(teacher) + "_" + safe(subject)
    meta = dict(res["meta"], family=m.NAME, letter=m.LETTER, role=role, variant=variant,
                teacher=teacher, subject=subject, size=list(m.SIZE))
    caps = meta.get("art", {})
    small = [c for c in caps.get("cap_teacher", []) + caps.get("cap_main", []) if c < 3.55]
    if small: meta["warning"] = f"cap heights {small} give strokes under 0.84 mm"
    export_config(res["parts"], os.path.join(out, f"{m.LETTER}_{m.NAME}"), name, meta)
    return name, meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out"); ap.add_argument("--csv"); ap.add_argument("--only"); ap.add_argument("--roles")
    a = ap.parse_args()
    jobs = []
    if a.csv:
        for i, r in enumerate(csv.DictReader(open(a.csv)), 2):
            r = {k: (v or "").strip() for k, v in r.items()}
            e = validate_row(r)
            if e: sys.exit(f"{a.csv} line {i}: " + "; ".join(e))
            jobs.append((fam(r["family"]), r["role"], r["variant"], r["teacher"], r["subject"]))
    else:
        for L, m in FAMS.items():
            if a.only and L not in a.only.upper().split(","): continue
            for role in ROLES:
                if a.roles and role not in a.roles.split(","): continue
                for v in getattr(m, "VARIANTS", ("plain", "tracker")):
                    jobs.append((m, role, v, "Mr. Alex", "Science"))
    for j in jobs:
        t = time.time(); name, meta = build_one(*j, a.out)
        print(f"{name:40s} {time.time()-t:5.1f}s", meta.get("warning", ""), flush=True)
