"""Private in-app RepDB cache. No public dataset distribution."""
import json, re, threading, os, tempfile
from pathlib import Path
from urllib.parse import quote
import httpx

BASE = "https://exercise-dataset.com/"
ROOT = Path(os.getenv("DATA_DIR", "/data")) / "repdb"
LOCK = threading.RLock()
INDEX = None

def load():
    global INDEX
    with LOCK:
        if INDEX is not None:
            return INDEX
        ROOT.mkdir(parents=True, exist_ok=True)
        path = ROOT / "exercises.json"
        if path.exists():
            raw = path.read_bytes()
        else:
            with httpx.Client(timeout=45, follow_redirects=True) as client:
                r = client.get(BASE + "exercises.json")
                r.raise_for_status()
                raw = r.content
        if len(raw) > 25_000_000:
            raise ValueError("Dataset too large")
        data = json.loads(raw)
        rows = data["exercises"]
        index = {}
        for e in rows:
            slug = e["id"]
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,150}",slug) or slug in index or not e.get("name_en"):
                raise ValueError("Invalid exercise record")
            index[slug] = e
        if len(index) < 500 or data["count"] != len(index):
            raise ValueError("Incomplete exercise catalog")
        if not path.exists():
            tmp = path.with_suffix(".tmp")
            tmp.write_bytes(raw)
            tmp.replace(path)
        INDEX = index
        return INDEX

def image(slug, pose):
    e = load().get(slug)
    if not e:
        raise KeyError(slug)
    rel = e.get("images", {}).get("flat", {}).get(pose)
    if not isinstance(rel,str) or not re.fullmatch(r"images/flat/[a-zA-Z0-9_-]+\.webp",rel):
        raise KeyError(pose)
    path = ROOT / rel
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=12,follow_redirects=True) as c:
        r=c.get(BASE+quote(rel,safe="/"))
        r.raise_for_status()
        raw=r.content
    if len(raw)>2_000_000 or raw[:4]!=b"RIFF" or raw[8:12]!=b"WEBP":
        raise ValueError("Invalid image")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary=Path(handle.name)
        try:
            handle.write(raw)
            handle.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return path
