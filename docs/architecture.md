# Architecture and data

## How it works

    content/ + data/  ->  build.py + builder/  ->  dist/  ->  any web host

`build.py` reads text and data files and writes finished pages. Each page works without JavaScript. The tools, search and problem finder need it, and the finder has a plain list below it that does not.

| Part | Job |
|---|---|
| `builder/parse.py` | Reads guides and turns `GV 552.221` into a link to the law |
| `builder/core.py` | Page frame, menu, maps, links and tables |
| `builder/pages_main.py` | Front page, guides, counties, finder, search |
| `builder/pages_new.py` | Oversight offices, action packet, benefits finder, other sites, law watch |
| `builder/pages_more.py` | Tools, letters, courses, library, policies, old addresses |
| `static/` | Styles, scripts, fonts |
| `scripts/` | Import county data, rebuild the finder, run checks |
| `tests/` | Opens the site in a real browser |

### Why it does not use a framework

The spec suggested one. The old site already had a small Python builder. It builds in seconds, has nothing to install and will still run in ten years. A framework would add hundreds of packages that a volunteer has to keep patched. If the site ever needs one, `content/` and `data/` can move without changes.

### Privacy by design

- No page loads anything from another website. A test fails if one does.
- Search text goes after `#` in the address, and browsers do not send that part to the server.
- The browser keeps one thing, the county you choose, under the name `tpb-county`.
- The concern form opens an email draft. It has no server behind it.

### What a static site cannot do

It cannot take in tips securely, keep accounts, send alerts or store files from the public. Those need a paid or hosted service and a security plan. Do not fake them with a form.

## Data

`schemas/` holds the exact rules. `scripts/validate.py` enforces them.

### counties.json, 254 records

| Field | Meaning |
|---|---|
| `id`, `slug` | Short name used in addresses |
| `fips` | Federal county code, starts with 48 |
| `neighbors` | Counties that share a border |
| `coverage` | `comprehensive`, `partial`, `directory` or `awaiting` |
| `website` | Blank if we could not confirm it |
| `verified`, `sources` | When and where we read it |

### entities.json, 4,808 records

Each government that can tax property. `counties` is a list, because 585 of them reach into more than one county. `type` says if it is a city, school district, water district and so on.

### offices.json, 2,068 records

An office is a job that lasts when the person leaves. `kind` groups it, such as `clerk` or `sheriff`. `source` is `county-site`, `comptroller-directory` or `sos-officials`. A blank phone means the source did not list one.

### officeholders.json, 1,900 records

Who holds each county office from January 1, 2027. People are kept apart from offices, because people change. `scripts/import_officeholders.py` makes this file.

| `basis` | Records | Meaning |
|---|---|---|
| `canvass` | 66 | Read in the county's official results for November 3, 2026 |
| `county` | 38 | Elected in 2024 and listed on the county's own website |
| `ballot` | 1,636 | The only candidate on the state's certified ballot |
| `reported` | 10 | Contested. A news outlet reported the winner from an unofficial count |
| `open` | 150 | Contested, and we have not confirmed the winner. The name is blank |

### legal-aid.json, 3 records

The three free legal aid groups and the counties each one serves. The check fails unless every county is in exactly one.

### documents.json, 70 records

Links to official papers. `status` is `listed` (we saw the link), `reviewed` (a person read it) or `archived` (we keep a copy). All 70 are `listed`. `sha256` is a file fingerprint and stays empty until we keep a copy.

### cities.json, 14 records

City halls in the seven closer counties. `source` is `city site` or `public directory`. Call to confirm the second kind.

### problems.json

The problem finder: 16 starting problems, 16 questions and 66 answers. Edit `scripts/make_problems.py` and run it.

### raw/

Copies of what the state published on December 23, 2026, before cleanup. `verification-gaps.json` lists records we dropped and why.
