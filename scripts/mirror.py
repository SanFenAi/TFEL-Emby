#!/usr/bin/env python3
"""Mirror the TFEL Emby icon library into this repository.

Downloads TFEL-Emby.json and every icon PNG from the upstream Vercel host,
stores the PNGs under icons/, and writes two rewritten JSON files whose
icon URLs point at this repository (jsDelivr CDN and GitHub raw).
"""
import concurrent.futures
import json
import pathlib
import time
import urllib.parse
import urllib.request

SOURCE_JSON = "https://emby-icon.vercel.app/TFEL-Emby.json"
JSDELIVR_BASE = "https://cdn.jsdelivr.net/gh/SanFenAi/TFEL-Emby@main"
RAW_BASE = "https://raw.githubusercontent.com/SanFenAi/TFEL-Emby/main"
ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT / "icons"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fetch(url, timeout=60):
    parts = urllib.parse.urlsplit(url)
    quoted = urllib.parse.urlunsplit(
        (parts.scheme, parts.netloc,
         urllib.parse.quote(urllib.parse.unquote(parts.path)),
         parts.query, ""))
    last_error = None
    for attempt in range(4):
        try:
            request = urllib.request.Request(
                quoted, headers={"User-Agent": "TFEL-Emby-mirror/1"})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except Exception as error:  # retry transient network failures
            last_error = error
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"failed to download {url}: {last_error}")


def download_icon(icon):
    filename = urllib.parse.unquote(
        urllib.parse.urlsplit(icon["url"]).path.rsplit("/", 1)[-1])
    if not filename or "/" in filename or filename in (".", ".."):
        raise RuntimeError(f"bad icon filename for {icon['name']}: {filename!r}")
    data = fetch(icon["url"])
    if not data.startswith(PNG_SIGNATURE):
        raise RuntimeError(f"{icon['name']} ({filename}) is not a PNG")
    (ICONS_DIR / filename).write_bytes(data)
    return filename, len(data)


def main():
    document = json.loads(fetch(SOURCE_JSON).decode("utf-8-sig"))
    icons = document["icons"]
    if not icons:
        raise RuntimeError("upstream icon list is empty")
    ICONS_DIR.mkdir(exist_ok=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        results = list(pool.map(download_icon, icons))
    filenames = [name for name, _ in results]
    if len(set(filenames)) != len(filenames):
        raise RuntimeError("duplicate icon filenames in upstream list")

    # Drop stale icons that upstream no longer lists.
    keep = set(filenames)
    for existing in ICONS_DIR.iterdir():
        if existing.is_file() and existing.name not in keep:
            existing.unlink()

    for filename, base in (("TFEL-Emby.json", JSDELIVR_BASE),
                           ("TFEL-Emby-raw.json", RAW_BASE)):
        rewritten = {
            "name": document.get("name", "TFEL图标"),
            "description": "TFEL Emby 透明 PNG 图标库镜像（SanFenAi/TFEL-Emby）",
            "icons": [
                {"name": icon["name"],
                 "url": f"{base}/icons/"
                        f"{urllib.parse.quote(name)}"}
                for icon, name in zip(icons, filenames)
            ],
        }
        (ROOT / filename).write_text(
            json.dumps(rewritten, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")

    total = sum(size for _, size in results)
    print(f"mirrored {len(icons)} icons, {total} bytes")


if __name__ == "__main__":
    main()
