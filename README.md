# install_vader.py (Audited)

Audited and improved installer for NLTK's VADER lexicon.

## What it does

1. Tries the official `nltk.download('vader_lexicon')` path first.
2. If that fails, downloads the official NLTK package zip directly to:
   - `<download_dir>/sentiment/vader_lexicon.zip`
3. Exits with code `0` on success, `1` on failure.

## Usage

```bash
python3 install_vader.py
python3 install_vader.py --download-dir /path/to/nltk_data
python3 install_vader.py --timeout 60
```

## Download directory resolution order

1. `--download-dir`
2. `NLTK_DATA_DIR` environment variable
3. Legacy default path from the original script:
   `C:\Users\rockw\AppData\Local\Python\pythoncore-3.14-64\Lib\nltk\data`

## Validation

```bash
python3 -m py_compile install_vader.py
pytest -q
```
