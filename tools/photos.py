#!/usr/bin/env python3
"""List photos in ops/photo-bank.md that no page uses yet. Usage: python3 tools/photos.py [topic]"""
import re, sys
from pathlib import Path
ROOT = Path(__file__).parent.parent; LOW = 20
used = set(re.findall(r"\d{8,13}-[0-9a-f]{11,12}", "".join(p.read_text() for p in (ROOT / "content").rglob("*.html"))))
bank = [[c.strip() for c in l.split("|")] for l in (ROOT / "ops/photo-bank.md").read_text().splitlines() if re.match(r"\d{8,13}-[0-9a-f]+ \|", l)]
free = [b for b in bank if b[0] not in used]
topic = sys.argv[1].lower() if len(sys.argv) > 1 else ""
for i, t, alt in free:
    if topic in t.split() or not topic: print(f"{i} | {t} | {alt}")
print(f"{len(free)} of {len(bank)} unused. Topics: {' '.join(sorted({w for b in bank for w in b[1].split()}))}")
if len(free) < LOW: print(f"LOW (under {LOW}): refill this run, see Photos in ops/playbooks/00-standing-context.md")
