import hashlib
import json
import random
import re
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "v2"
read = lambda f: map(json.loads, (root / (f + ".jsonl")).read_text().splitlines())
answers = defaultdict(list)
for f in read("facets"):
    if f["source"] == "chat" and f["confirmedByMember"] and not f["inferred"]:
        answers[f["memberId"]].append(f)

postal = {
    "DUMBO": "11201", "Portola": "94134", "Russian Hill": "94109", "NoPa": "94117",
    "Japantown": "94115", "Duboce Triangle": "94114", "Lower Haight": "94117",
    "Cole Valley": "94117", "Pacific Heights": "94115", "Cow Hollow": "94123",
}
days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
def date_registration(m):
    key = m["id"]
    rng = random.Random(hashlib.sha256(("slop-v2/" + key).encode()).digest())
    profile = m["profile"]
    area = profile["neighborhood"]
    place = "zip:" + postal[area] if area in postal else "area:" + re.sub("[^a-z]+", "_", area.lower()).strip("_")
    facts = answers[key]
    stated = [tag for f in facts if f["kind"] == "preference" for tag in f["tags"]
              if tag.startswith(("romance:is:", "romance:age:", "romance:seeks:"))]
    assert all(any(t.startswith(prefix) for t in stated) for prefix in ["romance:is:", "romance:age:", "romance:seeks:"])
    hobbies = sorted(set(f["tags"][0] for f in facts if f["kind"] == "interest" and
                         f["scope"] in ["shareable", "matchable"] and f["tags"]))
    slots = sorted(set(t[8:] + "_eve" for f in facts if f["kind"] == "availability_pattern"
                       for t in f["tags"] if t.startswith("evening:") and t[8:] in days))
    if not slots:
        slots = sorted(rng.sample([s + "_eve" for s in days] + ["sat_day", "sun_day"], rng.choice([1,2,3])))
    miles = rng.choice([3, 5, 8, 12, 15, 25])
    goal = rng.choice(["long_term", "long_term", "unsure", "casual"])
    return dict(memberId=key, synthetic=True, app="slop", optIn=True, area=place, maxMiles=miles,
                goal=goal, free=slots, preferenceTags=stated, interests=hobbies)

rows = [date_registration(m) for m in read("members") if m["prefs"]["romanceOptIn"] and
        "romance" in m["prefs"]["categoriesOptIn"] and m["segment"] == "adult"]
assert len(rows) == 119
(root/"dating.jsonl").write_text("".join(json.dumps(r, separators=(",", ":"))+"\n" for r in rows))
