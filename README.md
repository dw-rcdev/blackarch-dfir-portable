# BlackArch DFIR Portable

Can a USB workstation retain an investigator’s tools and settings across different PCs while leaving attached evidence disks untouched?

This project explores that question through a persistent, encrypted BlackArch Linux workstation for digital forensics and incident response (DFIR). The target is x86-64 UEFI hardware. Development starts on Apple silicon with portable Python tests and an emulated PC.

**Status** · The case verification prototype runs locally. The bootable image, encryption layout and hardware tests are planned. No image is available for field use.

## Try a case handoff

A second analyst receives a working copy of a case. Can they tell which files changed since the handoff? Run this from the repository root with Python 3.10 or later. The example uses fictional records and a temporary directory.

```sh
work=$(mktemp -d)
cp -R examples/case-001 "$work/case"
python3 evidence.py create "$work/case" "$work/baseline.json"
python3 evidence.py verify "$work/case" "$work/baseline.json"
```

The first check should print `Verified 2 files`. Now edit a note and rename a log in the copy.

```sh
printf 'Review complete\n' >> "$work/case/notes.txt"
mv "$work/case/events.log" "$work/case/archive.log"
python3 evidence.py verify "$work/case" "$work/baseline.json"
```

Expected output with exit status 1

```text
ADDED 'archive.log'
MISSING 'events.log'
CHANGED 'notes.txt'
```

A rename produces two entries because the inventory tracks relative paths. Exit status 0 means success, 1 means a mismatch and 2 indicates an input or processing error. Creation refuses to overwrite an existing baseline.

## What the check establishes

Each SHA-256 digest covers file contents. The inventory excludes permissions, timestamps, extended attributes and empty directories. Use a stable, offline working copy. Reads may update access times. Links and special files inside the tree are rejected. Concurrent changes, hostile filesystems and live acquisition are outside the prototype’s scope.

Keep the reference manifest under independent control. Someone who can replace both copies can create a matching inventory. A match alone cannot establish provenance or custody. See [NIST IR 8387](https://doi.org/10.6028/NIST.IR.8387) for preservation considerations.

## Research plan

[Workstation design and experiments](docs/research.md) covers persistence, boot trust, write isolation and recovery. This is an independent project unaffiliated with BlackArch.

Run the test suite with `python3 -m unittest discover -s tests -v`. Use synthetic fixtures for contributions. Keep case material, credentials, identifiers and disk images out of commits, issues and CI logs.
