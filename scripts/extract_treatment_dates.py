"""Recover, per wiki, the date Add a Link was switched on — from the switch.

The treatment variable for this study is not "which round listed the wiki". Four
of sixteen wikis in round 14 never received the feature, because the model has to
pass evaluation first (FINDINGS.md F-3). What was actually enabled lives in
mediawiki-config, in

    'wgGELinkRecommendationsFrontendEnabled' => [ 'default' => false, ... ]

a per-wiki map of database name to boolean. Its git history dates every change.

Two files hold it. It was introduced in InitialiseSettings.php on 2021-01-20 and
moved to ext-GrowthExperiments.php on 2023-05-20 ("Migrate GrowthExperiments
config to its own file"). `git log --follow` on the newer file therefore reports
every wiki as changing on the migration date, which is a file move and not a
deployment. Both histories are read and joined.

Diffs are not parsed. The whole map is reconstructed at every commit that
touched either file and consecutive states are compared, so a wiki's flip is
found by the value changing rather than by a line appearing in a hunk — which is
what makes reordered, reindented and bulk-migrated commits harmless.

Requires a FULL clone. A blobless one re-fetches per commit and does not finish.

    git clone https://github.com/wikimedia/operations-mediawiki-config.git
    python scripts/extract_treatment_dates.py --repo path/to/operations-mediawiki-config
"""

from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

FLAG = "wgGELinkRecommendationsFrontendEnabled"
FILES = ("wmf-config/InitialiseSettings.php", "wmf-config/ext-GrowthExperiments.php")

# 'abwiki' => true,   |   'aswiki' => false, // T344319
ENTRY = re.compile(r"^\s*'([a-z0-9_-]+)'\s*=>\s*(true|false)\s*,?\s*(?://\s*(.*))?$")


def git(repo: Path, *args: str, binary: bool = False):
    out = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        check=True,
    )
    return out.stdout if binary else out.stdout.decode("utf-8", errors="replace")


# The flag was introduced on 2021-01-20 ("[beta] GrowthExperiments: set link
# recommendation feature flags"). InitialiseSettings.php has 13,388 commits over
# its life and only ~2,300 after that date; reading the rest means streaming
# thousands of megabyte-sized versions of a file that cannot contain the flag.
SINCE = "2021-01-01"


def commits(repo: Path) -> list[tuple[str, str, str, str]]:
    """(sha, date, subject, path), oldest first, for every commit touching either file.

    COMMITTER date (%cd), not author date (%ad), and it is not a detail.

    An author date is when somebody wrote a patch; a committer date is when it
    entered this branch, which is when it deployed. Long-lived patches make the
    two differ by a great deal here — 368e27930 was authored 2020-02-27 and
    landed 2022-01-19, 675a801f6 was authored 2020-04-29 and landed 2022-05-23.
    Neither has anything to do with Growth; one drops a user group and the other
    removes CodeReview. They merely happened to be the commits at which those
    wikis were first observed.

    Using %ad put twenty-three wikis a year or two before the flag existed at
    all, and — worse, because it is silent — sorted the state machine into the
    wrong order, so every comparison after it was against the wrong previous
    state. Sorting is by %ct for the same reason.
    """
    rows: list[tuple[str, str, str, str, int]] = []
    for path in FILES:
        log = git(
            repo,
            "log",
            "--reverse",
            f"--since={SINCE}",
            "--date=short",
            "--format=%H%x01%cd%x01%ct%x01%s",
            "--",
            path,
        )
        for line in log.splitlines():
            if not line.strip():
                continue
            sha, date, stamp, subject = line.split("\x01", 3)
            rows.append((sha, date, subject, path, int(stamp)))
    rows.sort(key=lambda r: r[4])
    return [(sha, date, subject, path) for sha, date, subject, path, _ in rows]


def flag_map(blob: str) -> dict[str, bool] | None:
    """The per-wiki map, or None if this file version does not define the flag."""
    start = blob.find(f"'{FLAG}'")
    if start == -1:
        return None
    opened = blob.find("[", start)
    if opened == -1:
        return None

    depth = 0
    out: dict[str, bool] = {}
    for line in blob[opened:].splitlines():
        depth += line.count("[") - line.count("]")
        match = ENTRY.match(line)
        if match:
            name, value, _comment = match.groups()
            if name != "default":
                out[name] = value == "true"
        if depth <= 0 and out:
            break
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path, help="full clone of mediawiki-config")
    args = parser.parse_args()

    repo: Path = args.repo
    if not (repo / ".git").exists():
        print(f"not a git repo: {repo}", file=sys.stderr)
        return 1

    todo = commits(repo)
    print(f"{len(todo)} commits touch the two config files")

    # One `git cat-file --batch` for every version, rather than one `git show`
    # per commit — at this many commits the process spawns dominate on Windows.
    #
    # Read as a STREAM. InitialiseSettings.php is over a megabyte and there are
    # thousands of versions of it; collecting the output of this into memory
    # first is several gigabytes, and each version is finished with the moment
    # its map has been parsed.
    process = subprocess.Popen(
        ["git", "-C", str(repo), "cat-file", "--batch"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert process.stdin and process.stdout

    def feed() -> None:
        try:
            for sha, _date, _subject, path in todo:
                process.stdin.write(f"{sha}:{path}\n".encode())
            process.stdin.close()
        except BrokenPipeError:
            pass

    import threading

    writer = threading.Thread(target=feed, daemon=True)
    writer.start()

    def read_blob() -> str | None:
        """The next object from the batch stream, or None if git reported it missing."""
        header = process.stdout.readline().decode("utf-8", errors="replace").strip()
        if not header or header.endswith(("missing", "ambiguous")):
            return None
        size = int(header.split()[2])
        chunks: list[bytes] = []
        remaining = size
        while remaining > 0:
            chunk = process.stdout.read(remaining)
            if not chunk:
                break
            remaining -= len(chunk)
            chunks.append(chunk)
        process.stdout.read(1)  # the newline git writes after each object
        return b"".join(chunks).decode("utf-8", errors="replace")

    events: list[dict[str, str]] = []
    state: dict[str, bool] = {}
    seen_flag = False

    for index, (sha, date, subject, path) in enumerate(todo):
        blob = read_blob()
        if index % 500 == 0 and index:
            print(f"  ...{index}/{len(todo)} versions read")
        if blob is None:
            continue
        current = flag_map(blob)
        if current is None:
            continue

        # The migration commit moves the flag between files without changing it.
        # Both files exist that day; comparing against the previous state (the
        # old file) yields no events, which is correct and is the reason states
        # are compared rather than diffs read.
        if not seen_flag:
            seen_flag = True
            for wiki, value in sorted(current.items()):
                events.append(
                    {
                        "wiki": wiki,
                        "date": date,
                        "enabled": str(value).lower(),
                        "change": "initial",
                        "commit": sha[:12],
                        "file": path,
                        "subject": subject[:90],
                    }
                )
            state = current
            continue

        for wiki in sorted(set(current) | set(state)):
            before = state.get(wiki)
            after = current.get(wiki)
            if before == after:
                continue
            if after is None:
                change = "removed"
            elif before is None:
                change = "added"
            else:
                change = "flipped"
            events.append(
                {
                    "wiki": wiki,
                    "date": date,
                    "enabled": "" if after is None else str(after).lower(),
                    "change": change,
                    "commit": sha[:12],
                    "file": path,
                    "subject": subject[:90],
                }
            )
        state = current

    DATA.mkdir(parents=True, exist_ok=True)
    fields = ["wiki", "date", "enabled", "change", "commit", "file", "subject"]
    with (DATA / "flag_events.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(events)

    turned_on = [e for e in events if e["enabled"] == "true"]
    first_on: dict[str, dict[str, str]] = {}
    for event in turned_on:
        first_on.setdefault(event["wiki"], event)

    # A wiki switched off after being switched on is not a staggered adopter.
    # The estimator assumes treatment is absorbing; these are the units that
    # break it, so they are named rather than averaged into the result.
    off_after_on = sorted(
        {e["wiki"] for e in events if e["enabled"] == "false" and e["wiki"] in first_on}
    )

    with (DATA / "treatment_dates.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["wiki", "first_enabled", "commit", "later_disabled"]
        )
        writer.writeheader()
        for wiki, event in sorted(first_on.items()):
            writer.writerow(
                {
                    "wiki": wiki,
                    "first_enabled": event["date"],
                    "commit": event["commit"],
                    "later_disabled": "yes" if wiki in off_after_on else "",
                }
            )

    dates = sorted({event["date"] for event in first_on.values()})
    print(f"{len(events)} flag events -> data/flag_events.csv")
    print(f"{len(first_on)} wikis ever enabled -> data/treatment_dates.csv")
    if dates:
        print(f"first enabled {dates[0]}, last {dates[-1]}, {len(dates)} distinct dates")
    if off_after_on:
        print(f"\nENABLED THEN DISABLED ({len(off_after_on)}): {', '.join(off_after_on)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
