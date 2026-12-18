"""Rebuild and verify the three profile data files from the frozen v1 records."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import json
from pathlib import Path
from statistics import median

from birth import SIGNS, birth, verify
from interview import character, interview

ROOT = Path(__file__).resolve().parent.parent


def rows(stem):
    path = ROOT / "v1" / (stem + ".jsonl")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def enrich(members, facets):
    # Only member records and confirmed self-reports inform interview facets.
    lines = (ROOT / "tools" / "scenes.tsv").read_text(encoding="utf-8").splitlines()
    scenes = dict(line.split("\t") for line in lines)
    assert len(lines) == len(scenes) == len(members)
    assert set(scenes) == {m["id"] for m in members}
    offers = json.loads((ROOT / "offer-tags.json").read_text(encoding="utf-8"))
    assert set(offers) == {f["id"] for f in facets if f["kind"] == "offer"}
    interests = defaultdict(dict)
    for f in facets:
        if f["kind"] == "offer":
            f["tags"] = offers[f["id"]]
        if f["kind"] == "interest" and f["source"] == "chat" and f["confirmedByMember"] and not f["inferred"]:
            interests[f["memberId"]][f["tags"][0]] = f["value"]

    for member in members:
        key = member["id"]
        profile = member["profile"]
        topics = interests[key]
        turns, observations = interview(member, topics)
        facets.extend(observations)
        sun, rising, personality = character(member, topics)
        profile["birth"] = birth(member, member["age"], sun, rising)
        profile["detail"] = {
            "background": profile["bio"], "personality": personality, "interview": turns,
        }
        profile["bio"] = scenes[key]
        profile["bioSource"] = "member"


def hidden_births(members):
    # Hidden age is read only AFTER all member and facet data has been built.
    ages = {h["memberId"]: h["hidden"]["trueAge"] for h in rows("hidden_truth")}
    assert len(ages) == len(members) == 500
    for m in members:
        b = m["profile"]["birth"]
        age = ages[m["id"]]
        if age != m["age"]:
            b = birth(m, age, b["sunSign"], b["risingSign"])
        yield {"synthetic": True, "memberId": m["id"], "trueAge": age, "birth": b}


def validate(members, facets, hidden, swiss):
    assert len(set(m["id"] for m in members)) == len(members) == 500
    assert len(set(m["profile"]["bio"] for m in members)) == 500
    assert len({f["id"] for f in facets}) == len(facets)
    originals = rows("facets")
    confirmed = {(f["memberId"], f["tags"][0]): f["value"] for f in originals
                 if f["kind"] == "interest" and f["source"] == "chat" and f["confirmedByMember"]
                 and not f["inferred"] and f["scope"] in ("matchable", "shareable")}
    for f, source in zip(facets, originals):
        if f["kind"] == "offer":
            source["tags"] = f["tags"]
        assert f == source
    new = {f["id"]: f for f in facets[len(originals):]}
    errors = []
    minimal = Counter()
    for m, h, original in zip(members, hidden, rows("members")):
        assert m["id"] == h["memberId"]
        profile = m["profile"]
        old = deepcopy(m)
        del old["profile"]["birth"]
        old["profile"]["bio"] = old["profile"].pop("detail")["background"]
        old["profile"]["bioSource"] = original["profile"]["bioSource"]
        assert old == original
        turns = profile["detail"]["interview"]
        if m["segment"] == "minor":
            assert not turns
        elif not profile["voice"]["samples"]:
            minimal[bool(turns)] += 1
        if not profile["voice"]["samples"]:
            assert len(turns) <= 1
        assert len(turns) <= 2
        for index, turn in enumerate(turns):
            f = new.pop(turn["facetId"])
            assert f["memberId"] == m["id"] and turn["answer"] == f["value"]
            assert f["scope"] == "matchable" and f["source"] == "chat" and f["confirmedByMember"]
            assert f["kind"] == ("trait", "interest")[index] and f["tags"]
            if f["kind"] == "interest":
                assert confirmed[m["id"], f["tags"][0]] in turn["question"]
            assert not f["inferred"] and f["provenance"] == "said"
            assert m["joinedAt"] <= f["observedAt"] <= 1791824400000
        for b, age in ((profile["birth"], m["age"]), (h["birth"], h["trueAge"])):
            errors.append(verify(b, age, swiss))
        assert (profile["birth"] == h["birth"]) == (m["age"] == h["trueAge"])
    assert not new and minimal[True] and minimal[False]
    print("Mapped offers", sum(bool(f["tags"]) for f in facets if f["kind"] == "offer"))
    for sign in ("sunSign", "risingSign"):
        hist = Counter(m["profile"]["birth"][sign] for m in members)
        assert set(hist) == set(SIGNS)
        print(sign, dict(hist))
    if swiss:
        print("Maximum Swiss Ephemeris difference in degrees (Sun, Ascendant)", tuple(map(max, zip(*errors))))
    print("Minimal adult control / interviewed", minimal[False], minimal[True])
    print("Claims differing from true ages", sum(m["age"] != h["trueAge"] for m, h in zip(members, hidden)))
    print("New facets", dict(Counter(f["kind"] for f in facets[len(originals):])))
    print("Median bio words", median(len(m["profile"]["bio"].split()) for m in members))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare bytes without updating the fixture")
    parser.add_argument("--swiss", action="store_true", help="Also verify independently with pyswisseph")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Assertions are required. Run without Python optimization.")
    swiss = None
    if args.swiss:
        import swisseph as swiss
    members, facets = rows("members"), rows("facets")
    enrich(members, facets)
    hidden = list(hidden_births(members))
    validate(members, facets, hidden, swiss)
    for name, data in [("members", members), ("facets", facets), ("birth_truth", hidden)]:
        path = ROOT / "v2" / (name + ".jsonl")
        content = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in data)
        if args.check:
            assert path.read_bytes() == content.encode(), f"{path} differs from the generated data"
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content.encode())
        print("Verified" if args.check else "Wrote", path.name, len(data))


if __name__ == "__main__":
    main()
