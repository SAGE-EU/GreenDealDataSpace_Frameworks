"""Validate the GDDS machine-readable rulebook and keep its README index current.

Usage (from the repository root or from machine-readable-rulebook/):
    python machine-readable-rulebook/scripts/gdds_rulebook.py validate
    python machine-readable-rulebook/scripts/gdds_rulebook.py status [--write]
"""
import argparse
import copy
import html
import json
import pathlib
import re
import sys

from jsonschema import Draft202012Validator

BOOK = pathlib.Path(__file__).resolve().parent.parent      # machine-readable-rulebook/
REPO = BOOK.parent                                         # GitBook text lives here
SCHEMA = json.loads((BOOK / "schema" / "gdds-rule-record.schema.json").read_text(encoding="utf-8"))
RULES = BOOK / "rules"
EXAMPLES = BOOK / "examples"
README = BOOK / "README.md"
SITE = "https://frameworks.greendealdata.eu/"

# Fields always set from the start; everything else may be an empty placeholder while drafting.
CORE = ["@context", "@id", "version", "level", "source", "decisionStatus"]
# Fields a person fills in (parent and parameters are left out: null / [] can be a final answer).
FILLABLE = ["title", "statement", "strength", "deonticType", "accountable", "executor", "pattern",
            "buildingBlock", "enforcementClass", "assuranceLevel", "control", "evidence",
            "trustFramework", "expressions"]
STRICT_STATUSES = {"provisional", "agreed"}
AREAS = {"PART": "Trust & Participation Governance",
         "CONF": "Conformity Framework & Governance Enforcement",
         "SOV": "Data Sovereignty & Technical Governance"}

STRICT = Draft202012Validator(SCHEMA)
_draft = copy.deepcopy(SCHEMA)
_draft["required"] = CORE
DRAFT = Draft202012Validator(_draft)


def is_empty(value):
    return value in ("", [], {}) or (isinstance(value, dict) and set(value) == {"en"} and not value["en"])


def prune(record):
    """Drop empty placeholders so the draft check only judges what is filled in."""
    return {k: v for k, v in record.items() if not is_empty(v)}


def to_fill(record):
    return [f for f in FILLABLE if is_empty(record.get(f, ""))]


# --- GitBook links ----------------------------------------------------------------------------

def slug(heading):
    """Anchor GitBook gives a heading (e.g. '1.1. Tiered model' -> 'id-1.1.-tiered-model')."""
    text = html.unescape(heading)
    text = re.sub(r"\[\^[^\]]*\]", "", text)                 # footnote markers
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)     # links -> link text
    text = re.sub(r"<[^>]+>", "", text)                      # html tags
    text = text.replace("&", " and ").replace("*", "").replace("_", " ").lower()
    text = re.sub(r"[^a-z0-9.]+", "-", text).strip("-")
    return "id-" + text if text[:1].isdigit() else text


def page_anchors(md_file):
    return {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.+?)\s*$", md_file.read_text(encoding="utf-8"), re.M)}


def check_source(url):
    """Return an error message if the GitBook link has no page or heading in this repo, else None."""
    if not url.startswith(SITE):
        return f"source is not a GDDS Frameworks link: {url}"
    path, _, anchor = url[len(SITE):].partition("#")
    candidates = [REPO / f"{path}.md", REPO / path / "README.md"] if path else [REPO / "README.md"]
    page = next((c for c in candidates if c.is_file()), None)
    if page is None:
        return f"source page not found in the GitBook text: {url}"
    if anchor and anchor not in page_anchors(page):
        return f"source heading not found on {page.relative_to(REPO).as_posix()}: #{anchor}"
    return None


# --- Loading and checking ---------------------------------------------------------------------

def load(folder):
    out = []
    for path in sorted(folder.rglob("*.json")):
        try:
            out.append((path, json.loads(path.read_text(encoding="utf-8"))))
        except json.JSONDecodeError as err:
            out.append((path, err))
    return out


def check_record(path, record, is_example):
    errors = []
    rid = record.get("@id", "")
    local = rid.removeprefix("gdds:rule/")
    if not is_example:
        if path.stem != local:
            errors.append(f"file name {path.name} does not match @id {rid}")
        area = local.split("-")[1] if local.count("-") >= 2 else ""
        if path.parent.name != area:
            errors.append(f"file is in folder {path.parent.name}/, expected {area}/")
        if path.parent.parent.name != f"L{record.get('level')}":
            errors.append(f"file is in {path.parent.parent.name}/ but level is {record.get('level')}")
    strict = record.get("decisionStatus") in STRICT_STATUSES
    validator, data = (STRICT, record) if strict else (DRAFT, prune(record))
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in err.path) or "(record)"
        errors.append(f"{where}: {err.message}")
    for url in record.get("source", []):
        problem = check_source(url)
        if problem:
            errors.append(problem)
    return errors


def validate(_args):
    failed, seen, filled = False, {}, 0
    rules = load(RULES)
    for folder, items, is_example in ((RULES, rules, False), (EXAMPLES, load(EXAMPLES), True)):
        for path, record in items:
            name = path.relative_to(BOOK).as_posix()
            if isinstance(record, Exception):
                print(f"FAIL {name}: not valid JSON ({record})")
                failed = True
                continue
            if not is_example:
                rid = record.get("@id")
                if rid in seen:
                    print(f"FAIL {name}: duplicate @id {rid} (also in {seen[rid]})")
                    failed = True
                seen[rid] = name
            errors = check_record(path, record, is_example)
            for e in errors:
                print(f"FAIL {name}: {e}")
            failed |= bool(errors)
            if not is_example and not errors and not to_fill(record):
                filled += 1
    if not failed and readme_table(rules) != current_table():
        print("FAIL README.md: rule index is out of date; run: python scripts/gdds_rulebook.py status --write")
        failed = True
    total = sum(1 for _, r in rules if not isinstance(r, Exception))
    print(f"{total} rules, {filled} complete, {total - filled} still drafting." + (" Errors above." if failed else " OK."))
    return 1 if failed else 0


# --- README index -----------------------------------------------------------------------------

START, END = "<!-- index:start -->", "<!-- index:end -->"


def sort_key(record):
    local = record["@id"].split("GDDS-", 1)[1]
    area, num = local.split("-", 1)
    return [list(AREAS).index(area) if area in AREAS else 99] + [int(n) for n in num.split(".")]


def readme_table(rules):
    records = sorted((r for _, r in rules if not isinstance(r, Exception)), key=sort_key)
    lines = []
    for area, label in AREAS.items():
        group = [r for r in records if r["@id"].startswith(f"gdds:rule/GDDS-{area}-")]
        lines += [f"### {label} ({area}, {len(group)} rules)", "",
                  "| Rule | Statement | Filled | Status | Source |", "| --- | --- | --- | --- | --- |"]
        for r in group:
            local = r["@id"].removeprefix("gdds:rule/")
            text = " ".join(r["statement"].get("en", "").split()) or "_(empty)_"
            if len(text) > 110:
                text = text[:107].rstrip() + "…"
            text = text.replace("|", "\\|")
            done = len(FILLABLE) - len(to_fill(r))
            srcs = " ".join(f"[{i + 1}]({u})" for i, u in enumerate(r["source"]))
            lines.append(f"| [{local}](rules/L{r['level']}/{area}/{local}.json) | {text} | {done}/{len(FILLABLE)} | {r['decisionStatus']} | {srcs} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def current_table():
    text = README.read_text(encoding="utf-8")
    return text.split(START, 1)[1].split(END, 1)[0].lstrip("\n") if START in text else ""


def status(args):
    table = readme_table(load(RULES))
    if not args.write:
        print(table)
        return 0
    text = README.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    README.write_text(f"{head}{START}\n{table}{END}{rest.split(END, 1)[1]}", encoding="utf-8")
    print("README.md rule index updated.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="check every rule record and the README index")
    st = sub.add_parser("status", help="print the rule index (or write it into README.md)")
    st.add_argument("--write", action="store_true")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    return {"validate": validate, "status": status}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
