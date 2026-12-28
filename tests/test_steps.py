"""Checks for each part of the project. Run one part with, for example:

uv run pytest -k step1
"""

import json
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]

TODAY = date(2027, 1, 4)
PORTALS = json.loads((ROOT / "portals.json").read_text(encoding="utf-8"))
ANSWERS = json.loads((ROOT / "practice" / "answer_key.json").read_text(encoding="utf-8"))


def all_items():
    from models import Letter, WorkItem
    from sorter import choose_route

    items = [WorkItem(file=name, letter=Letter(**a["letter"])) for name, a in ANSWERS.items()]
    for item in items:
        item.route, item.reason = choose_route(item.letter, PORTALS, TODAY)
    return items


def test_step1_letter_form_accepts_every_answer():
    from models import Letter, WorkItem

    for name, answer in ANSWERS.items():
        letter = Letter(**answer["letter"])
        assert WorkItem(file=name, letter=letter).route == "review", "new items start in review"
    assert isinstance(Letter(**ANSWERS["letter-01.jpg"]["letter"]).due_date, date)


def test_step2_reader_sends_the_image_and_handles_bad_replies():
    from models import Letter
    from reader import read_letter

    expected = Letter(**ANSWERS["letter-01.jpg"]["letter"])
    sent = {}

    def fake_client(stop_reason="end_turn", error=None):
        def parse(**request):
            sent.update(request)
            if error:
                raise error
            return SimpleNamespace(stop_reason=stop_reason, parsed_output=expected)

        return SimpleNamespace(messages=SimpleNamespace(parse=parse))

    path = ROOT / "letters" / "letter-01.jpg"
    assert read_letter(fake_client(), path) == expected
    assert sent["output_format"] is Letter
    assert sent["messages"][0]["content"][0]["source"]["media_type"] == "image/jpeg"
    assert read_letter(fake_client(stop_reason="max_tokens"), path) is None
    assert read_letter(fake_client(error=ValueError("bad reply")), path) is None


def test_step3_every_letter_gets_the_right_route():
    wrong = [
        f"{item.file}: got {item.route}, expected {ANSWERS[item.file]['route']}"
        for item in all_items()
        if item.route != ANSWERS[item.file]["route"]
    ]
    assert not wrong, "\n".join(wrong)


def test_step3_unreadable_letters_go_to_review():
    from sorter import choose_route

    assert choose_route(None, PORTALS, TODAY)[0] == "review"


def test_step3_sorting_and_grouping():
    from models import WorkItem
    from sorter import by_deadline, group_by_login

    items = all_items()
    dates = [item.letter.due_date for item in by_deadline(items) if item.letter.due_date]
    assert dates == sorted(dates)
    assert by_deadline(items)[-1].letter.due_date is None
    unreadable = WorkItem(file="unreadable.jpg", letter=None)
    assert by_deadline([*items, unreadable])[0] is unreadable
    groups = group_by_login(items)
    assert len(groups) == 8
    assert sum(len(group) for group in groups.values()) == 18


def test_step3_urgent_hearings_go_to_a_person():
    from models import Letter
    from sorter import choose_route

    letter = Letter(**ANSWERS["letter-06.jpg"]["letter"])
    letter.due_date = date(2027, 1, 9)  # 5 days left
    assert choose_route(letter, PORTALS, TODAY) == ("review", "Hearing response due soon")
    letter.portal_address = "unknown-site.example"
    assert choose_route(letter, PORTALS, TODAY) == ("review", "Unknown website, possible scam")
    letter.portal_address = ANSWERS["letter-06.jpg"]["letter"]["portal_address"]
    letter.due_date = date(2027, 1, 10)  # 6 days left
    assert choose_route(letter, PORTALS, TODAY)[0] == "portal"


def test_step4_portal_worker_downloads_everything(tmp_path):
    import fake_portals
    from portal_worker import fetch_documents
    from sorter import group_by_login

    items = all_items()
    portal_items = [item for item in items if item.route == "portal"]
    portal_items[0].letter.access_code = "0000-0000"  # a code the portal does not know
    servers = fake_portals.start()
    try:
        assert fetch_documents(group_by_login(items), PORTALS, tmp_path, show=False) == 8
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
    assert portal_items[0].route == "review"
    for item in portal_items[1:]:
        text = (tmp_path / item.document).read_text(encoding="utf-8")
        assert item.letter.reference_number in text


def test_step5_report_lists_every_letter(tmp_path):
    from report import write_report

    items = all_items()
    items[0].letter.client = "<b>Not bold</b>"
    items[1].letter = None
    write_report(items, 8, tmp_path / "report.html")
    page = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert all(item.file in page for item in items)
    assert "<b>Not bold</b>" not in page, "text from letters must be escaped"


def test_step6_practice_mode_loads_every_letter():
    from run import load_letters

    assert len(load_letters(practice=True)) == 30


def test_step7_score_finds_a_planted_mistake():
    from score import find_mistakes

    results = [item.model_dump(mode="json") for item in all_items()]
    checked, mistakes = find_mistakes(results, ANSWERS)
    assert checked == 300 and mistakes == []
    results[0]["letter"]["client"] = "Wrong Company"
    results[1]["letter"] = None
    assert len(find_mistakes(results, ANSWERS)[1]) > 1
