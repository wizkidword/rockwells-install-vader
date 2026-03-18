from __future__ import annotations

import io
import sys
import types
import zipfile
from pathlib import Path

import install_vader


def test_resolve_download_dir_priority(tmp_path, monkeypatch):
    explicit = tmp_path / "explicit"
    monkeypatch.setenv("NLTK_DATA_DIR", str(tmp_path / "envdir"))
    assert install_vader.resolve_download_dir(explicit) == explicit


def test_resolve_download_dir_env(monkeypatch, tmp_path):
    env_path = tmp_path / "env"
    monkeypatch.setenv("NLTK_DATA_DIR", str(env_path))
    assert install_vader.resolve_download_dir(None) == env_path


def test_manual_fallback_download_writes_zip(tmp_path, monkeypatch):
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, mode="w") as zf:
        zf.writestr("vader_lexicon/vader_lexicon.txt", "good\t2.0")
    payload.seek(0)

    class DummyResponse(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            self.close()

    def fake_urlopen(url, timeout=30):
        return DummyResponse(payload.getvalue())

    monkeypatch.setattr(install_vader.urllib.request, "urlopen", fake_urlopen)

    output = install_vader._manual_fallback(tmp_path, timeout=1)
    assert output.exists()
    assert output.name == "vader_lexicon.zip"


def test_install_vader_prefers_nltk_success(tmp_path, monkeypatch):
    state = {"download_called": False, "find_called": False}

    fake_data = types.SimpleNamespace(path=[])

    def fake_download(resource, download_dir=None, quiet=True):
        state["download_called"] = resource == "vader_lexicon"
        return True

    def fake_find(resource):
        state["find_called"] = resource == "sentiment/vader_lexicon.zip"
        return "ok"

    fake_data.find = fake_find
    fake_nltk = types.SimpleNamespace(download=fake_download, data=fake_data)

    monkeypatch.setitem(sys.modules, "nltk", fake_nltk)
    monkeypatch.setattr(install_vader, "_manual_fallback", lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("should not be called")))

    assert install_vader.install_vader(tmp_path, timeout=1) is True
    assert state["download_called"] is True
    assert state["find_called"] is True


def test_install_vader_fallback_when_nltk_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(install_vader, "_nltk_download", lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("nltk fail")))

    target = tmp_path / "sentiment" / "vader_lexicon.zip"

    def fake_manual(download_dir: Path, timeout: int = 30):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"zip")
        return target

    monkeypatch.setattr(install_vader, "_manual_fallback", fake_manual)
    assert install_vader.install_vader(tmp_path, timeout=1) is True
    assert target.exists()
