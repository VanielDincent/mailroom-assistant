"""Makes the 30 fake scanned letters and the answer key.

Every agency, employer, person and web address here is invented.
Run it again only if you change something: uv run python practice/make_letters.py
"""

import json
import random
from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).parent.parent
LETTERS = ROOT / "letters"
PRACTICE = ROOT / "practice"

AGENCIES = {
    "northstate-claims.example": "North State Department of Labor",
    "lakeland-ui.example": "Lakeland Employment Commission",
    "pineridge-portal.example": "Pine Ridge Workforce Agency",
}
CLIENTS = ["Harbor Foods Inc.", "Summit Retail Group", "Bluebird Logistics"]
PEOPLE = [
    "Dana Whitlock", "Marcus Oyelaran", "Priya Raman", "Tom Becker", "Lucia Fuentes",
    "Aaron Holt", "Mei Tanaka", "Joanna Pike", "Samir Haddad", "Colleen Burke",
    "Derek Vaughn", "Nadia Petrov", "Luis Cabrera", "Hannah Stowe", "Omar Siddiqui",
    "Grace Lindqvist", "Peter Nowak", "Tasha Greene", "Ivan Morales", "Beth Carmichael",
    "Kofi Mensah", "Rachel Dunn", "Victor Lam", "Amy Sorensen", "Jamal Porter",
]  # fmt: skip
SUBJECTS = {
    "claim_notice": "NOTICE OF UNEMPLOYMENT CLAIM FILED",
    "hearing_notice": "NOTICE OF TELEPHONE HEARING",
    "decision": "NOTICE OF DETERMINATION",
    "tax_notice": "NOTICE OF CONTRIBUTION RATE",
    "information": "INFORMATION FOR EMPLOYERS",
}
BODIES = {
    "claim_notice": "{person} has filed a claim for unemployment benefits and named your "
    "business as a recent employer. We need your statement of the reason for separation.",
    "hearing_notice": "An appeal has been filed about the claim of {person}. A telephone "
    "hearing will be held. You must confirm who will take part and provide your documents.",
    "decision": "A decision has been made on the claim of {person}. If you disagree, you have "
    "the right to appeal.",
    "tax_notice": "Your unemployment contribution rate for 2027 has been calculated. If you "
    "believe the rate is wrong, you may ask for a review.",
    "information": "Our offices will be closed on January 18, 2027. Online services will stay "
    "available. This letter is for your information only and no response is needed.",
}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["arial.ttf", "DejaVuSans.ttf"]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def long_date(day: date) -> str:
    return f"{day:%B} {day.day}, {day.year}"


def build_specs() -> list[dict]:
    """Decide what each letter says. The fixed seed gives the same letters every time."""
    rng = random.Random(7)
    people = iter(PEOPLE)
    hosts = list(AGENCIES)
    specs = []

    def add(kind: str, method: str, route: str, trick: str = "") -> None:
        host = rng.choice(hosts)
        mailed = date(2026, 12, 26) + timedelta(days=rng.randint(0, 5))
        days = rng.choice([10, 14, 20])
        specs.append(
            {
                "kind": kind,
                "method": method,
                "route": route,
                "trick": trick,
                "agency": AGENCIES[host],
                "host": host if method == "portal" else None,
                "client": rng.choice(CLIENTS),
                "person": None if kind in ("tax_notice", "information") else next(people),
                "reference": f"{rng.choice('ABCDEFGH')}{rng.randint(1000000, 9999999)}",
                "code": f"{rng.randint(1000, 9999)}-{rng.randint(1000, 9999)}",
                "mailed": mailed,
                "days": days,
                "due": None if method == "none" else mailed + timedelta(days=days),
                "relative": rng.random() < 0.35,
            }
        )

    for kind, count in (("claim_notice", 12), ("hearing_notice", 4), ("decision", 3)):
        for _ in range(count):
            add(kind, "portal", "portal")
    for kind, count in (("claim_notice", 2), ("decision", 1), ("tax_notice", 2)):
        for _ in range(count):
            add(kind, "mail", "mail")
    for _ in range(3):
        add("information", "none", "file")
    add("claim_notice", "portal", "review", trick="lookalike")
    add("claim_notice", "portal", "review", trick="smudged")
    add("claim_notice", "portal", "review", trick="late")

    specs[-3].update(host="northstate-claims-login.example", agency=AGENCIES[hosts[0]])
    late_day = date(2026, 12, 15)
    specs[-1].update(mailed=late_day, days=14, due=late_day + timedelta(days=14), relative=False)
    for spec in specs:  # a hearing due within 5 days of the pretend date goes to a person
        if spec["kind"] == "hearing_notice" and spec["due"] <= date(2027, 1, 4) + timedelta(days=5):
            spec["route"] = "review"
    rng.shuffle(specs)
    return specs


def draw_letter(spec: dict, seed: int) -> Image.Image:
    rng = random.Random(seed)
    page = Image.new("L", (1000, 1300), 250)
    draw = ImageDraw.Draw(page)
    y = 80

    def write(text: str, size: int = 22, bold: bool = False, gap: int = 14) -> None:
        nonlocal y
        used, line = font(size, bold), ""
        for word in text.split():
            if draw.textlength(f"{line} {word}".strip(), font=used) > 820:
                draw.text((90, y), line, font=used, fill=25)
                y += size + 9
                line = word
            else:
                line = f"{line} {word}".strip()
        draw.text((90, y), line, font=used, fill=25)
        y += size + gap

    write(spec["agency"], 32, bold=True, gap=6)
    draw.line((90, y + 6, 910, y + 6), fill=90, width=3)
    y += 40
    write(f"Date mailed: {long_date(spec['mailed'])}")
    write(f"Employer: {spec['client']}")
    if spec["person"]:
        write(f"Claimant: {spec['person']}")
    write(f"Reference number: {spec['reference']}", gap=36)
    write(SUBJECTS[spec["kind"]], 26, bold=True, gap=26)
    write(BODIES[spec["kind"]].format(person=spec["person"]), gap=28)

    if spec["due"]:
        if spec["relative"]:
            write(f"Your response is due within {spec['days']} days of the date mailed.", gap=28)
        else:
            write(f"Your response must be received by {long_date(spec['due'])}.", bold=True, gap=28)
    if spec["method"] == "mail":
        write("Complete the enclosed form and return it by mail to the address below.", gap=28)
        write("PO Box 4410, Claims Processing Unit")
    if spec["method"] == "portal":
        write("The full document is not enclosed. To view it, sign in to your employer account at:")
        write(spec["host"], 26, bold=True, gap=20)
        code_y = y
        write(f"Access code: {spec['code']}", 26, bold=True)
        if spec["trick"] == "smudged":
            draw.ellipse((285, code_y - 12, 455, code_y + 46), fill=70)

    page = page.rotate(rng.uniform(-1.2, 1.2), fillcolor=235, resample=Image.Resampling.BICUBIC)
    noise = Image.effect_noise(page.size, 18)
    return Image.blend(page, noise, 0.08).filter(ImageFilter.GaussianBlur(0.5))


def main() -> None:
    LETTERS.mkdir(exist_ok=True)
    answers, documents = {}, {}
    for number, spec in enumerate(build_specs(), start=1):
        name = f"letter-{number:02d}.jpg"
        draw_letter(spec, number).save(LETTERS / name, quality=72)
        smudged = spec["trick"] == "smudged"
        portal = spec["method"] == "portal"
        answers[name] = {
            "letter": {
                "sender": spec["agency"],
                "letter_type": spec["kind"],
                "client": spec["client"],
                "employee": spec["person"],
                "reference_number": spec["reference"],
                "due_date": spec["due"].isoformat() if spec["due"] else None,
                "response_method": spec["method"],
                "portal_address": spec["host"],
                "access_code": spec["code"] if portal and not smudged else None,
                "unclear_fields": ["access_code"] if smudged else [],
            },
            "route": spec["route"],
        }
        if portal and spec["host"] in AGENCIES:
            documents[spec["code"]] = {
                "host": spec["host"],
                "client": spec["client"],
                "text": f"{spec['agency']}\n{SUBJECTS[spec['kind']]}\n\n"
                f"Employer: {spec['client']}\nClaimant: {spec['person']}\n"
                f"Reference: {spec['reference']}\nResponse due: {spec['due']}\n",
            }
    (PRACTICE / "answer_key.json").write_text(json.dumps(answers, indent=2), encoding="utf-8")
    (PRACTICE / "portal_documents.json").write_text(
        json.dumps(documents, indent=2), encoding="utf-8"
    )
    print(f"Made {len(answers)} letters.")


if __name__ == "__main__":
    main()
