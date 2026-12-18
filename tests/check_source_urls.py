import json
import hashlib
import urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
urls = json.loads(Path("data/source_urls.json").read_text())
def check(item):
    doc_id, info = item
    try:
        local = Path("data/clean") / info["filename"]
        request = urllib.request.Request(
            info["url"], headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            remote = response.read()
        matched = (
            hashlib.sha256(remote).hexdigest()
            == hashlib.sha256(local.read_bytes()).hexdigest()
        )
        return doc_id, "MATCH" if matched else "MISMATCH"
    except Exception as e:
        return doc_id, str(e)
with ThreadPoolExecutor(max_workers=5) as pool:
    for doc_id, status in pool.map(check, urls.items()):
        print(doc_id, status)
