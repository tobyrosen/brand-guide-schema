# Brand Guide Schema

![Status](https://img.shields.io/badge/status-early%20development-orange)
![JSON Schema](https://img.shields.io/badge/JSON%20Schema-2020--12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

> **Status:** Early development. Schema and templates are functional but the format is actively evolving. Field additions and breaking changes are possible before v1.0.

A lightweight, machine-readable format for brand identity — built so AI agents can reliably access and apply brand context.

## The problem

AI agents working on design, copy, and content tasks need brand context: colors, typography, voice, positioning. Without a standard format, that context lives in PDFs, style guides, and someone's memory. Agents either get it wrong or you paste it into every prompt.

## The format

Two files per brand:

**`brand.json`** — machine-readable. Designed for agents, scripts, and tooling. Validate it against `schema.json`.

**`brand-guide.md`** — human-readable companion. Same data, markdown format. Easy to attach to a system prompt.

## Usage

### Agent system prompt

Fill in the brackets before starting a session. The last four fields are
optional. Omit each line whose value is absent or empty. If there is no
`audience` object, skip the entire audience line.

```text
Apply the following guidance to all work for [brand.brand].
Write in a [brand.voice.tone joined with commas] voice.
Avoid [brand.voice.avoid joined with commas].
Use [brand.colors.primary.hex] as the primary color.
Use that color for [brand.colors.primary.usage if present].
Write for [brand.audience.primary if audience is present].
Model the copy on [brand.voice.examples joined with newlines if present].
Observe [brand.restrictions joined with newlines if present].
```

### Python example

Use empty strings for missing text and empty lists for missing collections.

```python
import json

with open("brand.json", encoding="utf-8") as f:
    brand = json.load(f)

primary_color = brand["colors"]["primary"]["hex"]
primary_usage = brand["colors"]["primary"].get("usage", "")
voice_tone = brand["voice"]["tone"]
voice_examples = brand["voice"].get("examples", [])
audience = brand.get("audience", {}).get("primary", "")
restrictions = brand.get("restrictions", [])
```

**Keeping files in sync:** `brand.json` is the source of truth. `brand-guide.md` is a human-readable companion — update both when you change either.

## Fields

### Required

| Field          | Type          | Description                                                                            |
| -------------- | ------------- | -------------------------------------------------------------------------------------- |
| `brand`        | string        | Full brand name                                                                        |
| `website`      | string        | Primary domain (no protocol)                                                           |
| `category`     | string        | Industry and subcategory, e.g. `"Legal — Family Law"`                                  |
| `last_updated` | string (date) | ISO 8601 date last reviewed                                                            |
| `positioning`  | object        | `{ "statement": "..." }` — required. Optional sub-fields: `for`, `category`, `benefit` |
| `markets`      | string[]      | Geographic or demographic markets served                                               |
| `colors`       | object        | Named color roles — each with `hex` and optional `usage` note                          |
| `typography`   | object        | Named type roles with CSS `stack` and optional `weight`, `size`, `line_height`         |
| `voice`        | object        | `tone`, `avoid`, and optional `examples` (sample on-brand sentences)                   |

### Optional

| Field              | Type                  | Description                                                                                               |
| ------------------ | --------------------- | --------------------------------------------------------------------------------------------------------- |
| `version`          | string (semver)       | Brand guide version, e.g. `"1.0.0"`                                                                       |
| `legal_name`       | string                | Registered entity name, if different from brand name                                                      |
| `locale`           | string                | Language/region code, e.g. `"en-US"`                                                                      |
| `taglines`         | string[]              | Brand taglines, priority order                                                                            |
| `differentiation`  | string                | One sentence: what this brand is not or how it differs                                                    |
| `audience`         | object                | `primary` (who the customer is), `pain_points`, `motivations`                                             |
| `services`         | string[]              | Products or services offered                                                                              |
| `restrictions`     | string[]              | Off-limits language or claims (important for regulated industries)                                        |
| `imagery_style`    | string[]              | Art direction for photos and visuals                                                                      |
| `accessible_pairs` | array                 | Approved color combinations, referencing color role names                                                 |
| `color_mode`       | `"light"` or `"dark"` | Default rendering mode                                                                                    |
| `logo`             | object                | `description`, `has_icon_variant`, `color`, `white`, `monogram`, `wordmark`, `icon_file`, `wordmark_file` |
| `social`           | object                | Arbitrary key→value pairs, keyed by platform name                                                         |

## Validation

Install the pinned validator in a Python virtual environment with
`python3 -m pip install -r requirements-dev.txt`. It supports JSON Schema
Draft 2020-12 and checks calendar dates by default.

Run the following checks offline from the repository root. The first command
checks the schema itself. The second validates the full template and the
minimal example with just the required fields. Substitute your own file to validate a guide.

```bash
check-jsonschema --no-cache --check-metaschema schema.json
check-jsonschema --no-cache --schemafile schema.json brand.json examples/minimal.json
python3 -B -m unittest discover -s tests -v
```

The tests run the Python example with optional fields omitted and require
validation to reject invalid dates, missing background colors and empty
typography.

## File structure

```text
your-brand/
  brand.json        # machine-readable (use this with agents)
  brand-guide.md    # human-readable (attach to prompts)
```

## Templates

`brand.json` and `brand-guide.md` in this repo are blank templates. Copy, fill in, validate.
