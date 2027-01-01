# Build, test, security and deployment pipeline

## Scope

ASUS ROG Crosshair X870E Hero Bluetooth initialization fix. Source-only firmware and driver preparation scripts for a narrowly scoped MediaTek adapter correction. CI deliberately validates metadata and scripts without building or installing the kernel module.

Source of truth: [workflow](.github/workflows/security.yml), [README](README.md) and [agent guidance](AGENTS.md). Commands below are for a disposable development checkout unless marked as an approved user deployment.

## Triggers and checks

The workflow runs on pull requests, pushes to `main`, and manual workflow dispatch. `offline` (Ubuntu 24.04, 10-minute timeout): checkout without submodules → redacted tracked-snapshot scan → setup uv 0.12.23 (checksums required, cache off) → install ShellCheck → source parser and pin/patch checks.

The default branch is `main`. GitHub's active Verified merge checks ruleset requires an up-to-date PR with `offline` successful and resolved review threads. Default branch deletion and non-fast-forward updates are blocked. The immutable version-tag ruleset blocks updates and deletion of tags matching `v*`, `rust-v*` and numeric-leading names. These rules have no bypass actors. Use the normal PR workflow; do not force-push or bypass a check.

## Prerequisites and local verification

Git, Bash, Python 3, curl, tar, sha256sum, ShellCheck, uv/uvx and public network access for scanner tools. The separate owner-approved installation uses Debian packages and the exact supported board/ABI in [README.md](README.md), staged verified firmware and driver sources, and root permission. Secure Boot and wrong ABI restrictions must stay intact.

Use an isolated checkout at the reviewed commit, not the installed checkout. Install missing CI dependencies only in a disposable development environment, not on an active owner device. These checks are hardware-free; never run setup or live control commands as tests.

```bash
bash .github/ci/secret-scan.sh
python3 -B .github/ci/check-source.py
python3 -B .github/ci/check-pins.py
```

## What the checks establish

`bash .github/ci/secret-scan.sh` downloads Gitleaks 8.30.1 over HTTPS into a temporary directory, verifies its pinned SHA-256, scans the committed `git archive HEAD` snapshot with built-in rules and 100% redaction, then removes the temporary directory. It does not scan all Git history, ignored files or submodule contents. Never paste secret scanner output or add suppressions to clear a finding.

`python3 -B .github/ci/check-source.py` reads tracked regular files only, parses Python (including extensionless Python scripts) with AST, runs shell syntax and ShellCheck at error severity, and runs Ruff 0.17.4 for S102, S307, S602, S605. It never imports or executes the script entry points.

`python3 -B .github/ci/check-pins.py` checks the five expected driver-source hash entries, the four-line btusb patch and expected USB identifier, and `AUTOINSTALL="no"`. It does not download source, compile, apply the patch or install firmware.

No CodeQL workflow or resolved pip/advisory graph is declared. No driver/firmware is fetched, built, installed or loaded by CI.

## Release and deployment

No repo-configured Actions secret is referenced in these workflows. Job permissions are `contents: read`; checkout does not persist credentials. The workflows fetch public CI tools and, where specified, runner packages. No release or deploy job, signing secret, publish credential, uploaded binary, or remote update is declared. Repository secret existence outside workflow references is not asserted.

A main merge publishes source, not a device change. Follow the README only on the supported machine after checking current kernel, firmware and hardware; retain other input devices because installation/removal disconnects Bluetooth. The documented `scripts/check-system` is a read-only device diagnostic, not CI. Booted kernel evidence is separate from build-only evidence for another ABI. Do not broaden the ABI filter or enable DKMS autoinstall to work around a failed check.

## Failure handling and rollback

Inspect the failed job and its exact commit in Actions, fix the underlying issue on a branch, then rerun the full required checks. Scanner failures or missing output are not a pass; review any credential exposure outside logs and revoke compromised credentials if confirmed. Revert the source change with a reviewed PR rather than rewriting main. For an owner-authorized installed-system rollback use the documented `sudo ./scripts/remove-mt6639-driver`, which restores the stock driver and reloads Bluetooth. Firmware is retained; firmware restoration is a separate administrative operation with no automatic uninstaller. Stop on mismatched hashes, running kernel, or Secure Boot. Never print device identity or pairing diagnostics in public reports.

## Evidence and limits

Review the exact PR and main workflow runs when releasing or deploying. Green automation establishes only the checks described above, not a working installed device. No real hardware access, live service modification or private test data is required for this pipeline. This page describes the checked-in workflows and rules as reviewed on 2027-01-01; update it with changes to those contracts.
