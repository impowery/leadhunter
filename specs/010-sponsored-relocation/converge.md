# 010 — Convergence

## Implementation

- `sources.json` now enables sponsored relocation with explicit visa, relocation, and
  negative/refusal term lists.
- `passes_location(location, text="")` accepts non-remote office/hybrid listings only
  when both visa sponsorship and relocation are present and no refusal is present.
- The exception is deliberately not applied to `Remote - Japan` or another remote role
  tied to a locked country: sponsorship changes the relocation decision for office work,
  not the meaning of a remote geo restriction.
- Greenhouse, Lever, and Ashby pass the full advert description into the location check
  and report accepted sponsored onsite counts.
- The LLM prompt no longer penalizes a sponsored office role for location and receives an
  eligibility tail when visa/relocation clauses occur after the first 2,000 characters.
- Direction/skill scoring remains unchanged: sponsorship does not turn a software-
  engineering or otherwise mismatched role into a profile match.

## Verification

- `python specs/010-sponsored-relocation/test_location.py`: 8/8 tests.
- `python -m py_compile lead_hunter_pro.py`: passed locally and on VPS.
- `sources.json`: parsed successfully locally and on VPS.
- `git diff --check`: passed.
- Live VPS ATS parse after deployment: process stayed alive, 0 Traceback; current
  eligible crypto-ops postings had no sponsored onsite candidates in that scan, so no
  `[Location] sponsored onsite kept` line was expected.

## Deployment

- VPS backup created as `lead_hunter_pro.py.bak.spec010.*` and
  `sources.json.bak.spec010.*`.
- Deployed with `bash start_bot.sh`; process is alive and log has 0 Traceback.
