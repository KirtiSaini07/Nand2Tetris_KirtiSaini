"""
Compare two .hack files line by line.

Usage:
    python compare.py mine.hack official.hack

Prints PASS if both files have the same 16-bit lines, otherwise prints
the first differences and FAIL. Exit code is 0 for PASS, 1 for FAIL.
"""

import sys

MAX_DIFFS_SHOWN = 10


def read_hack(path):
    """Read a .hack file and return its non-empty lines (spaces removed)."""
    with open(path) as f:
        return [line.strip() for line in f if line.strip()]


def compare(mine_path, official_path):
    try:
        mine = read_hack(mine_path)
        official = read_hack(official_path)
    except OSError as err:
        print(f"Error: cannot read '{err.filename}': {err.strerror}")
        return False

    diffs = []
    for i in range(max(len(mine), len(official))):
        a = mine[i] if i < len(mine) else "(missing)"
        b = official[i] if i < len(official) else "(missing)"
        if a != b:
            diffs.append((i + 1, a, b))

    if not diffs:
        print(f"PASS: {mine_path} matches {official_path} ({len(mine)} lines)")
        return True

    if len(mine) != len(official):
        print(f"Line count differs: mine has {len(mine)}, official has {len(official)}")
    for line_no, a, b in diffs[:MAX_DIFFS_SHOWN]:
        print(f"Line {line_no}: mine {a}  official {b}")
    if len(diffs) > MAX_DIFFS_SHOWN:
        print(f"... and {len(diffs) - MAX_DIFFS_SHOWN} more differences")
    print(f"FAIL: {len(diffs)} line(s) differ")
    return False


def main():
    if len(sys.argv) != 3:
        print("Usage: python compare.py mine.hack official.hack")
        sys.exit(2)
    sys.exit(0 if compare(sys.argv[1], sys.argv[2]) else 1)


if __name__ == "__main__":
    main()
