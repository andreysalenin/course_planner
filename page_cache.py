"""
A small on-disk cache for downloaded web pages.

Every page the generator needs is saved, exactly as downloaded, in the
`cache/` folder next to this file, with `cache/index.json` recording where
each one came from and when:

    cache/
        index.json
        ZEIT3220_2027_timetable.html
        academic_calendar.html

    data, info = page_cache.get(name, url, download, parse)

`get` reads the saved page when there is one and only downloads when the page
is missing or `force=True`. A fresh download is saved only after `parse`
accepts it, so an error page or a "please verify you are human" page never
replaces a good copy.

    info = {"file", "url", "fetched", "source"}
    source: "cache"       read from the cache folder
            "downloaded"  downloaded just now (and saved)
            "stale"       a refresh was asked for but failed; old copy used
"""

import datetime as dt
import json
from pathlib import Path

CACHE_DIR = Path(__file__).resolve().parent / "cache"
INDEX = CACHE_DIR / "index.json"


class CacheError(RuntimeError):
    """The page is not in the cache and could not be downloaded, or the
    cached copy could not be read."""


def _read_index():
    try:
        return json.loads(INDEX.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _write_index(index):
    CACHE_DIR.mkdir(exist_ok=True)
    INDEX.write_text(json.dumps(index, indent=2, sort_keys=True),
                     encoding="utf-8")


def load(name):
    """Saved page text and its index entry, or (None, None)."""
    path = CACHE_DIR / name
    if not path.exists():
        return None, None
    entry = dict(_read_index().get(name) or {})
    if "fetched" not in entry:        # file dropped in by hand: use its date
        entry["fetched"] = dt.datetime.fromtimestamp(
            path.stat().st_mtime).isoformat(timespec="seconds")
    return path.read_text(encoding="utf-8"), entry


def store(name, url, text):
    """Save a downloaded page and record it in the index."""
    CACHE_DIR.mkdir(exist_ok=True)
    (CACHE_DIR / name).write_text(text, encoding="utf-8")
    index = _read_index()
    index[name] = {"url": url, "bytes": len(text.encode("utf-8")),
                   "fetched": dt.datetime.now().isoformat(timespec="seconds")}
    _write_index(index)
    return index[name]


def _reason(exc):
    return f"{type(exc).__name__}: {str(exc).splitlines()[0][:200]}"


def get(name, url, download, parse, force=False, offline=False):
    """Return (parse(page), info) for the page saved as `name`.

    download(url) -> page text        parse(text) -> data (raises if unusable)

    force    download again even if a copy is saved
    offline  never download; fail if nothing is saved
    """
    text, entry = load(name)

    if text is not None and not force:
        try:
            data = parse(text)
        except Exception as exc:  # noqa: BLE001
            raise CacheError(
                f"the saved copy cache/{name} could not be read "
                f"({_reason(exc)}). Run again with --force to download a "
                f"fresh one.") from exc
        return data, {"file": name, "url": entry.get("url", url),
                      "fetched": entry["fetched"], "source": "cache"}

    if offline and text is None:
        raise CacheError(f"cache/{name} does not exist and --offline was "
                         f"given, so it cannot be downloaded.")

    failure = None
    if not offline:
        try:
            fresh = download(url)
            data = parse(fresh)                     # check before saving
            entry = store(name, url, fresh)
            return data, {"file": name, "url": url,
                          "fetched": entry["fetched"], "source": "downloaded"}
        except Exception as exc:  # noqa: BLE001
            failure = _reason(exc)

    if text is not None:                            # refresh failed: old copy
        try:
            data = parse(text)
        except Exception as exc:  # noqa: BLE001
            raise CacheError(
                f"could not refresh {url} ({failure}) and the saved copy "
                f"cache/{name} could not be read ({_reason(exc)}).") from exc
        return data, {"file": name, "url": entry.get("url", url),
                      "fetched": entry["fetched"], "source": "stale",
                      "error": failure or "--offline was given"}

    raise CacheError(f"could not download {url} ({failure}) and there is no "
                     f"saved copy in cache/{name}.")
