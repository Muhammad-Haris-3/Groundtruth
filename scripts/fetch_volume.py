"""Monthly new-account counts per wiki, from the Wikimedia Analytics API.

This is the denominator of every outcome and it is not an outcome. It counts
accounts created; it says nothing about what any account did, so none of
activation, retention, edit volume or revert rate can be derived from it.
Thresholding on it (I-1) selects on a pre-treatment characteristic, which is
legitimate. Nothing here reads editor behaviour.

Cached per wiki. Re-running fetches only what is missing.

    python scripts/fetch_volume.py
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
CACHE = DATA / "raw" / "volume"

USER_AGENT = "Groundtruth/0.1 (https://github.com/Muhammad-Haris-3; hariskhokhar975@gmail.com)"

# Wide enough that every treatment date has twelve months before it and the
# panel runs to the end of the dump snapshot. Wider than the panel on purpose:
# I-2 asks whether enough pre-treatment months EXIST, and that question cannot
# be answered by a window that starts where the panel does.
START = "2019010100"
END = "2026070100"

ENDPOINT = (
    "https://wikimedia.org/api/rest_v1/metrics/registered-users/new/"
    "{project}/monthly/{start}/{end}"
)


def db_to_project(dbname: str) -> str | None:
    """'fiu_vrowiki' -> 'fiu-vro.wikipedia'.

    Database names use underscores and a 'wiki' suffix; the API wants a dotted
    project domain with hyphens. Getting this wrong does not error — it 404s for
    exactly the hyphenated wikis and leaves them looking like wikis with no
    newcomers (F-7).

    Returns None for anything that is not a Wikipedia, which is every sister
    project and the special wikis that share the config file.
    """
    if not dbname.endswith("wiki"):
        return None
    stem = dbname[: -len("wiki")]
    if not stem or stem in {"test", "test2", "sources", "commons", "meta", "species"}:
        return None
    return f"{stem.replace('_', '-')}.wikipedia"


def fetch(project: str) -> dict | None:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{project.replace('.', '_')}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    url = ENDPOINT.format(project=project, start=START, end=END)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # A 404 is a real answer: the API has no series for this project. It is
        # recorded as such rather than retried or silently skipped.
        payload = {"error": f"HTTP {exc.code}"}
    except (urllib.error.URLError, TimeoutError) as exc:
        return {"error": f"transport: {exc}"}

    path.write_text(json.dumps(payload), encoding="utf-8")
    time.sleep(0.2)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=0, help="stop after N wikis (testing)")
    args = parser.parse_args()

    treated = list(csv.DictReader((DATA / "treatment_dates.csv").open(encoding="utf-8")))
    print(f"{len(treated)} wikis with a treatment date")

    rows: list[dict[str, str]] = []
    unmapped: list[str] = []
    failed: list[str] = []

    for index, record in enumerate(treated):
        if args.limit and index >= args.limit:
            break
        dbname = record["wiki"]
        project = db_to_project(dbname)
        if project is None:
            unmapped.append(dbname)
            continue

        payload = fetch(project)
        if not payload or "error" in payload or "items" not in payload:
            failed.append(f"{dbname} ({payload.get('error') if payload else 'none'})")
            continue

        for point in payload["items"][0]["results"]:
            rows.append(
                {
                    "wiki": dbname,
                    "project": project,
                    "month": point["timestamp"][:7],
                    "new_accounts": str(point["new_registered_users"]),
                }
            )

        if index % 50 == 0 and index:
            print(f"  ...{index}/{len(treated)}")

    with (DATA / "newcomer_volume.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["wiki", "project", "month", "new_accounts"])
        writer.writeheader()
        writer.writerows(rows)

    wikis = {r["wiki"] for r in rows}
    print(f"\n{len(rows):,} wiki-months for {len(wikis)} wikis -> data/newcomer_volume.csv")
    if unmapped:
        print(f"not a Wikipedia, skipped ({len(unmapped)}): {', '.join(sorted(unmapped)[:12])}")
    if failed:
        print(f"NO SERIES ({len(failed)}): {', '.join(sorted(failed)[:12])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
