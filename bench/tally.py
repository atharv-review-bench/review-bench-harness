"""Add up the grades into a reviewer-by-case table, after every grade is final.

    python3 bench/tally.py

Reads results/grades.json, results/blind/key.json and the saved attempts, and writes
results/tally.md. It reveals who wrote each review, so run it only after grading.
"""

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
ROUNDS = {"code": ("Code only", ["01", "02", "03", "04", "05", "06", "07", "08"]),
          "snapshot": ("With snapshot", ["04", "05", "06"])}
BUGGY = {"01", "02", "03", "04", "05", "06"}
SHORT = {"caught": "caught", "missed": "missed", "clean": "clean", "false alarm": "false alarm"}


def load():
    grades = json.loads((RESULTS / "grades.json").read_text())
    key = json.loads((RESULTS / "blind/key.json").read_text())
    reviewers = json.loads((ROOT / "bench/reviewers.json").read_text())
    cells, attempts = {}, []
    for path in sorted((RESULTS / "raw").glob("*/attempt.json")):
        attempt = json.loads(path.read_text())
        if attempt["round"] != "test":
            attempts.append(attempt)
    by_attempt = {attempt_id: blind_id for blind_id, attempt_id in key.items()}
    for attempt in attempts:
        slot = (attempt["reviewer"], attempt["round"], attempt["case"])
        blind_id = by_attempt.get(attempt["id"])
        if blind_id in grades:
            cells[slot] = {"result": grades[blind_id]["result"], "blind": blind_id,
                           "claims": grades[blind_id]["claims"], "attempt": attempt}
        elif slot not in cells:
            cells[slot] = {"result": attempt["state"], "blind": None, "claims": [], "attempt": attempt}
    return reviewers, cells, attempts


def rate(count, total):
    return f"{count} of {total}" + (f" ({count / total:.0%})" if total else "")


def main():
    reviewers, cells, attempts = load()
    names = {slug: config["name"] for slug, config in reviewers.items()}
    lines = ["# Results", "",
             "Made by `bench/tally.py` from `results/grades.json`. Every cell links the name-free copy "
             "that was graded; `results/blind/key.json` maps it to the saved attempt in `results/raw/`.", ""]

    for round_name, (title, cases) in ROUNDS.items():
        lines += [f"## {title}", "", "| Reviewer | " + " | ".join(cases) + " |",
                  "| --- | " + " | ".join("---" for _ in cases) + " |"]
        for slug in reviewers:
            row = []
            for case in cases:
                cell = cells.get((slug, round_name, case))
                if not cell:
                    row.append("not attempted")
                elif cell["blind"]:
                    # The rules mark a graded incomplete review as incomplete.
                    label = SHORT.get(cell["result"], cell["result"])
                    if cell["attempt"]["state"] != "completed":
                        label += f" ({cell['attempt']['state']})"
                    row.append(f"[{label}](blind/{cell['blind']}.md)")
                else:
                    row.append(cell["result"])
            lines.append(f"| {names[slug]} | " + " | ".join(row) + " |")
        lines.append("")

    # Totals, compared only on cases that every reviewer completed in that round.
    lines += ["## Totals", "",
              "Each total counts only the cases that every reviewer completed in that round.", "",
              "| Reviewer | Cases 01–03 caught | Cases 04–06 caught, code only | Cases 04–06 caught, with snapshot "
              "| Cases 07–08 clean | Unsupported warnings | Valid unanticipated findings |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    shared = {}
    for round_name, (_, cases) in ROUNDS.items():
        shared[round_name] = [case for case in cases
                              if all(cells.get((slug, round_name, case), {}).get("blind")
                                     and cells[(slug, round_name, case)]["attempt"]["state"] == "completed"
                                     for slug in reviewers)]

    def count(slug, round_name, cases, wanted):
        done = [case for case in cases if case in shared[round_name]]
        hits = sum(cells[(slug, round_name, case)]["result"] == wanted for case in done)
        return rate(hits, len(done))

    for slug in reviewers:
        claims = [claim for (who, _, _), cell in cells.items() if who == slug for claim in cell["claims"]]
        labels = Counter(claim["label"] for claim in claims)
        lines.append(
            f"| {names[slug]} | {count(slug, 'code', ['01', '02', '03'], 'caught')} "
            f"| {count(slug, 'code', ['04', '05', '06'], 'caught')} "
            f"| {count(slug, 'snapshot', ['04', '05', '06'], 'caught')} "
            f"| {count(slug, 'code', ['07', '08'], 'clean')} "
            f"| {labels['unsupported warning']} | {labels['valid unanticipated finding']} |")
    lines.append("")

    # Every claim label, so the totals can be traced back.
    lines += ["## Claim labels", "", "| Reviewer | " + " | ".join(
        ["Correct finding", "Duplicate", "Unsupported warning", "Valid unanticipated finding",
         "Minor true comment", "Judgment calls"]) + " |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for slug in reviewers:
        claims = [claim for (who, _, _), cell in cells.items() if who == slug for claim in cell["claims"]]
        labels = Counter(claim["label"] for claim in claims)
        judged = sum(claim["judgment_call"] for claim in claims)
        lines.append(f"| {names[slug]} | {labels['correct finding']} | {labels['duplicate']} "
                     f"| {labels['unsupported warning']} | {labels['valid unanticipated finding']} "
                     f"| {labels['minor true comment']} | {judged} |")
    lines.append("")

    # What ran, so readers can see the denominators.
    lines += ["## Attempts", "", "| Reviewer | Round | Attempts | Completed | Retries | Plan | Model |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for slug, config in reviewers.items():
        for round_name, (title, _) in ROUNDS.items():
            mine = [a for a in attempts if a["reviewer"] == slug and a["round"] == round_name]
            if mine:
                done = sum(a["state"] == "completed" for a in mine)
                retries = sum(a["number"] > 1 for a in mine)
                lines.append(f"| {config['name']} | {title} | {len(mine)} | {done} | {retries} "
                             f"| {config['plan']} | {config['model']} |")
    lines.append("")
    distinct_cases = {case for (_, _, case) in cells}
    lines += [f"{len(reviewers)} distinct reviewers, {len(distinct_cases)} distinct cases, "
              f"{sum(1 for c in cells.values() if c['blind'])} graded reviewer–case–round observations, 0 repeats.", ""]
    (RESULTS / "tally.md").write_text("\n".join(lines))
    print((RESULTS / "tally.md").read_text())


if __name__ == "__main__":
    main()
