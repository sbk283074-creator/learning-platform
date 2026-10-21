"""Batch 35 generator.

Writes every produced item into data/<subject>/batch35.json, then reports the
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

all_items = []


def register(module_name):
    mod = __import__(module_name)
    all_items.extend(mod.ITEMS)
    print("  loaded %-18s %d item(s)" % (module_name, len(mod.ITEMS)))


for name in ("phys_p2_a", "phys_p2_b", "phys_p2_c"):
    register(name)

buckets = collections.defaultdict(list)
for q in all_items:
    buckets[q["subject"]].append(q)

out = 0
for subject, qs in buckets.items():
    slug = {"Physics HL": "physics-hl",
            "Math AA HL": "math-aa-hl",
            "Computer Science HL": "computer-science-hl",
            "Business Management SL": "business-management-sl"}[subject]
    out += L.write("data/%s/batch35.json" % slug, qs)

print("\n=== batch 35 summary ===")
L.report(all_items)
print("  levers     :", dict(collections.Counter(
    q["difficulty_evidence"]["lever_type"] for q in all_items)))
print("  difficulty :", dict(sorted(collections.Counter(
    q["difficulty"] for q in all_items).items())))
print("  papers     :", dict(collections.Counter(
    (q["subject"], q["paper"]) for q in all_items)))
print("  assertions :", sum(len(q["verification"]["assertions"]) for q in all_items))
