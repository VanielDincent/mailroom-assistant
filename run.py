import json
import sys
from datetime import date
from pathlib import Path

import anthropic

from models import Letter, WorkItem
from portal_worker import fetch_documents
from reader import read_letter
from report import write_report
from sorter import choose_route, group_by_login

TODAY = date(2027, 1, 4)  # pretend date that matches the practice letters
OUTPUT = Path("output")


def load_letters(practice: bool) -> list[WorkItem]:
    """Practice mode uses the answer key, so it is free and needs no Claude account."""
    if practice:
        answers = json.loads(Path("practice/answer_key.json").read_text(encoding="utf-8"))
        return [
            WorkItem(file=name, letter=Letter(**answer["letter"]))
            for name, answer in answers.items()
        ]

    client = anthropic.Anthropic()
    items = []
    for path in sorted(Path("letters").glob("*.jpg")):
        print("Reading", path.name)
        items.append(WorkItem(file=path.name, letter=read_letter(client, path)))
    return items


def main() -> None:
    portals = json.loads(Path("portals.json").read_text(encoding="utf-8"))
    OUTPUT.mkdir(exist_ok=True)

    items = load_letters(practice="--practice" in sys.argv)
    for item in items:
        item.route, item.reason = choose_route(item.letter, portals, TODAY)

    # Save what was read before the portal step, so score.py can check it.
    results = [item.model_dump(mode="json") for item in items]
    (OUTPUT / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    sign_ins = fetch_documents(group_by_login(items), portals, OUTPUT / "documents")
    write_report(items, sign_ins, OUTPUT / "report.html")
    print(f"Done. {len(items)} letters, {sign_ins} sign-ins. Open output/report.html")


if __name__ == "__main__":
    main()