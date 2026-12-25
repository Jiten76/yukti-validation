# Verify this freeze yourself (about 15 minutes, fresh clone)

This page is for a reader who trusts nothing here yet. In about 15 minutes, with a fresh clone and
standard tools, you can confirm three things:

1. **Every freeze tag is signed by the pinned key.** Each `freeze-*` tag carries a valid SSH signature
   from the trust-root key, and the manifest hash it records matches the manifest at that tag's commit.
2. **Every published file is exactly the frozen file.** Each file in the manifest's Public table
   hashes to its recorded value.
3. **What was held stayed held until the reveal, then opened unchanged.** Every withheld file listed
   in the manifest is absent from history up to and including the signed anchor's commit, and the
   copy revealed on 2026-12-21 (see `REVEAL.md`) hashes to the row the anchor signed.

The held files (the triage key, the engine-check runs, the oracles, the dev-run results) were
withheld while an oracle commission was open, because publishing them would have let a later oracle
author see the engine's behavior. They were revealed on 2026-12-21. What you confirm now is that
their hashes were fixed under the 2026-12-15 signature and that the revealed bytes match it, so
nothing in the held set was edited between the freeze and the reveal.

**You need:** git 2.34 or later (SSH signature support), `ssh-keygen`, `curl`, `awk`, and `shasum` or
`sha256sum`. Run the steps in order in one shell (`sh`, `bash` or `zsh`).

## Step 1. Fresh clone (1 minute)

```sh
git clone https://github.com/Jiten76/yukti-validation.git
cd yukti-validation
git tag -l 'freeze-*' 'reveal-*' 'differential-*'
```

You should see these tags, oldest first: `freeze-prereg-v1.4-2026-12-08`,
`freeze-prereg-v1.4-commission-2026-12-08`, `freeze-prereg-v1.5-2026-12-08`,
`freeze-refine-v1.6-2026-12-08`, `freeze-refine-v1.6-reanchor-2026-12-11`, the current freeze
anchor `freeze-triage-v1.6-2026-12-15`, the reveal anchor `reveal-differential-2026-12-21`
(the signed tag on the 2026-12-21 commit that published the held files, see `REVEAL.md`), and
the run anchor `differential-2026-12-25` (the signed tag on the commit that published the
frozen-corpus differential run, see `validation/RESULTS.md`).

## Step 2. Get the trust root and check its fingerprint (2 minutes)

The signing key is published in a separate repository, so the key and what it signs do not travel
together.

```sh
curl -fsSL -o ../allowed_signers \
  https://raw.githubusercontent.com/Jiten76/evidence-anchors/main/allowed_signers
awk '{print $2, $3}' ../allowed_signers | ssh-keygen -lf -
git config gpg.ssh.allowedSignersFile "$(cd .. && pwd)/allowed_signers"
```

The fingerprint printed must be `SHA256:H7P0E5VGLTFE3/1sLrzFUiwXZ0q9FZ6Jyklpz0+xv3E`. That same value is
in `FREEZE_MANIFEST.md` here and in the `evidence-anchors` README. If it differs anywhere, stop: the
rest of this page proves nothing.

## Step 3. Verify every freeze tag (2 minutes)

For each tag: the signature must be Good, and the manifest hash the tag records must equal the hash
of `FREEZE_MANIFEST.md` as it stands at that tag's own commit.

```sh
sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
for t in $(git tag -l 'freeze-*' 'reveal-*' 'differential-*'); do
  sig=$(git verify-tag "$t" 2>&1 | grep -o 'Good "git" signature.*ED25519 key SHA256:[^ ]*' || echo "BAD SIGNATURE")
  rec=$(git cat-file -p "$t" | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*' | cut -d= -f2)
  act=$(git show "$t:FREEZE_MANIFEST.md" | sha256 | cut -d' ' -f1)
  [ -n "$rec" ] && [ "$rec" = "$act" ] && m="manifest OK" || m="MANIFEST MISMATCH"
  echo "$t: $m; $sig"
done
```

Every line must say `manifest OK` and `Good "git" signature ... SHA256:H7P0E5VGLTFE3/...`.

Then confirm the current anchor points at the commit you cloned, so the manifest you check next is the
one it signed:

```sh
git rev-parse 'freeze-triage-v1.6-2026-12-15^{commit}' HEAD   # the two lines must be equal
```

If the repository has moved on since this freeze, the two differ. Then run
`git checkout freeze-triage-v1.6-2026-12-15` and continue from Step 4; for Step 5, return to
`main` (`git checkout main`), because the reveal lives in commits after the anchor. The two
narrative files the manifest marks "living" (`README.md`, `FREEZE_RECORD.md`) may have moved on
`main` since the anchor; their Step 4 rows are checked at the anchor's own commit, and each
re-anchor supersedes their rows, as the manifest's Superseded table shows.

## Step 4. Recompute every public hash (2 minutes)

This reads the manifest's Public table and checks each file against its row.

```sh
awk '/^### /{sec=$2} /^\| `/{n=split($0,a,"`"); h=""; for(i=2;i<=n;i+=2) if (length(a[i])==64 && a[i] !~ /[^0-9a-f]/) h=a[i]; if (h!="") print sec, a[2], h}' \
  FREEZE_MANIFEST.md > ../manifest_rows.txt
grep '^Public ' ../manifest_rows.txt | while read -r sec f h; do
  [ "$(sha256 "$f" | cut -d' ' -f1)" = "$h" ] && echo "OK        $f" || echo "MISMATCH  $f"
done
```

Every line must say `OK`. The manifest lists the public files in the Public table, the held files in
the Withheld, Engine-check and Received tables, and old hashes in the Superseded table.

## Step 5. Confirm the held files stayed held, then opened unchanged (2 minutes)

The held files were revealed on 2026-12-21 (`REVEAL.md`). Two things must both be true: no held
file appears anywhere in history up to the signed anchor, and the revealed copy of each hashes to
the row the anchor signed. Run this on current `main` (not on the Step 3 tag checkout):

```sh
# 5a) every held file is absent from all history up to and including the anchor's commit
git log freeze-triage-v1.6-2026-12-15 --format= --name-only | sort -u > ../pre_reveal.txt
grep -E '^(Withheld,|Engine-check|Received) ' ../manifest_rows.txt | while read -r sec f h; do
  grep -qxF "$f" ../pre_reveal.txt && echo "PUBLISHED EARLY (bad)   $f" || echo "held until reveal  $f"
done

# 5b) the revealed copy of each held file hashes to the row signed on 2026-12-15
grep -E '^(Withheld,|Engine-check|Received) ' ../manifest_rows.txt | while read -r sec f h; do
  [ "$(sha256 "$f" | cut -d' ' -f1)" = "$h" ] && echo "OK        $f" || echo "MISMATCH  $f"
done

# 5c) the superseded triage-key edition, kept byte-for-byte, matches its Superseded-table row
sha256 HARNESS_TRIAGE_KEY_2026-11-12_v1.3.md   # must be 74af5334e4c893793c1fb83322ec28b681fc44275f4f0dda49b1b31f8dd0e7d2

# 5d) at the anchor's own commit, every file was in the Public table, except the manifest itself
# (its hash is in the signed tag, checked in Step 3) and the two attestation files the manifest
# names as outside its hash (VERIFY.md, FREEZE_MANIFEST.md.ots)
grep '^Public ' ../manifest_rows.txt | awk '{print $2}' | sort > ../public_rows.txt
git ls-tree -r --name-only freeze-triage-v1.6-2026-12-15 \
  | grep -vxF -e FREEZE_MANIFEST.md -e VERIFY.md -e FREEZE_MANIFEST.md.ots \
  | grep -v '^\.github/' | sort | comm -23 - ../public_rows.txt   # prints nothing if all accounted for
```

Every 5a line must say `held until reveal`, every 5b line `OK`, 5c must print the stated hash, and
5d must print nothing. Files added to `main` after the anchor (the revealed files, `REVEAL.md`, the
`criteria/` runner) are outside the anchor's inventory on purpose; the revealed ones are covered by
5b, and the rest are narrative or tooling with no frozen claim.

## Step 6 (optional). Check the engine the triage key was confirmed against (3 minutes)

The manifest names the engine: yukti `v0.3.0`, commit `e0914fc26b6a9a90e8997977dffdc666f972df34`,
tree `d83a3dd80ecbd54ac87c0ab96c2fd58decf78755`. Its tag is signed by the same key.

```sh
git -c advice.detachedHead=false clone -q --depth 1 --branch v0.3.0 https://github.com/Jiten76/yukti.git ../yukti-v0.3.0
cd ../yukti-v0.3.0
git fetch -q --depth 1 origin tag v0.3.0
git -c gpg.ssh.allowedSignersFile="$(cd .. && pwd)/allowed_signers" verify-tag v0.3.0
git rev-parse HEAD 'HEAD^{tree}'
cd ../yukti-validation
```

The signature must be Good from `SHA256:H7P0E5VGLTFE3/...`, and the two hashes must equal the commit
and tree above.

## Step 7 (optional). Independent timestamp, E2 (3 minutes)

`FREEZE_MANIFEST.md.ots` is an OpenTimestamps proof over the manifest's sha256. It shows the manifest
existed by a given Bitcoin block, without trusting the signing key or GitHub. It needs the
OpenTimestamps client, installed in a throwaway virtual environment:

```sh
python3 -m venv ../otsenv
../otsenv/bin/pip install -q opentimestamps-client
../otsenv/bin/ots verify FREEZE_MANIFEST.md.ots
../otsenv/bin/ots info FREEZE_MANIFEST.md.ots
```

What to expect, stated plainly:

- **Before the proof is upgraded,** `ots verify` reports `Pending confirmation in Bitcoin blockchain`
  for each calendar. The proof is submitted but not yet in a block, so it proves nothing about time
  yet. Confirmation takes a few hours, after which an upgraded proof is committed here.
- **After the upgrade,** `ots info` names the Bitcoin block that attests the manifest's hash.
  `ots verify` confirms it fully only against a Bitcoin node: with one it prints
  `Success! Bitcoin block <height> attests existence as of <date>`. Without a node, the block height
  from `ots info` can be checked against any public block explorer.
- In either state, `ots verify` first checks that the proof is over this exact manifest file. If the
  manifest was changed, it prints `File does not match original!`.

## What this does not prove

- **Not ordering.** A signed tag proves the files were fixed from the tag's date on. It does not
  prove any input existed before the engine or any oracle. See "What this anchor is" in
  `FREEZE_MANIFEST.md`.
- **Not the held contents.** You can confirm that held files are fixed and absent. You cannot check
  what they say until they are revealed with the differential; then each must hash to its row.
- **Not independence.** The oracle authors' blindness is partial and disclosed per oracle in the
  manifest's Received table.
