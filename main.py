#!/usr/bin/env python3
"""The World in One Image — Friday 27 November 2026.

Copies the pre-generated front page held in this repository
(out/entry.png) to $MAKEFUN_OUTPUT_DIR/entry.png. No network, no
clock, no randomness, no third-party libraries: two runs write
byte-identical output, because the file copied is fixed.

Six stories, verified against wire reports first published on
27 November 2026 (UTC):
  1. New Zealand's ruling coalition falls one seat short of a
     majority in the final election count: 65 of 130 seats, so PM
     Christopher Luxon needs the centrist Opportunity Party (7 seats)
     to stay in power.
  2. A drone attack on a Kuwaiti air-defence site kills two Italian
     technicians working for Rheinmetall Italia; Italy and Kuwait
     blame Iran, and Tehran denies any role.
  3. Ousted Bangladesh PM Sheikh Hasina, sentenced to death in
     absentia, says she will return from Delhi on 16 December.
  4. Argentina's Congress approves a bill barring the central bank
     from printing money to fund government spending.
  5. A cyberattack takes news agency AFP's Forum content platform
     offline; the attackers are unknown.
  6. A 24-hour Tube strike starts in London, disrupting commuters.
"""

import os
import shutil
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    source = here / "out" / "entry.png"
    if not source.is_file():
        raise SystemExit(f"missing source image: {source}")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = Path(out_dir) / "entry.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    if target.stat().st_size != source.stat().st_size:
        raise SystemExit("copied image size differs from source")


if __name__ == "__main__":
    main()
