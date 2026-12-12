"""Compare public OpenAlex and ORCID works with the curated bibliography. Read only."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import html
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlencode
from urllib.request import Request, urlopen


AUTHOR = "A5064523954"
ORCID = "0000-0002-4915-9165"
BASE = Path(__file__).resolve().parents[1] / "data" / "papers.json"


def doi_key(value):
    text = unquote((value or "").strip()).casefold()
    text = re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", text)
    if text and not re.fullmatch(r"10\.\d{4,9}/\S+", text):
        raise ValueError("Invalid DOI")
    return text


def title_key(value):
    text = html.unescape(re.sub(r"<[^>]*>", "", value or ""))
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def fetch(url):
    """Retry short-lived outages. Avoid logging the request URL or any API key."""
    headers = {"User-Agent": "HuatianZhao-Publications/1.0", "Accept": "application/json"}
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=20) as response:
                return json.load(response)
        except HTTPError as error:
            if attempt == 2 or error.code not in {408, 429, 500, 502, 503, 504}:
                raise
        except (URLError, TimeoutError, ConnectionError):
            if attempt == 2:
                raise
        time.sleep(2 ** (attempt + 1))


def openalex():
    params = {
        "filter": f"author.id:{AUTHOR}", "corpus": "all", "per_page": 100,
        "select": "id,title,doi,publication_year,authorships,type,is_retracted",
    }
    if key := os.environ.get("OPENALEX_API_KEY", "").strip():
        params["api_key"] = key
    seen = set()
    for page in range(1, 101):
        params["page"] = page
        data = fetch("https://api.openalex.org/works?" + urlencode(params, safe=":,"))
        for work in data["results"]:
            if work["id"] in seen:
                raise ValueError("Duplicate across OpenAlex pages")
            seen.add(work["id"])
            yield {
                "source": "OpenAlex", "url": work["id"], "type": work.get("type"),
                "title": work.get("title") or "", "doi": doi_key(work.get("doi")),
                "year": work.get("publication_year"), "is_retracted": work.get("is_retracted"),
                "authors": [a["author"]["display_name"] for a in work.get("authorships", [])],
            }
        if len(seen) == data["meta"]["count"]:
            return
        if not data["results"]:
            break
    raise ValueError("Incomplete OpenAlex response")


def orcid():
    data = fetch(f"https://pub.orcid.org/v3.0/{ORCID}/works")
    for group in data["group"]:
        summaries = group["work-summary"]
        if not summaries:
            raise ValueError("Empty ORCID group")
        for work in summaries:
            ids = (work.get("external-ids") or {}).get("external-id") or []
            # A parent book or a different version can carry a different DOI.
            dois = {doi_key(i.get("external-id-value")) for i in ids
                    if i.get("external-id-type", "").lower() == "doi"
                    and i.get("external-id-relationship", "self") == "self"}
            year = ((work.get("publication-date") or {}).get("year") or {}).get("value")
            for doi in sorted(dois - {""}) or [""]:
                yield {
                    "source": "ORCID",
                    "url": f"https://pub.orcid.org/v3.0/{ORCID}/work/{work['put-code']}",
                    "type": work.get("type"), "title": work["title"]["title"]["value"],
                    "doi": doi, "year": int(year) if year else None,
                }


def compare(local, incoming):
    """Match persistent identifiers first. Never silently equate different DOIs."""
    known = set()
    local_titles = defaultdict(list)
    warnings = []
    for row in local:
        doi, title = doi_key(row.get("doi")), title_key(row["title"])
        if not title:
            raise ValueError("Missing local title")
        if doi and doi in known:
            warnings.append({"reason": "duplicate_local_doi", "doi": doi, "title": row["title"]})
        elif title in local_titles:
            warnings.append({"reason": "duplicate_local_title", "doi": doi, "title": row["title"]})
        if doi:
            known.add(doi)
        local_titles[title].append(doi)

    by_title = defaultdict(set)
    for row in incoming:
        if not title_key(row["title"]) and not row["doi"]:
            raise ValueError("Source record without title or DOI")
        if row["doi"] and (title := title_key(row["title"])):
            by_title[title].add(row["doi"])
        if row.get("is_retracted"):
            warnings.append({"reason": "retraction_flag", "record": row})

    groups = defaultdict(list)
    for row in incoming:
        title = title_key(row["title"])
        doi = row["doi"]
        if not doi and len(by_title[title]) == 1:
            doi = next(iter(by_title[title]))
        groups[(doi, "" if doi else title)].append(row)

    review = []
    for (doi, _), records in groups.items():
        titles = {title_key(row["title"]) for row in records} - {""}
        matches = [d for title in titles for d in local_titles.get(title, [])]
        if doi in known or (not doi and matches):
            continue
        if matches:
            reason = "check_different_doi" if any(matches) else "add_doi_to_existing"
        elif any(len(by_title[t]) > 1 for t in titles):
            reason = "check_same_title_multiple_dois"
        else:
            reason = "new_doi" if doi else "new_title_without_doi"
        review.append({"reason": reason, "doi": doi, "title": records[0]["title"],
                       "local_dois_for_title": matches, "records": records})
    review.sort(key=lambda r: (r["reason"], r["title"] or "", r["doi"]))
    return review, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=BASE)
    parser.add_argument("--output", type=Path, help="JSON report outside the website")
    args = parser.parse_args()
    output = args.output or Path(tempfile.mkdtemp(prefix="hz-review-")) / "candidates.json"
    if output.resolve() in {BASE.resolve(), args.catalog.resolve()}:
        parser.error("Refusing to overwrite the bibliography")
    local = json.loads(args.catalog.read_text(encoding="utf-8-sig"))
    if not isinstance(local, list):
        parser.error("The bibliography must be a JSON array")
    sources, errors, rows = {}, {}, []
    for name, reader in [("OpenAlex", openalex), ("ORCID", orcid)]:
        try:
            works = list(reader())
            if not works:
                raise ValueError("Empty profile")
            sources[name] = len(works)
            rows.extend(works)
        except Exception as error:
            # An exception's string representation may contain a token-bearing URL.
            errors[name] = f"HTTP {error.code}" if isinstance(error, HTTPError) else type(error).__name__
            print(f"::error::{name} failed ({errors[name]}). Results are incomplete.", file=sys.stderr)
    review, warnings = compare(local, rows)
    report = {
        "checked_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "openalex_author": AUTHOR, "orcid": ORCID, "complete": not errors,
        "source_record_counts": sources, "errors": errors, "catalog_count": len(local),
        "review_count": len(review), "candidates": review, "warnings": warnings,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status = f"{len(review)} candidate(s), {len(warnings)} warning(s), {len(errors)} failed source(s)."
    print(("::warning::" if review or warnings else "") + status)
    if path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(path, "a", encoding="utf-8") as stream:
            stream.write(f"### Bibliography review\n\n{status}\n\nSee the candidates artifact.\n")
    else:
        print(output.resolve())
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
