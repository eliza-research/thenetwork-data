import hashlib
import json
from collections import Counter
from pathlib import Path
from shutil import copyfile

root = Path(__file__).resolve().parent.parent
old, new = root / "v1", root / "v2"
for name in ("intents.jsonl", "edges.jsonl", "presence.jsonl", "hidden_truth.jsonl"):
    copyfile(old / name, new / name)

source = json.loads((old / "manifest.json").read_text())
for name, entry in source["files"].items():
    content = (new / name).read_bytes()
    entry["sha256"] = hashlib.sha256(content).hexdigest()
    entry["records"] = len(content.splitlines())
facets = [json.loads(row) for row in (new / "facets.jsonl").read_text().splitlines()]
source["counts"].update(
    facets=len(facets),
    facetsByScope=Counter(row["scope"] for row in facets),
    facetsBySource=Counter(row["source"] for row in facets),
    interviews=sum(":interview:" in row["id"] for row in facets),
)
source["supplements"] = {}
for name in ("dating.jsonl", "birth_truth.jsonl"):
    content = (new / name).read_bytes()
    source["supplements"][name] = dict(sha256=hashlib.sha256(content).hexdigest(), records=len(content.splitlines()))
source.update(
    datasetVersion="v2", generatorVersion="synthetic-gen 1.2.1 + profile enrichment v2",
    generatedAt="2026-12-17", baseRevision="6aa2923ef5b7877b600b252f87e1de1462a7137a",
    notes=source["notes"][:3] + [
        "Model and generator hash fields describe the original v1 population. Enrichment uses original authored scenes, deterministic interview rules and fictional birth charts.",
        "A birth time or sign describes a fictional character. Neither is a ranking feature.",
        "The original hidden truth, intent, presence and edge rows are unchanged. Interview details are additional disclosed observations. Age misstatements remain adversarial fixtures.",
        "The Network simulation uses six JSONL files. The optional dating replay uses separate scripted registrations. Birth truth and art stay offline."
    ]
)
(new / "manifest.json").write_text(json.dumps(source, indent=2, ensure_ascii=False) + "\n")

def keyed(folder, name):
    lines = (folder / (name + ".jsonl")).read_text().splitlines()
    records = {r["id"]: r for r in map(json.loads, lines)}
    assert len(records) == len(lines)
    return records


before, after = keyed(old, "facets"), keyed(new, "facets")
changed = []
for key, row in before.items():
    current = after[key]
    if current == row:
        continue
    assert row["kind"] == "offer" and {**row, "tags": current["tags"]} == current
    changed.append(dict(id=key, value=row["value"], oldTags=row["tags"], newTags=current["tags"]))
members, enriched = keyed(old, "members"), keyed(new, "members")
assert members.keys() == enriched.keys()
fields = Counter()
for key, row in members.items():
    current = enriched[key]
    assert {**row, "profile": current["profile"]} == current
    profile, original = current["profile"], row["profile"]
    fields.update(k for k in set(profile) | set(original) if profile.get(k) != original.get(k))
report = {
    "synthetic": True, "comparedWith": source["baseRevision"],
    "changedProfileFields": dict(sorted(fields.items())),
    "unchangedFiles": ["edges.jsonl", "hidden_truth.jsonl", "intents.jsonl", "presence.jsonl"],
    "newFacetKinds": Counter(r["kind"] for k, r in after.items() if k not in before),
    "offersChanged": len(changed), "changes": changed
}
(new / "changes.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
