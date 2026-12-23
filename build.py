import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
ESTIMATE = 7500
WELL_USED = 5000
LABELS = {"maker": "Maker", "owners": "Owner average", "estimate": "Estimate", "unknown": "Unknown"}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def cell(text):
    return str(text).replace("|", "\\|")


def link(source):
    return f"[{cell(source['title'])}]({source['url']})"


def used(printer):
    makers = [r for r in printer["reports"] if r["type"] == "maker"]
    if makers:
        return makers
    owners = [r for r in printer["reports"] if r["type"] == "owner" and r["hours"] >= WELL_USED]
    return owners if len(owners) > 1 else []


def lifespan(printer):
    reports = used(printer)
    if reports:
        average = round(sum(r["hours"] for r in reports) / len(reports) / 100) * 100
        return average, "maker" if reports[0]["type"] == "maker" else "owners"
    if printer["special"]:
        return None, "unknown"
    return ESTIMATE, "estimate"


def hours(printer):
    h = printer["average_hours"]
    if h is None:
        return "Unknown"
    return f"~{h:,}" if printer["confidence"] == "estimate" else f"{h:,}"


def sources(printer):
    out = [f"{link(r)}: {r['hours']:,} hours{' (' + r['note'] + ')' if r['note'] else ''}" for r in printer["reports"]]
    if printer["confidence"] == "estimate":
        out.append("[Average of the 5,000 to 10,000 hour range](../METHOD.md#estimates)")
    if printer["confidence"] == "unknown":
        out.append("Special machine, so the general range does not apply")
    return "<br>".join(out)


def main():
    data = json.loads((ROOT / "printers.json").read_text(encoding="utf-8"))
    printers = data["printers"]
    companies = {}
    for p in printers:
        p["average_hours"], p["confidence"] = lifespan(p)
        companies.setdefault(p["company"], []).append(p)
    (ROOT / "printers.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    folder = ROOT / "companies"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*.md"):
        old.unlink()
    for name, items in companies.items():
        lines = [f"# {name}", "", "[All companies](../COMPANIES.md)", "", "| Printer | Average lifespan (hours) | Type | Lifespan sources | Listed in |", "|---|---|---|---|---|"]
        for p in items:
            row = [cell(p["model"]), hours(p), LABELS[p["confidence"]], sources(p), "<br>".join(link(s) for s in p["listed_in"])]
            lines.append("| " + " | ".join(row) + " |")
        (folder / f"{slug(name)}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    totals = Counter(p["confidence"] for p in printers)
    lines = ["# Companies", "", f"{len(printers)} printers from {len(companies)} companies.", "", "| Type | Printers |", "|---|---|"]
    lines += [f"| {LABELS[k]} | {totals[k]} |" for k in LABELS]
    lines += ["", "| Company | Printers | With a real number |", "|---|---|---|"]
    for name, items in companies.items():
        real = sum(p["confidence"] in ("maker", "owners") for p in items)
        lines.append(f"| [{cell(name)}](companies/{slug(name)}.md) | {len(items)} | {real or ''} |")
    (ROOT / "COMPANIES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with open(ROOT / "printers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company", "model", "average_hours", "type", "reports_used", "lifespan_sources", "listed_in"])
        for p in printers:
            w.writerow([p["company"], p["model"], p["average_hours"] or "", p["confidence"], len(used(p)), " ; ".join(r["url"] for r in p["reports"]), " ; ".join(s["url"] for s in p["listed_in"])])

    rows = [[p["company"], p["model"], p["average_hours"], p["confidence"], len(used(p)), used(p)[0]["url"] if used(p) else ""] for p in printers if p["confidence"] != "estimate"]
    compact = {"version": 1, "estimate": ESTIMATE, "printers": rows}
    (ROOT / "printer-life.json").write_text(json.dumps(compact, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
