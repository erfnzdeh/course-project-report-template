#!/usr/bin/env python3
"""Remove the legacy AAT layout tables from the bundled XB fonts.

The XB fonts ship both OpenType layout (GSUB/GPOS) and Apple's AAT layout
(morx/feat/prop/just). HarfBuzz -- which XeTeX has used for shaping since
2017 -- applies `morx` *instead of* GSUB whenever a font provides it, and the
`morx` tables in these fonts predate Unicode Arabic input: they perform no
initial/medial/final joining and mis-substitute a few letters. The result is
Persian text rendered as disconnected isolated glyphs.

Deleting the AAT tables leaves the (correct) OpenType tables as the only
option, so HarfBuzz shapes the text properly. DSIG is dropped as well since
any modification invalidates it.

Usage:
    python3 tools/strip-aat-tables.py [font.ttf ...]

With no arguments, every .ttf under styles/fonts/ is processed. Already-clean
fonts are left untouched.
"""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont

AAT_TABLES = ("morx", "mort", "feat", "prop", "just", "kerx", "bsln", "lcar", "opbd")
STALE_TABLES = ("DSIG",)

REPO_ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = REPO_ROOT / "styles" / "fonts"


def strip(path: Path) -> bool:
    font = TTFont(path)
    removed = [tag for tag in AAT_TABLES + STALE_TABLES if tag in font]
    if not removed:
        print(f"{path.name}: already clean")
        return False

    if "GSUB" not in font:
        raise SystemExit(
            f"{path.name}: refusing to strip AAT tables from a font with no GSUB "
            "-- it would lose all shaping"
        )

    for tag in removed:
        del font[tag]
    font.save(path)
    print(f"{path.name}: removed {', '.join(removed)}")
    return True


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv] or sorted(FONT_DIR.glob("*.ttf"))
    if not paths:
        raise SystemExit(f"no fonts found in {FONT_DIR}")
    changed = sum(strip(p) for p in paths)
    print(f"\n{changed} of {len(paths)} font(s) modified")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
