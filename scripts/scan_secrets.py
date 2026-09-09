"""Conservative credential-pattern scanner for portfolio source files."""

from __future__ import annotations

import re
from pathlib import Path

PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(?:api[_-]?key|secret|password)\s*[:=]\s*[\"'][^\"']{8,}"),
]
SKIP = {".git", ".venv", ".mypy_cache", ".pytest_cache", ".ruff_cache", "uv.lock"}


def main() -> int:
    hits = []
    for path in Path(".").rglob("*"):
        if not path.is_file() or any(part in SKIP for part in path.parts):
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        for pattern in PATTERNS:
            if pattern.search(text):
                hits.append(str(path))
    if hits:
        print("Potential secrets:", *sorted(set(hits)), sep="\n")
        return 1
    print("Secret scan passed: no credential patterns detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
