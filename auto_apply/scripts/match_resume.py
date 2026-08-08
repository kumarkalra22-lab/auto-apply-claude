#!/usr/bin/env python3
"""Score each resume in resumes.json against a job title; print the best match.

Usage: python3 match_resume.py "Director of Engineering, Platform"
Prints JSON {"id", "label", "path", "score"} for the best resume,
or NO_MATCH if no resume keyword appears in the title. No fallback:
a job that matches nothing must be skipped.

Resume paths in resumes.json may be absolute or relative to the
auto_apply/ directory; the printed path is always absolute.
"""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CONFIG = BASE / "resumes.json"


def score(title: str, keywords: list[str]) -> int:
    t = title.lower()
    total = 0
    for kw in keywords:
        if kw.lower() in t:
            # Longer, more specific keywords score higher (word count squared)
            total += len(kw.split()) ** 2
    return total


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("usage: match_resume.py <job title>")
    title = " ".join(sys.argv[1:])
    resumes = json.loads(CONFIG.read_text())["resumes"]
    best, best_score = None, 0
    for r in resumes:
        s = score(title, r["keywords"])
        if s > best_score:
            best, best_score = r, s
    if not best:
        print("NO_MATCH")
        return
    path = Path(best["path"])
    if not path.is_absolute():
        path = (BASE / path).resolve()
    print(json.dumps({"id": best["id"], "label": best["label"],
                      "path": str(path), "score": best_score}))


if __name__ == "__main__":
    main()
