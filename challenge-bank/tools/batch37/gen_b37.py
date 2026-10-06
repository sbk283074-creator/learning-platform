"""Batch 37 generator.

Writes every produced item into data/<subject>/batch37.json, then reports the
counts the standard asks a batch to record: items, marks, figure-bearing items,
lever spread, difficulty spread and paper distribution.
"""

import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import lib as L  # noqa: E402

MODULES = ["phys_a", "phys_b", "phys_c", "phys_d", "math_a", "math_b"]

all_items = []
for name in MODULES:
    mod = __import__(name)
    all_items.extend(mod.ITEMS)
    print("  loaded %-12s %d item(s)" % (name, len(mod.ITEMS)))

buckets = collections.defaultdict(list)
for q in all_items:
    buckets[q["subject"]].append(q)

out = 0
for subject, qs in sorted(buckets.items()):
    slug = {"Physics HL": "physics-hl",
            "Math AA HL": "math-aa-hl",
            "Computer Science HL": "computer-science-hl",
            "Business Management SL": "business-management-sl"}[subject]
    out += L.write("data/%s/batch37.json" % slug, qs)

print("\n=== batch 37 summary ===")
L.report(all_items)
print("  levers     :", dict(collections.Counter(
    q["difficulty_evidence"]["lever_type"] for q in all_items)))
print("  difficulty :", dict(sorted(collections.Counter(
    q["difficulty"] for q in all_items).items())))
print("  papers     :", dict(collections.Counter(
    (q["subject"], q["paper"]) for q in all_items)))
print("  assertions :", sum(len(q["verification"]["assertions"]) for q in all_items))
print("  by subject :", {s: len(v) for s, v in sorted(buckets.items())})
