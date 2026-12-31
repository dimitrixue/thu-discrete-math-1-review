"""Write a local inventory to stdout. Never modify source files."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
root = parser.parse_args().folder.resolve()
if not root.is_dir():
    parser.error("Expected a course directory")
seen, rows = {}, []
for path in sorted(root.rglob("*")):
    rel = path.relative_to(root)
    if any(s.startswith(".") or s == "node_modules" for s in rel.parts):
        continue
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
        continue
    row = dict(path=rel.as_posix(), visibility="local")
    try:
        digest = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        key = digest.hexdigest()
        row.update(bytes=path.stat().st_size, sha256=key, duplicate_of=seen.get(key))
        seen.setdefault(key, row["path"])
    except OSError as error:
        row.update(error=error.strerror)
    rows.append(row)
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(rows, ensure_ascii=False, indent=2))
