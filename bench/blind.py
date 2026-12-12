"""Make copies of the saved reviews with the reviewer's name removed, for grading.

    python3 bench/blind.py

Writes results/blind/<id>.md for every attempt that can be graded, a list of them in
results/blind/README.md, and results/blind/key.json, which says who wrote each one.
Graders must not open key.json until every grade is final. Running it again keeps
the IDs that already exist and only adds new attempts.
"""

import html
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results/raw"
BLIND = ROOT / "results/blind"
ROUND_NAMES = {"code": "code only", "snapshot": "with snapshot"}

# Tool names and product words, replaced with "the reviewer".
NAMES = re.compile(r"@?\b(prooflinedev|proofline|coderabbitai|coderabbit|code rabbit|change stack|greptile-apps|greptileai|greptile|qodo-code-review|qodo|sourcery-ai|sourcery)\b(\[bot\])?", re.I)
# Collapsed sections that hold tool controls or metadata, not claims about the change.
DROPPED_SECTIONS = re.compile(
    r"prompt to fix|prompt for|agent prompt|review info|run configuration|commits|files selected|files ignored|"
    r"finishing touches|generate unit tests|merge risk|architecture risk|review details|"
    r"tips|chat|additional context used|learnings|pre-merge checks", re.I)
# Lines that only count findings or label the change, not claims about it.
COUNTS = re.compile(r"actionable comments? (inline|posted)|has \d+ new findings? to review|^\W*change:\W", re.I)
SEVERITY = r"(critical|major|minor|trivial|serious|warning|caution|info|nitpick|low|medium|high)"


def drop_sections(text):
    """Remove the <details> blocks named in DROPPED_SECTIONS, and unwrap the others."""
    pattern = re.compile(r"<details[^>]*>|</details>", re.I)
    while True:
        # Find an innermost block: an opening tag with no other opening tag before its close.
        stack, innermost = [], None
        for tag in pattern.finditer(text):
            if tag.group().lower().startswith("<details"):
                stack.append(tag)
            elif stack:
                innermost = (stack.pop(), tag)
                break
        if not innermost:
            return text
        start, end = innermost
        block = text[start.end():end.start()]
        summary = re.search(r"<summary>(.*?)</summary>", block, re.S | re.I)
        title = re.sub(r"<[^>]+>", "", summary.group(1)) if summary else ""
        if DROPPED_SECTIONS.search(title):
            kept = ""
        else:
            body = block[summary.end():] if summary else block
            kept = f"\n**{title.strip()}**\n{body}\n" if title.strip() else body
        text = text[:start.start()] + kept + text[end.end():]


def clean(text):
    """Turn a comment into plain text with no reviewer name, styling or links."""
    text = re.sub(r"<!--.*?-->", "", text or "", flags=re.S)
    text = drop_sections(text)
    text = re.sub(r"<(picture|sub)[^>]*>.*?</\1>", "", text, flags=re.S | re.I)
    text = re.sub(r"<img[^>]*>", "", text, flags=re.I)
    text = re.sub(r"</?(strong|b)>", "**", text, flags=re.I)
    text = re.sub(r"<br\s*/?>", " ", text, flags=re.I)  # inside table cells, a new line breaks the table
    # Only real HTML tags: a looser pattern also ate code such as `scheduled_at < ?` up to the next ">".
    text = re.sub(r"</?[a-zA-Z][a-zA-Z0-9-]*(\s[^<>]*)?/?>", "", text)
    text = re.sub(r"\[([^\]]*)\]\((https?://[^)]*)\)", lambda m: "" if NAMES.search(m[1]) or "view" in m[1].lower() else m[1], text)
    text = re.sub(r"https?://\S+", "", text)
    lines = []
    for line in html.unescape(text).splitlines():
        if re.match(r"\s*- \[[ x]\]", line) or COUNTS.search(line):
            continue  # buttons drawn as checkboxes, and lines that only count findings
        line = re.sub(rf"^\W*{SEVERITY}\b\W*·\s*", "", line, flags=re.I)  # severity labels
        if re.fullmatch(r"\s*(\*\*[^*]+\*\*\s*·?\s*)+", line) and "·" in line:
            continue  # a row of category tags
        lines.append(NAMES.sub("the reviewer", line).rstrip())
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    return "" if re.fullmatch(r"[-\s]*", text) else text


def write_copy(blind_id, attempt, raw):
    """Write one review: the summary comments first, then the comments on lines."""
    login = f"{json.loads((ROOT / 'bench/reviewers.json').read_text())[attempt['reviewer']]['app']}[bot]"
    graded = {(item["kind"], item["id"]) for item in attempt["items"]}
    edited = {(item["kind"], item["id"]) for item in attempt["items"] if item["edited_after_window"]}
    # GitHub returns a comment's current text. If it changed after the window, the saved text is
    # not what the reviewer posted in time, so withhold it and send the grader to the history.
    late = (f"_This comment was edited after the window ended. Its saved text is withheld: grade the "
            f"version in the comment's edit history as it read at {attempt['window_ends_at']}, "
            f"or record that it could not be recovered._")
    parts = [
        f"# Review {blind_id}",
        f"Case {attempt['case']}, {ROUND_NAMES[attempt['round']]}. "
        f"Answer key: `answer-key/case-{attempt['case']}.md`",
    ]
    if attempt["state"] != "completed":
        parts.append(f"The reviewer marked this review as {attempt['state']}.")
    for kind in ("reviews", "issue_comments"):
        for item in raw[kind]:
            if (kind, item["id"]) in graded and (text := late if (kind, item["id"]) in edited else clean(item["body"])):
                parts += ["## Comment on the pull request", text]
    for item in sorted(raw["review_comments"], key=lambda c: (c["path"], c.get("line") or 0)):
        if ("review_comments", item["id"]) in graded and item["user"]["login"] == login:
            where = f"`{item['path']}` line {item.get('line') or item.get('original_line')}"
            text = late if ("review_comments", item["id"]) in edited else clean(item["body"])
            parts += [f"## Comment on {where}", text]
    if len(parts) == 2:
        parts.append("The reviewer posted nothing about the change.")
    (BLIND / f"{blind_id}.md").write_text("\n\n".join(parts) + "\n")


def main():
    BLIND.mkdir(parents=True, exist_ok=True)
    key_path = BLIND / "key.json"
    key = json.loads(key_path.read_text()) if key_path.exists() else {}
    taken = set(key.values())
    # The first attempt that can be graded, for each reviewer, case and round.
    chosen = {}
    for path in sorted(RAW.glob("*/attempt.json")):
        attempt = json.loads(path.read_text())
        slot = (attempt["reviewer"], attempt["case"], attempt["round"])
        if attempt["round"] != "test" and attempt.get("gradable") and slot not in chosen:
            chosen[slot] = attempt
    for attempt in chosen.values():
        if attempt["id"] not in taken:
            key[f"R-{secrets.token_hex(3)}"] = attempt["id"]
    for blind_id, attempt_id in key.items():
        folder = RAW / attempt_id
        write_copy(blind_id, json.loads((folder / "attempt.json").read_text()),
                   json.loads((folder / "raw.json").read_text()))
    key_path.write_text(json.dumps(key, indent=2) + "\n")

    # Grade one case at a time. Inside a case, sort by the random IDs: unlike a seeded shuffle,
    # nobody can rebuild that order from the order the reviewers were added.
    by_case = {}
    for blind_id, attempt_id in key.items():
        attempt = json.loads((RAW / attempt_id / "attempt.json").read_text())
        by_case.setdefault((attempt["case"], attempt["round"]), []).append(blind_id)
    rows = ["# Reviews to grade", "",
            "Grade them in this order. Do not open `key.json` until every grade is final.", "",
            "| Case | Round | Reviews |", "| --- | --- | --- |"]
    for (case, round_name), ids in sorted(by_case.items(), key=lambda item: (item[0][1] != "code", item[0][0])):
        rows.append(f"| {case} | {ROUND_NAMES[round_name]} | " + ", ".join(f"[{i}]({i}.md)" for i in sorted(ids)) + " |")
    (BLIND / "README.md").write_text("\n".join(rows) + "\n")
    print(f"{len(key)} reviews in {BLIND.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
