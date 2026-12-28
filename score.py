import json
from pathlib import Path


def find_mistakes(results: list[dict], answers: dict) -> tuple[int, list[str]]:
    """Compare every detail with the answer key. Returns the total checked and the misses."""
    checked, mistakes = 0, []
    for result in results:
        answer = answers[result["file"]]
        found = result["letter"] or {}
        for field, expected in answer["letter"].items():
            if field == "unclear_fields":
                continue  # judged by the route instead
            checked += 1
            if found.get(field) != expected:
                mistakes.append(
                    f"{result['file']} {field}: got {found.get(field)!r}, expected {expected!r}"
                )
        checked += 1
        if result["route"] != answer["route"]:
            mistakes.append(
                f"{result['file']} route: got {result['route']!r}, expected {answer['route']!r}"
            )
    return checked, mistakes


if __name__ == "__main__":
    saved = json.loads(Path("output/results.json").read_text(encoding="utf-8"))
    key = json.loads(Path("practice/answer_key.json").read_text(encoding="utf-8"))
    total, missed = find_mistakes(saved, key)
    print(f"{total - len(missed)} of {total} correct ({1 - len(missed) / total:.1%})")
    print("\n".join(missed))
