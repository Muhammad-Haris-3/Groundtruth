"""Turn the cached round pages into a wiki list and a set of dated candidates.

Two outputs, deliberately separate:

  data/round_wikis.csv          which wikis belong to which round
  data/round_date_candidates.csv  every sentence in a round that proposes a date

The wiki list is machine-extracted and trustworthy: it comes from a real table
in the task description, one row per wiki, with the language code in its own
cell. Nothing about it needs judgement.

The DATE is not, and this script does not pretend otherwise. A round's real
deployment date lives in prose — "Deploy front-end, April 12, (except for
gorwiki which will be deployed within T308134 on May 17th)" — among dozens of
comment timestamps, scheduling questions that were never acted on, and pasted
log output. A regex that picked one would be right most of the time, and the
times it was wrong would be invisible.

The treatment date IS the experiment here. A wiki dated a month late is a wiki
whose first treated month is scored as untreated, in a design whose entire
content is when treatment happened. So this script only gathers candidates with
the sentence each came from, and a human commits the answer with that sentence
recorded beside it in data/deployments.csv.

    python scripts/fetch_rounds.py && python scripts/parse_rounds.py
"""

from __future__ import annotations

import csv
import html
import re
import sys
from pathlib import Path

from fetch_rounds import EXTRA, RAW, ROUNDS

DATA = Path(__file__).resolve().parent.parent / "data"

# Language codes as they appear beside the name: ISO-ish, lowercase, and
# sometimes hyphenated or three letters (fiu-vro, gom, roa-tara, zh-yue).
CODE = re.compile(r"^[a-z][a-z0-9]{1,7}(?:-[a-z0-9]{2,7})*$")

# "<Language> Wikipedia<tab-or-space><code>", found anywhere in a list item so
# that a nested "Training models \n Danish Wikipedia\tda" is caught too.
WIKI_ROW = re.compile(
    r"([A-Z][A-Za-zÀ-ɏ'.\- ]{1,40}?)\s*Wikipedia\s*[\t ]\s*"
    r"([a-z][a-z0-9]{0,7}(?:-[a-z0-9]{2,7})*)\b"
)

MONTHS = (
    "January|February|March|April|May|June|July|August|September|October|"
    "November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
)
# A date written by a person: "April 12", "May 17th", "April 12, 2023".
WRITTEN_DATE = re.compile(rf"\b({MONTHS})\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s*(20\d{{2}}))?")

# Phabricator's own comment timestamps, e.g. "Apr 12 2023, 1:06 PM". These are
# when someone typed, not when anything deployed, and there are dozens per page.
COMMENT_STAMP = re.compile(rf"\b({MONTHS})\s+\d{{1,2}}\s+20\d{{2}},\s*\d{{1,2}}:\d{{2}}\s*[AP]M")

DEPLOY_WORD = re.compile(
    r"\b(deploy(?:ed|ing|ment)?|enabl(?:e|ed|ing)|roll(?:ed)?\s*out|live|scap|announce[d]?)\b",
    re.I,
)


def text_of(fragment: str) -> str:
    fragment = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S | re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return html.unescape(fragment)


def description_of(page: str) -> str:
    """Everything before the comment timeline.

    The wiki table is in the description. Comments also contain tables — later
    rounds quote earlier ones — and taking those too would assign a wiki to
    whichever round happened to mention it.
    """
    cut = page.find("phui-timeline")
    return page if cut == -1 else page[:cut]


def wikis_in(page: str) -> list[tuple[str, str]]:
    """Wikis named in the description, as (language code, language name).

    The rounds are checkbox lists, not tables, and they are not consistently
    formatted. Across the eighteen: mostly "Finnish Wikipedia\tfi", but round 18
    separates with a space rather than a tab, round 7 prefixes some items with a
    literal "[x]", round 17 appends a note after the code ("Tigrinya
    Wikipedia\tti see T308143#8827377"), and rounds 4 and 5 give the database
    name "abwiki" where the rest give "ab".

    So the shape is matched anywhere inside a list item rather than anchored,
    and codes are normalised. Both concessions are to a decade of different
    people typing.
    """
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for item in re.findall(r"<li[^>]*>(.*?)</li>", description_of(page), flags=re.S | re.I):
        cleaned = re.sub(r"[ ]", " ", text_of(item))
        for match in WIKI_ROW.finditer(cleaned):
            name = " ".join(match.group(1).split())
            code = match.group(2)
            # "abwiki" and "ab" are the same wiki under two conventions. Left
            # apart they become two units, one of which never matches an
            # outcome series and silently drops out.
            if code.endswith("wiki") and len(code) > 4:
                code = code[: -len("wiki")]
            if CODE.match(code) and code not in seen:
                seen.add(code)
                found.append((code, name))
    return found


def date_candidates(page: str) -> list[tuple[str, str]]:
    """(date-as-written, the sentence it appeared in) for plausible statements."""
    body = text_of(page)
    body = COMMENT_STAMP.sub(" ", body)  # drop "typed at" noise before splitting
    out: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for raw in re.split(r"(?<=[.!?])\s+|\n", body):
        sentence = " ".join(raw.split())
        if not (12 <= len(sentence) <= 400):
            continue
        if not DEPLOY_WORD.search(sentence):
            continue
        for match in WRITTEN_DATE.finditer(sentence):
            key = (match.group(0), sentence)
            if key not in seen:
                seen.add(key)
                out.append(key)
    return out


def main() -> int:
    DATA.mkdir(parents=True, exist_ok=True)
    tasks = {f"{n}": t for n, t in sorted(ROUNDS.items())} | {"later": EXTRA["later_three"]}

    wiki_rows: list[dict[str, str]] = []
    date_rows: list[dict[str, str]] = []

    for round_label, task in tasks.items():
        page = (RAW / f"{task}.html").read_bytes().decode("utf-8", errors="replace")

        wikis = wikis_in(page)
        for code, name in wikis:
            wiki_rows.append(
                {"round": round_label, "task": task, "wiki_code": code, "wiki_name": name}
            )

        candidates = date_candidates(page)
        for written, sentence in candidates:
            date_rows.append(
                {"round": round_label, "task": task, "date_written": written, "sentence": sentence}
            )

        print(f"round {round_label:>5}  {task:9}  {len(wikis):>3} wikis  {len(candidates):>3} date candidates")

    with (DATA / "round_wikis.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["round", "task", "wiki_code", "wiki_name"])
        writer.writeheader()
        writer.writerows(wiki_rows)

    with (DATA / "round_date_candidates.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["round", "task", "date_written", "sentence"])
        writer.writeheader()
        writer.writerows(date_rows)

    codes = [r["wiki_code"] for r in wiki_rows]
    duplicated = sorted({c for c in codes if codes.count(c) > 1})

    print(f"\n{len(wiki_rows)} wiki-round rows, {len(set(codes))} distinct wikis")
    print(f"{len(date_rows)} date candidates -> data/round_date_candidates.csv")
    if duplicated:
        # Not an error to fail on, but it must be seen: a wiki in two rounds has
        # two candidate treatment dates and one of them is wrong.
        print(f"\nWIKIS APPEARING IN MORE THAN ONE ROUND ({len(duplicated)}): {', '.join(duplicated)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
