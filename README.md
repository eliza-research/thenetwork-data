# The Network · fictional people

This repository holds **500 fictional people** in New York City and San Francisco, 250 per city. The snapshot represents 12 October 2026 at 17:00 UTC. Names, occupations, accounts, phone numbers, events and relationships are invented. Never use these records to contact anyone, verify identity or make live decisions.

## Data for the simulator

[Version 1](v1) preserves the original records and historical reports from The Network. [Version 2](v2) uses the same member IDs, effective date and social graph. Join on `members.id` and `memberId`. [File hashes and source counts](v2/manifest.json) distinguish original model generation from the new enrichment. [Changes](v2/changes.json) lists every offer whose tags changed and counts edits by field.

| File in v2 | Rows | Use |
| --- | ---: | --- |
| [members.jsonl](v2/members.jsonl) | 500 | Membership, conversational profile, first-person scene, personality, interview references and stated birth chart |
| [facets.jsonl](v2/facets.jsonl) | 6,006 | Original observations and 780 new interview answers. Source, confirmation and privacy scope travel with each observation. |
| [intents.jsonl](v2/intents.jsonl) | 659 | Stated goals with timing and status |
| [presence.jsonl](v2/presence.jsonl) | 549 | Home, routines and announced trips |
| [edges.jsonl](v2/edges.jsonl) | 2,092 | Directed social links, including blocks |
| [dating.jsonl](v2/dating.jsonl) | 119 | Separate scripted adult dating opt-ins for the optional replay |
| [hidden_truth.jsonl](v2/hidden_truth.jsonl) | 500 | Simulator and evaluation only. Includes adversarial behavior and intentionally inaccurate observations. |
| [birth_truth.jsonl](v2/birth_truth.jsonl) | 500 | Offline chart verification and art assignment only |

A character's stated birth is consistent with the age they claim. Four characters deliberately misstate their ages. The simulator retains the original age discrepancies. Fictional motivations and first impressions guide the choice of Sun and rising sign. These are creative associations. The matching engine receives neither birth charts nor image paths. A generated profile supplies no evidence of verification, review approval or real consent.

## Character art

[The image index](art/index.json) maps each ID to one 512 × 512 JPEG, SHA-256, sheet and tile. Codex CLI generated 446 fictional adult portraits and 54 separate illustrations for younger characters. The art uses simulated true ages. Reading its directory names in a matching feature would reveal protected evaluation data. Keep the entire collection offline and separate from member photos, uploads, dating scores and judge inputs.

The [prompts](tools/prompts.json) record the requested tile order. The CLI used its built-in image generator with `gpt-6-luna` as the orchestrator. The generator returned contact sheets. The cropper locates grid seams, trims the edges, resizes each tile to 512 pixels, strips metadata and checks hashes. Many source tiles are smaller than 512 pixels. Visual details can vary from a written prompt. Image generation is stochastic. Use the stored files to reproduce a test.

## Reproduce and verify

See [profile methods](tools/README.md) for birth calculations, optional independent checks and interview controls. Use Python 3.12 or later, Node 26 and ImageMagick 7. The application reads the version pinned in its own repository through `pnpm run data:sync`. Its default install skips all art and offline birth truth.

```sh
python3 tools/enrich.py --check
node tools/portraits.mjs --check
```

To rebuild structured files in a clean working copy, keep v1 fixed. The [offer map](offer-tags.json) comes from the application's `scripts/synthetic/offer.ts`. The dating script takes stated preferences, interests and known available evenings. It fills missing slots and chooses goals and travel limits using a deterministic per-person seed.

```sh
python3 tools/enrich.py
python3 tools/dating.py
python3 tools/manifest.py
git diff --exit-code -- v2
```

To create a new art edition, pass each prompt to Codex CLI using its built-in image generation. Inspect each result before saving it as `sheets/<sheet number>/original.png`. In a fresh output directory without old JPEGs, run `node tools/portraits.mjs --sheets sheets` followed by the check above. Original grids, logs, credentials and caches stay out of Git.
