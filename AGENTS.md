# Repository guidance

- Work in an isolated checkout; preserve existing behavior, licenses, source pins, and local data.
- Run `python3 -B .github/ci/check-pins.py` for hash inventory, device patch scope and no-autoinstall policy. Never run firmware preparation, root installation, driver removal, hardware probes or module loading without explicit authorization. A metadata check is not evidence that a driver builds or works on a physical system.
- Run `python3 -B .github/ci/check-source.py` with the same shell/Ruff tools as CI. Do not import or execute installation scripts for syntax checks.
- Pin third-party GitHub Actions to reviewed commits; use read-only CI permissions and redacted secret checks. Never bypass failing tests or advisories. Document test scope and limitations; publish only verified changes after review.
- Keep credentials, device identifiers, local paths, personal logs and private environment details out of commits.
