"""Download the Add a Link deployment round tasks from Phabricator.

Fetch only. Nothing here interprets anything — parsing lives in
parse_rounds.py, so that re-parsing never re-downloads and a change to the
parser can be judged against bytes that did not move underneath it.

Pages are cached on disk and never re-fetched unless --refresh is passed.
Phabricator is a free service run for other people's benefit; this reads
nineteen pages, once.

Conduit, Phabricator's API, would be the better source. It rejects anonymous
callers (ERR-INVALID-SESSION) and issuing a token would put a credential in the
loop for data that is already public, so the rendered page is used instead.

    python scripts/fetch_rounds.py
"""

from __future__ import annotations

import argparse
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw" / "phabricator"

USER_AGENT = "Groundtruth/0.1 (https://github.com/Muhammad-Haris-3; hariskhokhar975@gmail.com)"

# The deployment rounds, read off the epic T304110.
#
# T290011 is deliberately absent: it is the superseded "[OLD] third round" and
# T304542 replaced it. Including both would double-count a round and, worse,
# would attach two different dates to the same wikis.
#
# T308140 does not exist. The numbering jumps from the 14th round (T308139) to
# the 15th (T308141), which is a gap in Phabricator's ids and not a missing
# round — the rounds themselves run 2..18 unbroken.
ROUNDS: dict[int, str] = {
    2: "T284481",
    3: "T304542",
    4: "T304548",
    5: "T304549",
    6: "T304550",
    7: "T304551",
    8: "T308133",
    9: "T308134",
    10: "T308135",
    11: "T308136",
    12: "T308137",
    13: "T308138",
    14: "T308139",
    15: "T308141",
    16: "T308142",
    17: "T308143",
    18: "T308144",
}

# The epic, and the later three-wiki addition that is not part of the numbered
# rounds. Both are fetched so the parser can see everything that assigns a wiki
# a date, rather than only what fits the round scheme.
EXTRA: dict[str, str] = {
    "epic": "T304110",
    "later_three": "T371600",
}


def fetch(task: str, *, refresh: bool = False) -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / f"{task}.html"
    if path.exists() and not refresh:
        return path

    request = urllib.request.Request(
        f"https://phabricator.wikimedia.org/{task}",
        headers={"User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        body = response.read()

    # Written as bytes and decoded at parse time. Phabricator serves UTF-8 and
    # these pages carry language names in their own scripts — decoding here and
    # re-encoding to write would be one more place to corrupt Võro.
    path.write_bytes(body)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="re-fetch cached pages")
    args = parser.parse_args()

    tasks = {f"round_{n:02d}": t for n, t in sorted(ROUNDS.items())} | EXTRA

    for label, task in tasks.items():
        cached = (RAW / f"{task}.html").exists()
        path = fetch(task, refresh=args.refresh)
        size = path.stat().st_size
        state = "cached" if cached and not args.refresh else "fetched"
        print(f"{state:8} {label:14} {task:9} {size:>9,} bytes")
        if state == "fetched":
            time.sleep(1.0)

    print(f"\n{len(tasks)} pages in {RAW}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except urllib.error.URLError as exc:
        print(f"fetch failed: {exc}", file=sys.stderr)
        sys.exit(1)
