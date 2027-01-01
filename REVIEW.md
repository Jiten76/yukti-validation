# Review the whole portfolio from GitHub

Everything here can be pulled and run. Please do not trust this page: run the code, and
report what happened. It was written with heavy AI assistance, and the reviews recorded so
far were by AI models.

## What to pull

| Repo | What it does | Review this |
|---|---|---|
| [yukti](https://github.com/Jiten76/yukti) | Judges what an AI agent did against what it was allowed to do: ALLOW, GATE (ask a human) or DENY | `main`. The release is `v0.9.0` |
| [sakshi](https://github.com/Jiten76/sakshi) | Checks an agent's own account of a run against logs the agent did not write | `main`. The release is `v0.5.0` |
| [pramana](https://github.com/Jiten76/pramana) | Scores zero-trust controls from evidence, by fixed rules | `main`. The release is `v0.2.0` |
| [anumati](https://github.com/Jiten76/anumati) | Decides whether an agent may move money, before it moves, with a receipt for each decision | `main` |
| [reference-stack](https://github.com/Jiten76/reference-stack) | Runs the pieces together with real identity, storage and database components, on one machine | `main` |
| [ai-security-lab](https://github.com/Jiten76/ai-security-lab) | Attack examples, measured against Yukti | `main` |
| [yukti-validation](https://github.com/Jiten76/yukti-validation) | The written policy, and independent implementations of it compared with Yukti | `main` |
| [evidence-anchors](https://github.com/Jiten76/evidence-anchors) | Signatures over evidence, and the public key they are checked with | `main` |
| [agentic-risk-portfolio](https://github.com/Jiten76/agentic-risk-portfolio) | Three risk demonstrations | `main` |

## Pull everything

Needs git, Python 3.11 or newer, and `ssh-keygen`. The stack also needs Docker. No API key.

```bash
mkdir portfolio-review && cd portfolio-review
for r in yukti sakshi pramana anumati reference-stack ai-security-lab yukti-validation evidence-anchors agentic-risk-portfolio; do
  git clone "https://github.com/Jiten76/$r.git"
done
```

Keep them side by side: the stack reads Anumati's contract from `../anumati`.

## Run it

Use a separate virtual environment for each repo. They pin different versions.

| Repo | Commands | Guide |
|---|---|---|
| yukti | `pip install -e '.[dev]'`, then `pytest -q` | `VERIFY.md` |
| sakshi | `pip install -e '.[dev]'`, then `pytest -q` | `VERIFY.md` |
| pramana | `pip install pyyaml jsonschema pytest`, then `python -m pytest tests/ -q` | `VERIFY.md` |
| anumati | `pip install -c constraints.txt -e '.[dev]'`, then `make verify` (about an hour on two cores) | `docs/reperform.md` |
| reference-stack | `sh scripts/smoke.sh` (about 12 minutes after the images are built) | `README.md`, `LIMITS.md` |
| ai-security-lab | `pip install -e '.[dev]'`, then `pytest` | `README.md`, `REVIEW_GUIDE.md` |
| evidence-anchors | signature checks | `VERIFY.md` |

Sakshi installs Yukti 0.8.0, because its recorded evidence was made with that version. It
refuses to replay the evidence on another version, by design.

## What we most want attacked

1. **Yukti 0.9.0: can sensitive data still get out unnoticed?** Try restarts, several copies, a
   database failover, shared files, and one agent handing work to another. Start with
   `docs/decisions/0003-production-state.md` and `0004-several-hosts.md`. New in 0.9.0 are
   `0005-mail-addresses.md` and `0006-who-asked.md`. Earlier reviews
   found leaks here. They were fixed, but not every fix has had a second review.
2. **Anumati: can money move without an allowed decision and a receipt that verifies?** Would
   the bank's or exchange's own records show it afterwards?
3. **Sakshi: can an agent do something that its report hides and Sakshi still calls clean?**
4. **Claims.** Find any sentence in a README that the code or a test does not support.
5. **Tests that prove nothing.** Break a safeguard. If the tests still pass, tell us.

## Known gaps, so you need not find them

- Nothing here has run in production.
- Yukti 0.9.0 has not been tested on separate machines. 0.8.0 was, once, on 30 December 2026: 12 of
  13 tests of failures failed, in a lab that was already broken. The stack's `cloud/google/README.md` has the results.
- There is no speed claim for Yukti 0.9.0.
- No approval has been signed with a real hardware security key.
- Anumati has had one live sandbox run: four orders on Alpaca paper trading, with simulated
  money. Its other venues are simulated. It misses its speed target on the laptop it was
  measured on.
- The stack sends every payment through Anumati, but the venue and the bank are simulated. Each
  service that signs has a key of its own, kept as a file, and whoever controls the computer can
  read all of them. The three notaries run on that same computer, so they are not independent.
- If a gateway worker is killed, a call can be missing from the gateway's own log until the
  gateway is back. If its disk is lost, it stays missing; Anumati's receipts still name the orders.
- The stack stops customer data before it leaves, but only data from tools marked as returning it.
  A gateway that lost its disk can let one send out. `LIMITS.md` there has the details.

Each repo lists its other limits.

## Report what you find

Open an issue in the repo concerned with the commit you used, what you ran, what happened
and what you expected. Name the file and the line if it is about code. Say whether you are a
person or an AI model, and which one.
If you could not check something, say so.
