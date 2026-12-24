# Success criteria and the runner that checks them

- [`SUCCESS_CRITERIA.md`](SUCCESS_CRITERIA.md): the portfolio's exit criteria, each with a check and a pass condition.
- [`criteria.py`](criteria.py): one command that clones the five public repos and runs every criterion a machine can check.
- [`CLAIMS_LEDGER-2026-12-17.md`](CLAIMS_LEDGER-2026-12-17.md): a dated record of an outside AI review of 58 README claims. It cannot be re-run; its header says why.

## Run it

Needs git and Python 3.11 or newer. The runner installs Yukti into the Python that runs it, so it refuses to run outside a virtual environment.

```bash
git clone https://github.com/Jiten76/yukti-validation.git && cd yukti-validation
python3 -m venv .venv
.venv/bin/python criteria/criteria.py
```

It prints PASS, FAIL, ERROR or MANUAL for each criterion ID, writes `criteria-results.json`, and exits with the number of failures. MANUAL means the criterion needs a person or a published artifact (a timed stranger run, a human cold read); the runner names what it looked for, and never counts a MANUAL as a pass.

## Result on 2026-12-24

Run against yukti `c24c38f`, sakshi `a2325c9`, pramana `2f35d59`, evidence-anchors `d9ff236` and yukti-validation `203a0aa`: 27 PASS, 0 FAIL, 0 ERROR, 11 MANUAL.

This was two runs on the same commits. The first gave 26 PASS and 1 FAIL. The FAIL was a mistake in the I6 check: Sakshi pinned the exact commit of the newest Yukti release, and the check accepted only the tag name or the tip of main. The check was corrected, still fails an older release, a tag name or a missing pin, and the second run, without the scale criteria, had no failures. The scale results are from the first run; SC1 measured 6,560 events/s.

CI skips the ten scale criteria, so its clean result reads 17 PASS and 11 MANUAL.

## Result on 2026-12-19

Run from a fresh virtual environment against yukti `db0f68b`, sakshi `aabeabf`, pramana `fb35077`, evidence-anchors `8890f3c` and yukti-validation `2395264`: 27 PASS, 0 FAIL, 0 ERROR, 11 MANUAL. Per-criterion results are in the "Status at 2026-12-19" section of `SUCCESS_CRITERIA.md`.

SC1 measures throughput on the machine that runs it, so your figure will differ; the criterion passes at 5,000 events/s per core or more.
