#!/usr/bin/env python3
"""Automated DoD validation gate for amr-kg (TRUST-03 CARD/WHO exclusion, KG-04 stamps & 8 queries)."""

from __future__ import annotations

import gzip
import json
import re
import sys
from pathlib import Path

import samyama

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from etl.build_amr_kg import build_kg
from etl.sgsnap_io import load_sgsnap_into_embedded

SNAP_PATH = ROOT / "data" / "snapshots" / "amr-kg.sgsnap"
QUERIES_FILE = ROOT / "queries" / "amr-kg.sgqueries"


def main() -> int:
    info = build_kg()
    print(f"[BUILD] {info['path']} -> {info['node_count']:,} nodes, {info['edge_count']:,} edges ({info['bytes']:,} B)")

    forbidden = ("card", "mcmaster", "who-gho", "cc by-nc", "non-commercial")
    with gzip.open(SNAP_PATH, "rt", encoding="utf-8") as gz:
        hdr = json.loads(gz.readline())
        assert "queries" in hdr and hdr["queries"].get("sha256")
        for line in gz:
            rec = json.loads(line)
            if rec.get("t") in ("n", "e"):
                p = rec.get("props", {})
                assert p.get("provenance") == "public-primary" and p.get("source") and p.get("license")
                s = (str(p["source"]) + " " + str(p["license"])).lower()
                for tok in forbidden:
                    assert tok not in s, f"TRUST-03 forbidden license/source ({tok}) in {rec}"
    print(f"[PASS] TRUST-03 & KG-04 verified across {info['node_count']:,} nodes & {info['edge_count']:,} edges (0 CARD / 0 WHO NC-SA)")

    client = samyama.SamyamaClient.embedded()
    loaded = load_sgsnap_into_embedded(client, SNAP_PATH, "default")
    print(f"[PASS] Loaded into SamyamaClient.embedded(): {loaded['nodes']:,} nodes, {loaded['edges']:,} edges")

    blocks: list[tuple[str, str]] = []
    cur_t, cur_l = "", []
    for ln in QUERIES_FILE.read_text(encoding="utf-8").splitlines():
        if ln.startswith("// @query "):
            if cur_l and "".join(cur_l).strip():
                blocks.append((cur_t, "\n".join(cur_l).strip()))
                cur_l = []
            cur_t = ln[len("// @query ") :].split("|", 1)[0].strip()
        elif not ln.strip().startswith("//"):
            cur_l.append(ln)
    if cur_l and "".join(cur_l).strip():
        blocks.append((cur_t, "\n".join(cur_l).strip()))

    for idx, (title, cyp) in enumerate(blocks, 1):
        res = client.query(re.sub(r";\s*$", "", cyp), "default")
        rows = res.records() if callable(res.records) else res.records
        assert len(rows) >= 1, f"Query {idx} ({title}) returned 0 rows!"
        print(f"[PASS] Query {idx:02d}: {title} -> {len(rows)} rows")

    print("\nALL AMR-KG SHOWCASE QUERIES & TRUST-03 GATES PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
