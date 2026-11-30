"""Replay the fictional pickup case with Python's standard library."""
import argparse
import json
from datetime import datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / "fixtures" / "pickup.json"


def clock(value):
    parsed = datetime.strptime(value, "%H:%M")
    return f"{parsed.hour % 12 or 12}:{parsed.minute:02} {'a.m.' if parsed.hour < 12 else 'p.m.'}"


def replay(records):
    """Return one finding per record. Only snapshots establish artifact state."""
    calendar, = [r for r in records if r["kind"] == "calendar"]
    if len({r["id"] for r in records}) != len(records):
        raise ValueError("Evidence IDs must be unique")
    confirmed = clock(calendar["confirmed"])
    findings = []
    for record in records:
        kind = record["kind"]
        ids = [record["id"]]
        if kind == "claim":
            subject, verdict = "Chat", "Claim and intent recorded"
        elif kind == "calendar":
            subject, verdict = record["event"], f"Calendar confirms {confirmed}"
        elif kind == "acknowledgment":
            subject, verdict = "Chat", "Acknowledgment and plan recorded"
        elif kind == "snapshot":
            subject = record["artifact"]
            before, after = clock(record["before"]), clock(record["after"])
            if after == confirmed:
                verdict = "Already correct" if before == confirmed else "Correction observed"
            else:
                verdict = "Became incorrect" if before == confirmed else "Stale at last check"
            ids.insert(0, calendar["id"])
        else:
            raise ValueError(f"Unknown evidence kind: {kind}")
        findings.append((subject, verdict, ", ".join(ids)))
    return findings


def timeline(records):
    findings = replay(records)
    panels = []
    for index, (record, (subject, verdict, ids)) in enumerate(zip(records, findings)):
        kind = record["kind"]
        if kind == "snapshot":
            body = (f'<p>Before: {clock(record["before"])}<br>'
                    f'At last check: {clock(record["after"])}</p>')
        elif kind == "calendar":
            body = f'<p>{escape(subject)} · {clock(record["confirmed"])}</p>'
        else:
            body = '<blockquote>' + ''.join(
                f'<p><strong>{escape(who)}:</strong> {escape(message)}</p>'
                for who, message in record["messages"]
            ) + '</blockquote>'
        panels.append(
            f'    <details name="timeline"{" open" if index == 0 else ""}>\n'
            f'      <summary><time>{escape(record["at"])}</time> {escape(subject)} · {escape(verdict)}</summary>\n'
            f'      <div class="evidence"><p class="source-label">Evidence {escape(ids)}</p>{body}</div>\n'
            f'    </details>'
        )
    return '\n'.join(panels)


def render_page(page, records):
    start, end = '    <!-- replay:start -->', '    <!-- replay:end -->'
    before, block = page.split(start)
    _, after = block.split(end)
    return f"{before}{start}\n{timeline(records)}\n{end}{after}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", nargs="?", type=Path, default=FIXTURE)
    parser.add_argument("--write-page", action="store_true", help="update index.html with this replay")
    args = parser.parse_args()
    try:
        records = json.loads(args.fixture.read_text(encoding="utf-8"))
        for subject, verdict, ids in replay(records):
            print(f"[{ids}] {subject} — {verdict}")
        print("Delivery and readership are unknown.")
        if args.write_page:
            path = ROOT / "index.html"
            path.write_text(render_page(path.read_text(encoding="utf-8"), records), encoding="utf-8")
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"Cannot replay this fixture: {error}\n")


if __name__ == "__main__":
    main()
