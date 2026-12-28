from collections import defaultdict
from datetime import date, timedelta

from models import Letter, WorkItem

HEARING_WARNING = timedelta(days=5)


def choose_route(letter: Letter | None, portals: dict, today: date) -> tuple[str, str]:
    """Decide where a letter goes, and say why. The first rule that fits wins."""
    if letter is None:
        return "review", "Could not be read"
    if letter.unclear_fields:
        return "review", "Hard to read: " + ", ".join(letter.unclear_fields)
    if letter.due_date and letter.due_date < today:
        return "review", "Deadline has passed"
    if letter.response_method == "none":
        return "file", "No response needed"
    if letter.due_date is None:
        return "review", "Needs a response but has no deadline"

    portal = portals.get(letter.portal_address)
    if letter.response_method == "portal" and portal is None:
        return "review", "Unknown website, possible scam"
    if letter.letter_type == "hearing_notice" and letter.due_date - today <= HEARING_WARNING:
        return "review", "Hearing response due soon"
    if letter.response_method == "mail":
        return "mail", "Reply by post"
    if letter.client not in portal["logins"]:
        return "review", "No login saved for this client"
    if not letter.access_code:
        return "review", "No access code"
    return "portal", "Document is on " + portal["name"]


def by_deadline(items: list[WorkItem]) -> list[WorkItem]:
    """Soonest deadline first. Unreadable letters go to the top: they might be urgent."""

    def deadline(item: WorkItem) -> date:
        if item.letter is None:
            return date.min
        return item.letter.due_date or date.max

    return sorted(items, key=deadline)


def group_by_login(items: list[WorkItem]) -> dict[tuple[str, str], list[WorkItem]]:
    """Put letters that share a portal and a client together, so we sign in once."""
    groups = defaultdict(list)
    for item in items:
        if item.route == "portal":
            groups[(item.letter.portal_address, item.letter.client)].append(item)
    return dict(groups)