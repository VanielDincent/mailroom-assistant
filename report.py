from html import escape
from pathlib import Path

from models import WorkItem
from sorter import by_deadline

SECTIONS = {
    "review": "Needs a person",
    "portal": "Fetched from a portal",
    "mail": "Reply by post",
    "file": "File away",
}

STYLE = """
body { font: 16px system-ui; max-width: 1000px; margin: 40px auto; padding: 0 16px; color: #1c2733 }
table { width: 100%; border-collapse: collapse; margin-bottom: 32px }
th, td { text-align: left; padding: 8px; border-bottom: 1px solid #d5dbe1 }
"""


def write_report(items: list[WorkItem], sign_ins: int, path: Path) -> None:
    fetched = sum(1 for item in items if item.document)
    parts = [
        f"<!doctype html><meta charset='utf-8'><title>Mailroom</title><style>{STYLE}</style>",
        "<h1>Today's mail</h1>",
        f"<p>{len(items)} letters. {fetched} documents fetched with {sign_ins} sign-ins.</p>",
    ]
    for route, heading in SECTIONS.items():
        rows = [item for item in by_deadline(items) if item.route == route]
        parts.append(f"<h2>{heading} ({len(rows)})</h2><table>")
        parts.append("<tr><th>Due<th>Client<th>Employee<th>Why<th>Files</tr>")
        parts.extend(make_row(item) for item in rows)
        parts.append("</table>")
    path.write_text("\n".join(parts), encoding="utf-8")


def make_row(item: WorkItem) -> str:
    letter = item.letter
    due = str(letter.due_date or "") if letter else ""
    client = letter.client if letter else ""
    employee = (letter.employee or "") if letter else ""
    files = f"<a href='../letters/{item.file}'>letter</a>"
    if item.document:
        files += f" <a href='documents/{item.document}'>document</a>"
    cells = [due, client, employee, item.reason]
    return "<tr>" + "".join(f"<td>{escape(cell)}" for cell in cells) + f"<td>{files}</tr>"