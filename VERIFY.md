# Verify this freeze yourself (about 15 minutes, fresh clone)

This page is for a reader who trusts nothing here yet. In about 15 minutes, with a fresh clone and
standard tools, you can confirm three things:

1. **Every freeze tag is signed by the pinned key.** Each `freeze-*` tag carries a valid SSH signature
   from the trust-root key, and the manifest hash it records matches the manifest at that tag's commit.
2. **Every published file is exactly the frozen file.** Each file in the manifest's Public table
   hashes to its recorded value.
3. **What is held is really held.** Every withheld file listed in the manifest is absent from the whole
   repository history. Every other file in the repository is in the Public table, apart from the
   manifest itself and the two attestation files it names (`VERIFY.md` and `FREEZE_MANIFEST.md.ots`).

Held files (the triage key, the engine-check runs, the oracles, the dev-run results) are not here on
purpose: publishing them before the differential would let a later oracle author see the engine's
behavior. You cannot read them yet. What you can confirm now is that their hashes are fixed under a
signature, so when they are revealed they can be checked against the hashes signed today.

**You need:** git 2.34 or later (SSH signature support), `ssh-keygen`, `curl`, `awk`, and `shasum` or
`sha256sum`. Run the steps in order in one shell (`sh`, `bash` or `zsh`).

## Step 1. Fresh clone (1 minute)

```sh
git clone https://github.com/Jiten76/yukti-validation.git
cd yukti-validation
git tag -l 'freeze-*'
```

You should see these tags, oldest first: `freeze-prereg-v1.4-2026-12-08`,
`freeze-prereg-v1.4-commission-2026-12-08`, `freeze-prereg-v1.5-2026-12-08`,
`freeze-refine-v1.6-2026-12-08`, `freeze-refine-v1.6-reanchor-2026-12-11`, and the current anchor
`freeze-triage-v1.6-2026-12-15`.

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
SHA="shasum -a 256"; command -v sha256sum >/dev/null 2>&1 && SHA=sha256sum
for t in $(git tag -l 'freeze-*'); do
  sig=$(git verify-tag "$t" 2>&1 | grep -o 'Good "git" signature.*ED25519 key SHA256:[^ ]*' || echo "BAD SIGNATURE")
  rec=$(git cat-file -p "$t" | grep -o 'sha256(FREEZE_MANIFEST.md)=[0-9a-f]*' | cut -d= -f2)
  act=$(git show "$t:FREEZE_MANIFEST.md" | $SHA | cut -d' ' -f1)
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
`git checkout freeze-triage-v1.6-2026-12-15` and continue from Step 4.

## Step 4. Recompute every public hash (2 minutes)

This reads the manifest's Public table and checks each file against its row.

```sh
awk '/^### /{sec=$2} /^\| `/{n=split($0,a,"`"); h=""; for(i=2;i<=n;i+=2) if (length(a[i])==64 && a[i] !~ /[^0-9a-f]/) h=a[i]; if (h!="") print sec, a[2], h}' \
  FREEZE_MANIFEST.md > ../manifest_rows.txt
grep '^Public ' ../manifest_rows.txt | while read -r sec f h; do
  [ "$($SHA "$f" | cut -d' ' -f1)" = "$h" ] && echo "OK        $f" || echo "MISMATCH  $f"
done
```

Every line must say `OK`. The manifest lists the public files in the Public table, the held files in
the Withheld, Engine-check and Received tables, and old hashes in the Superseded table.

## Step 5. Confirm what is published and what is held (2 minutes)

```sh
# every held file must be absent from the whole history, not just from the current commit
git log --all --format= --name-only | sort -u > ../ever_published.txt
grep -E '^(Withheld,|Engine-check|Received) ' ../manifest_rows.txt | while read -r sec f h; do
  grep -qxF "$f" ../ever_published.txt && echo "PUBLISHED (unexpected)  $f" || echo "held      $f"
done

# every file in the repository must be in the Public table, except three: the manifest itself
# (the signed tag records its hash, checked in Step 3) and the two attestation files the manifest
# names as outside its hash (VERIFY.md, FREEZE_MANIFEST.md.ots)
grep '^Public ' ../manifest_rows.txt | awk '{print $2}' | sort > ../public_rows.txt
git ls-files | grep -vxF -e FREEZE_MANIFEST.md -e VERIFY.md -e FREEZE_MANIFEST.md.ots \
  | sort | comm -23 - ../public_rows.txt   # prints nothing if all accounted for
```

Every held line must say `held`, and the last command must print nothing.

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
