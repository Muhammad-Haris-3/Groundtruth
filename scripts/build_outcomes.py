"""Rebuild the trial's four outcomes per wiki-month, from the public dumps.

Streams each mediawiki_history file straight out of HTTP through bzip2 and keeps
only what the outcomes need. The 31 panel wikis are ~25 GB compressed; the rows
that matter are a rounding error on that, and NFR-4 refuses to commit the
archives anyway, so nothing is written to disk but the result.

The panel this produces has NO TREATMENT COLUMN. Nothing here needs to know
which wiki-months were treated, and building it blind is what stops a definition
being nudged once the difference is visible. M3 joins treatment in one line.

    python scripts/build_outcomes.py             # every panel wiki
    python scripts/build_outcomes.py --wiki mnwiki
"""

from __future__ import annotations

import argparse
import bz2
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SCHEMA = DATA / "mediawiki_history_schema.json"

USER_AGENT = "Groundtruth/0.1 (https://github.com/Muhammad-Haris-3; hariskhokhar975@gmail.com)"
SNAPSHOT = "2026-07"
BASE = "https://dumps.wikimedia.org/other/mediawiki_history"

PANEL_START = "2021-01"
PANEL_END = "2026-06"
YEARS = range(2021, 2027)

ACTIVATION_WINDOW = timedelta(hours=24)
RETENTION_WINDOW = timedelta(days=15)

# R-3, the placebo outcome. Add a Link is offered to newcomers, so it should not
# move the editing of accounts that have been active over a year. If it appears
# to, the design is picking up whatever else happened to those wikis at the same
# time, and the newcomer estimate cannot be separated from it.
ESTABLISHED_AGE = timedelta(days=365)

# Verified against real rows, not assumed: mnwiki yields exactly this many
# columns and each probed index holds what the schema claims. A TSV with no
# header is read entirely on trust in column order, so the trust is established.
EXPECTED_COLUMNS = 78


def load_schema() -> dict[str, int]:
    fields = json.loads(SCHEMA.read_text(encoding="utf-8"))
    if len(fields) != EXPECTED_COLUMNS:
        raise SystemExit(f"schema has {len(fields)} fields, expected {EXPECTED_COLUMNS}")
    return {name: index for index, name in enumerate(fields)}


def parse_ts(value: str) -> datetime | None:
    # '2012-12-28 12:36:29.0'
    if not value or len(value) < 19:
        return None
    try:
        return datetime.strptime(value[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def file_urls(wiki: str) -> list[str]:
    """Yearly files for larger wikis, one all-time file for the rest.

    The readme states the rule: very big wikis monthly, medium yearly, small in
    a single file. A downloader that knows only one scheme returns nothing at
    all for fourteen of the thirty-one panel wikis, and returns it silently.
    """
    urls = [f"{BASE}/{SNAPSHOT}/{wiki}/{SNAPSHOT}.{wiki}.{year}.tsv.bz2" for year in YEARS]
    if head_ok(urls[0]):
        return urls
    return [f"{BASE}/{SNAPSHOT}/{wiki}/{SNAPSHOT}.{wiki}.all-time.tsv.bz2"]


def head_ok(url: str) -> bool:
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.status == 200
    except urllib.error.HTTPError:
        return False
    except urllib.error.URLError:
        return False


def stream_rows(url: str, *, attempts: int = 8):
    """Decompressed lines, without the archive ever reaching disk.

    Resumes rather than restarts. A multi-hour run over a saturated line will
    have connections dropped under it — this pass died on

        ConnectionResetError: [WinError 10054] An existing connection was
        forcibly closed by the remote host

    partway through a wiki. Retrying the file from the beginning would throw
    away up to a gigabyte already transferred, on the exact connection that has
    just proved unreliable.

    So the count of COMPRESSED bytes consumed is tracked, and a retry re-requests
    from that offset with a Range header and keeps feeding the SAME
    BZ2Decompressor. The decompressor's internal state carries across the break,
    so the byte stream continues as though nothing happened and no row is
    duplicated or lost. dumps.wikimedia.org honours Range.
    """
    decompressor = bz2.BZ2Decompressor()
    remainder = b""
    offset = 0
    delay = 2.0

    for attempt in range(attempts):
        headers = {"User-Agent": USER_AGENT}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        try:
            request = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(request, timeout=300) as response:
                if offset and response.status != 206:
                    # Range was ignored; the body starts from zero again and
                    # feeding it to a mid-stream decompressor would corrupt
                    # everything silently. Start clean instead.
                    decompressor = bz2.BZ2Decompressor()
                    remainder = b""
                    offset = 0
                while True:
                    chunk = response.read(1 << 20)
                    if not chunk:
                        break
                    offset += len(chunk)
                    try:
                        block = decompressor.decompress(chunk)
                    except EOFError:
                        break
                    if not block:
                        continue
                    block = remainder + block
                    lines = block.split(b"\n")
                    remainder = lines.pop()
                    for line in lines:
                        if line:
                            yield line
            if remainder:
                yield remainder
            return
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as exc:
            if attempt == attempts - 1:
                raise
            print(
                f"      network error at byte {offset:,} ({type(exc).__name__}); "
                f"resuming in {delay:.0f}s [{attempt + 1}/{attempts - 1}]",
                flush=True,
            )
            time.sleep(delay)
            delay = min(delay * 2, 60.0)


def collect(wiki: str, idx: dict[str, int], verbose: bool = True):
    """One pass over every file for a wiki.

    Accumulated across ALL files before anything is computed, because the
    fifteen-day window spills over a year boundary: an account registering in
    December is still a newcomer in January, in the next file.
    """
    registered: dict[str, str] = {}           # user key -> registration month
    edits: dict[str, list[tuple[float, bool]]] = defaultdict(list)  # key -> (hours since registration, reverted)
    established: dict[str, int] = defaultdict(int)  # month -> ns0 edits by accounts > 1 year old

    i_entity = idx["event_entity"]
    i_type = idx["event_type"]
    i_ts = idx["event_timestamp"]
    i_ns = idx["page_namespace"]
    i_reverted = idx["revision_is_identity_reverted"]
    i_ev_created = idx["event_user_creation_timestamp"]
    i_ev_id = idx["event_user_id"]
    i_ev_text = idx["event_user_text"]
    i_ev_bot = idx["event_user_is_bot_by_historical"]
    i_u_id = idx["user_id"]
    i_u_text = idx["user_text"]
    i_u_created = idx["user_creation_timestamp"]
    i_u_bot = idx["user_is_bot_by_historical"]
    i_u_self = idx["user_is_created_by_self"]

    for url in file_urls(wiki):
        if verbose:
            print(f"    {url.rsplit('/', 1)[-1]}", flush=True)
        seen = 0
        for raw in stream_rows(url):
            row = raw.decode("utf-8", "replace").split("\t")
            if len(row) != EXPECTED_COLUMNS:
                # C-1. Never parse by position through a row of unknown width.
                raise SystemExit(f"{url}: row with {len(row)} columns, expected {EXPECTED_COLUMNS}")
            seen += 1
            entity = row[i_entity]

            if entity == "user":
                if row[i_type] != "create":
                    continue
                if row[i_u_bot]:
                    continue
                # SELF-created accounts only, and this is the difference between
                # a denominator and a wrong one.
                #
                # Wikimedia's unified login creates an account automatically the
                # first time an existing user visits another wiki. Those are
                # registrations in the database and are not newcomers: they are
                # established editors arriving from another language. On mnwiki
                # they are 25,742 of 36,247 accounts in the panel window.
                #
                # Counting them inflated the denominator 3.4x at the median and
                # by a factor that GROWS over time — 1.9x in 2021 against 11.9x
                # in 2026 — which is the worst possible shape for a design that
                # reads changes over time. Restricting to self-created reproduces
                # the Analytics API's figure exactly: 10,305 against 10,305.
                #
                # The numerators need no equivalent filter. Outcomes are computed
                # by iterating over registered accounts, so an account excluded
                # here contributes no edits either.
                if row[i_u_self] != "true":
                    continue
                created = row[i_u_created] or row[i_ev_created]
                month = created[:7]
                if not (PANEL_START <= month <= PANEL_END):
                    continue
                # The SUBJECT of the event, not the actor. They are identical on
                # 297 of 300 sampled registrations and differ on the rest, which
                # are accounts created by somebody else — keying on the actor
                # would credit those registrations to an administrator.
                key = row[i_u_id] or row[i_u_text]
                if key:
                    registered[key] = month
                continue

            if entity != "revision" or row[i_type] != "create":
                continue
            if row[i_ns] != "0":
                continue
            if row[i_ev_bot]:
                continue
            created_at = parse_ts(row[i_ev_created])
            if created_at is None:
                continue
            at = parse_ts(row[i_ts])
            if at is None:
                continue
            age = at - created_at
            if age > ESTABLISHED_AGE:
                # R-3 only needs a monthly count, so no per-account state is
                # kept for these — which is what makes the second pass cheap.
                month_of_edit = row[i_ts][:7]
                if PANEL_START <= month_of_edit <= PANEL_END:
                    established[month_of_edit] += 1
                continue
            if age < timedelta(0) or age > RETENTION_WINDOW:
                continue
            key = row[i_ev_id] or row[i_ev_text]
            if not key:
                continue
            edits[key].append((age.total_seconds() / 3600.0, row[i_reverted] == "true"))

        if verbose:
            print(f"      {seen:,} rows", flush=True)

    return registered, edits, established


def outcomes(registered: dict[str, str], edits: dict[str, list[tuple[float, bool]]]):
    """O-1 to O-4 per registration month, each beside its denominator."""
    months: dict[str, dict[str, float]] = defaultdict(
        lambda: {
            "accounts": 0,
            "activated": 0,
            "retained": 0,
            "constructive_edits": 0,
            "edits_all": 0,
            "edits_reverted": 0,
        }
    )
    activation_hours = ACTIVATION_WINDOW.total_seconds() / 3600.0

    for key, month in registered.items():
        bucket = months[month]
        bucket["accounts"] += 1
        history = edits.get(key)
        if not history:
            continue
        constructive_early = any(h <= activation_hours and not rev for h, rev in history)
        constructive_late = any(h > activation_hours and not rev for h, rev in history)
        bucket["activated"] += int(constructive_early)
        bucket["retained"] += int(constructive_late)
        bucket["constructive_edits"] += sum(1 for _h, rev in history if not rev)
        bucket["edits_all"] += len(history)
        bucket["edits_reverted"] += sum(1 for _h, rev in history if rev)

    return months


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wiki", action="append", help="limit to these wikis")
    parser.add_argument("--out", default="outcomes.csv")
    parser.add_argument("--panel", help="panel CSV in data/ (default wiki_panel.csv)")
    args = parser.parse_args()

    idx = load_schema()
    panel_file = DATA / (args.panel or "wiki_panel.csv")
    panel = [r["wiki"] for r in csv.DictReader(panel_file.open(encoding="utf-8"))]
    wikis = args.wiki or panel
    unknown = [w for w in wikis if w not in panel]
    if unknown:
        raise SystemExit(f"not in the committed panel: {unknown}")

    # Checkpoint per wiki.
    #
    # This pass reads ~30 GB over a saturated line and takes hours. Holding
    # every result in memory until the last wiki finishes means a failure at
    # wiki 40 discards all forty — which is not a theoretical risk over that
    # long a run, and is the kind of loss that is obvious only after it happens.
    #
    # Each wiki's rows are written as they are computed, and a wiki with a part
    # file already on disk is skipped. A crash therefore costs the wiki in
    # flight and nothing else, and re-running is a resume.
    parts = DATA / "raw" / "outcome_parts" / (args.panel or "wiki_panel.csv").replace(".csv", "")
    parts.mkdir(parents=True, exist_ok=True)

    fields = [
        "wiki", "month", "accounts", "activated", "retained",
        "constructive_edits", "edits_all", "edits_reverted",
        "o1_activation", "o2_retention", "o3_edits_per_account", "o4_revert_rate",
        "r3_established_edits",
    ]

    done = {p.stem for p in parts.glob("*.csv")}
    if done:
        print(f"resuming: {len(done)} wikis already checkpointed, {len(set(wikis) - done)} to go\n")

    for position, wiki in enumerate(wikis, 1):
        part = parts / f"{wiki}.csv"
        if part.exists():
            print(f"[{position}/{len(wikis)}] {wiki} — checkpointed, skipping", flush=True)
            continue
        print(f"[{position}/{len(wikis)}] {wiki}", flush=True)
        registered, edits, established = collect(wiki, idx)
        rows: list[dict[str, str]] = []
        for month, bucket in sorted(outcomes(registered, edits).items()):
            accounts = bucket["accounts"]
            all_edits = bucket["edits_all"]
            rows.append(
                {
                    "wiki": wiki,
                    "month": month,
                    "accounts": f"{accounts:.0f}",
                    "activated": f"{bucket['activated']:.0f}",
                    "retained": f"{bucket['retained']:.0f}",
                    "constructive_edits": f"{bucket['constructive_edits']:.0f}",
                    "edits_all": f"{all_edits:.0f}",
                    "edits_reverted": f"{bucket['edits_reverted']:.0f}",
                    # C-4: a rate with a zero denominator is absent, not zero.
                    "o1_activation": f"{bucket['activated'] / accounts:.6f}" if accounts else "",
                    "o2_retention": f"{bucket['retained'] / accounts:.6f}" if accounts else "",
                    "o3_edits_per_account": f"{bucket['constructive_edits'] / accounts:.6f}" if accounts else "",
                    "o4_revert_rate": f"{bucket['edits_reverted'] / all_edits:.6f}" if all_edits else "",
                    "r3_established_edits": str(established.get(month, 0)),
                }
            )
        # Written via a temporary file and renamed, so a process killed
        # mid-write leaves no half a wiki behind that the next run would trust
        # and skip.
        staging = part.with_suffix(".partial")
        with staging.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        staging.replace(part)

        print(
            f"    {len(registered):,} accounts, "
            f"{sum(len(v) for v in edits.values()):,} newcomer edits, "
            f"{len(rows)} months checkpointed",
            flush=True,
        )

    merged: list[dict[str, str]] = []
    missing = []
    for wiki in wikis:
        part = parts / f"{wiki}.csv"
        if not part.exists():
            missing.append(wiki)
            continue
        merged.extend(csv.DictReader(part.open(encoding="utf-8")))

    out = DATA / args.out
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(merged)
    print(f"\n{len(merged)} wiki-months -> data/{args.out}")
    if missing:
        print(f"INCOMPLETE — {len(missing)} wikis have no checkpoint: {', '.join(missing[:8])}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
