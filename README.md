# The Network · synthetic people

[Browse all 500 people](v1/people) or open [one complete record](v1/people/ny-0001.json). Each file represents one fictional person. Read the JSON files in ID order to obtain an array of records. The [manifest](v1/manifest.json) records the snapshot clock and totals.

The population contains 250 people in New York and 250 in San Francisco. The snapshot time is 12 October 2026 at 17:00 UTC. These people, contacts, activities, conversations and relationships are invented. Do not use the data to contact anyone or to verify identity.

## Reading a record

| Field | Contents |
| --- | --- |
| `id`, `synthetic` | Stable ID and a marker for fictional data |
| `member` | Participation, preferences, source permissions and the full conversational profile. See `profile.bio`, `profile.voice`, `profile.detail` and `profile.birth`. |
| `location` | Home neighborhood, city, borough if applicable, state, country, ZIP code as a five-digit string and time zone. ZIP codes approximate neighborhoods. Birthplace is separate. |
| `facets` | The person’s observations, including offers and interview answers. Preserve each observation’s privacy scope, source, confidence and time. |
| `intents`, `presence` | Recorded requests, status, availability, routines and travel |
| `edges` | All incoming and outgoing links, including blocks. To rebuild the graph, take only edges whose `from` equals the file’s `id`. |
| `dating` | Separate scripted dating registration for 119 fictional adults. Otherwise null. |
| `truth`, `birthTruth` | Evaluation only. The complete simulation persona, adversarial cases, hidden truth and reference birth. Four characters report an adult age that differs from their simulated age. |
| `images` | One to five 512 × 512 JPEGs. Resolve `path` relative to the JSON file. Each entry includes type, intended foreground subject count and position, dimensions, byte length and SHA-256. |

## Image and chart notes

The 500 records link to 911 JPEGs. There are 446 headshots, 126 full-body views, 123 activity photos, 130 group photos, 32 candid shots and 54 illustrations.

| Images per person | People |
| ---: | ---: |
| 1 | 258 |
| 2 | 135 |
| 3 | 62 |
| 4 | 28 |
| 5 | 17 |

The first image is a generated headshot or an illustration. Additional adult images include full-body, activity, candid and group photos based on the first image. Codex CLI generated contact sheets using its image tool. The tiles were cropped, resized and stripped of metadata. Some are upscaled. Small differences in appearance, scenery, pose and background bystanders are expected. People in group shots are fictional extras. A group photo does not create a recorded relationship.

The 54 younger fictional characters have illustrations only. Treat the art and its metadata as offline research material. Image type can reveal hidden age information. Exclude these assets from live member photos, scoring and automated review. The Sun and rising signs correspond to the fictional birth date, place and time. Their relationship to personality is a writing choice.

**Never send an entire person file to the engine or a model.** The Network’s data installer separates the evaluation records from public inputs before simulation. The matcher uses scoped evidence and explicit permissions. A birth record, image or self-report cannot establish verified age or consent.
