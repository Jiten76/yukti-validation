# Reveal - the held validation artifacts are now published (2026-12-21)

Until this commit, this repository published the frozen commission inputs and **withheld** the
engine-side artifacts, listing only their sha256 hashes in `FREEZE_MANIFEST.md` under the signed
anchor `freeze-triage-v1.6-2026-12-15`. On 2026-12-21 every withheld file was published here,
**byte-identical**, at the exact path its manifest row names.

That byte-identity is the point. The hashes were fixed and signed on 2026-12-15, before the
reveal; a reader who recomputes them today confirms that nothing in the held set was edited
between the freeze and the reveal to fit a result. The freeze was the commitment; this is the
opening of it.

## What is now public that was held

- `HARNESS_TRIAGE_KEY.md` - the engine's actual behavior at every known divergence point
  (2026-12-14 edition, written for spec v1.6 at engine yukti 0.3.0), and the superseded
  2026-11-12 edition, kept byte-for-byte as `HARNESS_TRIAGE_KEY_2026-11-12_v1.3.md`.
- `ENGINE_FINDINGS.md` - the merged engine-findings tracker (differential findings + roadmap).
- `oracles/COMMISSION_BUNDLE.md` - the exact paste-ready bundle handed to each oracle author.
- `oracles/claude/oracle.py` + `oracles/claude/ADR.md` - the reference oracle (v1.6) and its
  decision record.
- `oracles/grok/oracle.py` + `oracles/grok/ADR.md` and `oracles/chatgpt/oracle.py` +
  `oracles/chatgpt/ADR.md` - the two received independent oracles, byte-identical to their
  pin on receipt (2026-12-08).
- `validation/` - the harness (`corpus.py`, `run.py`), the grammar-track dev-run results
  (`results.jsonl`, `REPORT.md`, `FINDINGS.md`), the engine-check instruments
  (`engine_check.py`, `triage_check.py`, `engine_ident.py`), and the four pinned run outputs
  on the signed engine release (two runs, two adapters, row-for-row identical).

## Check it yourself

From the repo root (full stranger's procedure in `VERIFY.md`):

```sh
sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
awk '/^### /{sec=$2} /^\| `/{n=split($0,a,"`"); h=""; for(i=2;i<=n;i+=2) if (length(a[i])==64 && a[i] !~ /[^0-9a-f]/) h=a[i]; if (h!="") print sec, a[2], h}' \
  FREEZE_MANIFEST.md | grep -E '^(Withheld,|Engine-check|Received) ' | while read -r sec f h; do
  [ "$(sha256 "$f" | cut -d' ' -f1)" = "$h" ] && echo "OK        $f" || echo "MISMATCH  $f"
done
sha256 HARNESS_TRIAGE_KEY_2026-11-12_v1.3.md   # 74af5334... (Superseded table)
```

Every line must say `OK`, and the superseded edition must hash to its Superseded-table row.
`git verify-tag freeze-triage-v1.6-2026-12-15` (trust root in `VERIFY.md`, Step 2) confirms the
manifest those rows live in was signed on 2026-12-15. The reveal itself is anchored by the
signed tag `reveal-differential-2026-12-21`, which points at the reveal commit and records the
same manifest hash: `git verify-tag reveal-differential-2026-12-21`.

## What this does and does not claim - stated plainly

**What has actually run, now visible in full:**

- The **grammar-track dev run**: the engine against the Claude reference oracle over the
  33-case corpus. 32 agree; the one divergence is the pre-declared known limitation KL1
  (cross-agent provenance). One oracle, so it is a dev run, not a validation.
- The **engine-check** (65 cases, one or more per v1.5/v1.6 normalization rule) and the
  **triage-check** (the 33 corpus cases re-run read-only) on the signed engine release yukti
  `v0.3.0`, each run twice through two adapters with row-for-row identical results: 65/65
  match and 32/33 (KL1 only).
- The **first differential pass with the two independent oracles** (Grok and ChatGPT against
  the Claude reference) over the v1.6-change probe surface. Its outcome is recorded in
  `FREEZE_MANIFEST.md` and `oracles/claude/ADR.md`: agreement on every core v1.5 rule, plus
  two fail-open host-reduction gaps in the reference that v1.6 closed by adopting the
  independent oracles' reading.

**What has not run:** the sealed-corpus differential of the build contract (Part E: one run,
from a revealed seed, every oracle and the engine over one sealed corpus). In this project the
word "validated" attaches only to that run, and it has not happened. Nothing in this reveal
changes that, and nothing here claims it.

**What the reveal costs, and what it does not.** From this date, the engine's behavior at every
divergence point is public, so no oracle commissioned **after** this date can be called blind.
The two received independent oracles are unaffected: they were authored against the v1.5 spec
and pinned on receipt (2026-12-08), before any engine fact was published, and their pins are
under the signed anchor. The sealed run therefore remains possible against exactly these
oracles; the pins exist so it cannot later be run with a substituted oracle.

**Formatting note.** The as-frozen payloads keep their original bytes, including the em dashes
some of them carry from their authoring time; editing a byte would break the hash that proves
they predate this reveal.
