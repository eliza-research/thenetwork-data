# Reproduce the fictional profiles

Run these commands from the data repository root. The profile generator needs Python 3.9 or later and a system IANA time zone database. It uses no model API, network service, system clock or process-wide random state. The optional independent astronomical check uses a separately installed package.

```sh
# Recompute and compare all three files byte for byte without writing them.
python3 -B tools/enrich.py --check

# Also check every stated and hidden birth with Swiss Ephemeris.
uv run --no-project --python 3.12 --with pyswisseph==2.10.3.2 python -B tools/enrich.py --check --swiss

# Rebuild v2/members.jsonl, v2/facets.jsonl and v2/birth_truth.jsonl.
python3 -B tools/enrich.py
```

Run the separate dating, manifest and snapshot validation steps in the repository README after a rebuild. Preserve `v1/` as the input fixture. The assertions are required, so the script refuses optimized Python.

## What the profile contains

Every member is fictional. The fixed snapshot date is 12 October 2026. The 500 original IDs, stated ages, pronouns, neighborhoods, original voice samples, policy state, linked-source records, preferences and availability survive the transformation. No hidden truth is read until the new member and facet lists are complete.

| Field | Origin and use |
| --- | --- |
| `profile.bio` | One individually authored first-person scene from [scenes.tsv](scenes.tsv) per member. The author used the v1 member, chat topics, voice, boundaries and available intents as writing prompts. New hobbies, incidents and anecdotes are fiction. |
| `profile.bioSource` | `member` represents a fictional first-person response. The original v1 model attribution, enrichment label and chat count describe the earlier fixture. |
| `profile.detail.background` | The complete v1 bio, including sparse summaries and older third-person descriptions. |
| `profile.detail.personality` | Fictional `motivation` and `firstImpression` from [interview.py](interview.py). They guide the character's Sun and rising signs. |
| `profile.detail.interview` | Zero to two fictional question and answer pairs, each linked to one new facet by `facetId`. Answers use a small controlled vocabulary so there is overlap between members. |
| `profile.birth` | A fictional stated birth, for inspection only. Keep the birth, signs, bio, background and characterization out of engine inputs. |
| `v2/birth_truth.jsonl` | For offline evaluation only. Each row has `synthetic`, `memberId`, `trueAge` and `birth`. The true age comes from v1 hidden truth. Do not supply these rows to a matcher or a portrait prompt. |

All 500 new bios are distinct. The median bio length is 30 words, up from 14 in v1. Across the new bio, preserved background, both personality statements and all interview answers, member profiles have 52 to 158 words with a median of 94, excluding original voice samples and schedules. Counts use whitespace-separated tokens. The legacy summary and first-person text refer to different points in collection. A member who disclosed little in v1 can have a vivid new scene and still have no interview evidence.

## Matching evidence and controls

The first 5,226 facets retain their IDs and order. [offer-tags.json](../offer-tags.json) freezes the text-based tag decisions from the companion repository's `scripts/synthetic/offer.ts`. It has one entry per original chat offer. The generator replaces only those tag arrays. Of 590 offers, 468 have at least one mapped tag, 122 have no tag, and 565 arrays differ from v1. An empty array records abstention. The original offer text and scope remain intact. Review mappings against the text when changing the vocabulary.

The 780 appended facets bring the total to 6,006. They carry `source=chat`, `provenance=said`, `confirmedByMember=true`, `inferred=false` and `scope=matchable`. The simulated interview happens at the snapshot instant. The confidence of 0.90 is a fixture constant for direct answers. It has no measured calibration. A matching-only answer grants no permission to quote that answer to another member.

- 412 stated adults answer a question about how they get to know someone. The response supplies one trait tag. A member limited to one-to-one formats draws from a smaller set.
- 368 of those members answer a second question about an existing confirmed chat interest. The first tag repeats that interest and the second specifies a subtopic. Inferred, private and connected-source observations cannot establish an interview topic. An extra answer is additional detail about an existing interest, so counting it as a newly discovered interest would inflate coverage.
- Among 63 minimal stated adults with no original voice samples, 25 receive one new trait and 38 remain controls with no interview evidence. The other 12 minimal profiles are stated minors. All 50 stated minors retain their restricted data and have no added interview facets.
- Four v1 adversarial members report an adult age that differs from their hidden age. Public fixture construction uses only stated data. The separate truth rows preserve these discrepancies so a judge can distinguish them. No birth establishes age verification or consent.
- Original stale and erroneous observations stay in the fixture. A rich scene supplies context for a reviewer. It does not turn an inferred observation into a confirmed facet.

## Reconstructing the fictional births

[birth.py](birth.py) selects a deterministic value for each member and field using SHA-256 over `thenetwork-20261005-v2/<id>/<field>`. The generator uses the conventional western tropical order of twelve 30-degree signs. It weights the character's motivation using confirmed chat interests and its first impression using voice style. Every sign remains available. An interest contributes four extra draws for its associated motivation and a favored voice-style association contributes five for its associated first impression. For example, tactile crafts favor Taurus and a welcoming manner can correspond to Cancer rising. These are creative choices. There is no evidence here that astrology predicts compatibility or personality.

A birth uses one of 16 approximate US city centers with the home city weighted more heavily. Coordinates are in degrees north and east, with west negative. Within the civil-date interval that gives the requested age, the script selects a day at least two degrees inside the desired Sun sign at local noon and excludes days with a clock change. It searches that day at one-minute resolution for a rising sign at least one degree from a sign boundary. Each record stores the local date, local time, IANA zone, city, coordinates, UTC instant, sign names and approximate `sunLongitude` and `ascendantLongitude` in degrees. The 500 stated UTC instants are distinct. Hidden rows reuse matching births or repeat the search with the hidden age and original sign pair.

The calculation uses the [US Naval Observatory's approximate solar coordinates](https://aa.usno.navy.mil/faq/sun_approx) and [local sidereal time convention](https://aa.usno.navy.mil/faq/GAST). UTC approximates UT1. The ascendant is the eastern intersection of the ecliptic and local horizon at these nonpolar locations, following the [Astrodienst description of the ascendant](https://www.astro.com/swisseph/Table_Arctic_Placidus_readme.pdf#page=10). The script calculates two angles, without a full natal chart.

## Verification result

The independent check uses `swisseph.calc_ut` for the Sun and the ascendant returned by `swisseph.houses`. All 500 stated and 500 hidden rows passed local and UTC round trips, snapshot age checks, both sign checks and independent angle comparisons. The largest absolute differences were 0.01090° for the Sun and 0.00852° for the ascendant, comfortably within the 0.1° guard. That tolerance is one tenth of the minimum selected distance from a sign boundary. The clock times and locations themselves are invented.

A Python 3.15 generation and a Python 3.12 replay with `pyswisseph==2.10.3.2` produced identical bytes for all three files. The replay also verifies IDs, restored v1 member fields, original facet preservation outside the corrected offer tags, availability of both control and interviewed minimal adults, matching scope, and exact correspondence between answers and added facets.
