# Audit Notes - install_vader.py

## Key problems found in original script

1. **Incorrect data source for NLTK VADER**
   - Original script downloaded `vader_lexicon.csv` from a third-party repository.
   - NLTK expects its own `vader_lexicon.zip` package structure.

2. **Hard-coded machine-specific path only**
   - No CLI option or environment override.
   - Limited portability and hard to test.

3. **Fallback depended on variables from outer scope**
   - `url` / `filepath` were relied on in `except` branch.
   - Works accidentally here, but brittle and harder to maintain.

4. **No proper verification for NLTK resource resolution**
   - `nltk.download(...)` called, but actual path presence not validated via `nltk.data.find`.

5. **No exit codes and no tests**
   - Hard to automate or integrate in CI.

## Improvements implemented

- Switched to official NLTK install method (`nltk.download`) as primary.
- Added robust fallback to download official NLTK zip package directly.
- Added argument parsing (`--download-dir`, `--timeout`).
- Added deterministic download directory resolution with environment support.
- Added atomic file write strategy for fallback download.
- Added explicit success/failure return values and process exit codes.
- Added pytest suite covering resolution logic, fallback behavior, and success paths.

## Behavior intentionally preserved

- Still installs VADER data to a local NLTK data directory.
- Still prints human-readable status updates.
- Still includes fallback behavior if primary path fails.
- Keeps original legacy default path as final fallback default.
