"""Check the two onboarding records against the skill's Markdown templates."""

from datetime import date
from pathlib import Path
import re


ASSETS = Path(__file__).resolve().parents[1] / "assets"
PAPER = re.compile(r"### \[`([a-z][a-z0-9]*(?:-[a-z0-9]+)*)`\]\(<?literature/sources/[^)]+?\) — \S.*")
STATUS = re.compile(r"\[?(?:Unread|Oriented|Statement checked|Partial check|Proof checked)\b")


def sections(text, level):
    """Return preamble and (heading, body) pairs in order, preserving duplicates."""
    parts = re.split(r"^" + "#" * level + r" ([^\n]*)$", text, flags=re.M)
    return parts[0].strip(), [(h.strip(), b.strip()) for h, b in zip(parts[1::2], parts[2::2])]


def fields(template, body):
    expected = re.findall(r"^\*\*[^*\n]+:\*\*", template, re.M)
    actual = re.findall(r"^(\*\*[^*\n]+:\*\*)[ \t]*([^\n]*)", body, re.M)
    return [label for label, _ in actual] == expected and all(value.strip() for _, value in actual)


def map_row(line):
    cells = re.split(r"(?<!\\)\|", line)
    return len(cells) == 4 and not cells[0] and not cells[-1] and all(c.strip() for c in cells[1:3])


def summary(parts, expected):
    if [h for h, _ in parts] != [h for h, _ in expected]:
        yield "use the six headings in assets/SUMMARY.md in order"
        return
    for (heading, body), (_, sample) in zip(parts, expected):
        if not body:
            yield f"empty section: {heading}"
        elif sample.startswith("|"):
            header = sample.splitlines()[:2]
            rows = body.splitlines()
            if body != "No reports yet." and (
                    rows[:2] != header or len(rows) < 3 or
                    not all(map_row(row) for row in rows[2:])):
                yield "Research map: use the Topic | Start here table or 'No reports yet.'"
        elif not fields(sample, body):
            yield f"{heading}: fill the template fields in order"


def literature(parts, expected, names):
    if not parts or parts[0][0] != expected[0][0] or not fields(expected[0][1], parts[0][1]):
        yield "start with Scope and versions, with Scope and Versions fields in order"
        return
    empty = "No sources selected." in parts[0][1].splitlines()
    if (len(parts) == 1) != empty or (empty and names):
        yield "add topic headings and paper entries or 'No sources selected.'"
    seen = set()
    labels = re.findall(r"^- \*\*([^*]+):\*\*", expected[1][1], re.M)
    for topic, body in parts[1:]:
        intro, entries = sections(body, 3)
        if topic == "Repository collections" and intro and not entries:
            for line in intro.splitlines():
                if line.strip() and not re.fullmatch(r"- \[[^]]+\]\(<?literature/sources/[^)]+\).*", line):
                    yield "Repository collections: use - [Snapshot](literature/sources/path) — provenance"
            continue
        if not topic or intro or not entries:
            yield f"{topic}: follow each topic directly with paper headings"
        for heading, entry in entries:
            match = PAPER.fullmatch("### " + heading)
            if not match:
                yield f"expected ### [`keyword-name`](literature/sources/...) — Title; got {heading}"
                continue
            key = match[1]
            if key not in names:
                yield f"{key}: heading must contain a usable local keyword link"
            if key in seen:
                yield f"duplicate paper heading: {key}"
            seen.add(key)
            bullets = re.split(r"^- ", entry, flags=re.M)
            if bullets[0] or len(bullets) != len(labels) + 1 or any(
                    not part.startswith(f"**{label}:** ") or not part.split("** ", 1)[1].strip()
                    for label, part in zip(labels, bullets[1:])):
                yield f"{key}: use exactly three nonempty bullets: {', '.join(labels)}"
            elif not STATUS.match(bullets[-1].split("** ", 1)[1]):
                yield f"{key}: begin Evidence with a review status (see references/research-memory.md)"
    for key in sorted(names - seen):
        yield f"{key}: move the keyword link to its paper heading"


def record_issues(path, names):
    template = (ASSETS / path.name).read_text(encoding="utf-8")
    text = path.read_text(encoding="utf-8")
    if any(slot in text for slot in re.findall(r"{{.*?}}", template)):
        yield "replace template placeholders"
    header, parts = sections(text, 2)
    _, expected = sections(template, 2)
    is_summary = path.name == "SUMMARY.md"
    title = r"# \S[^\n]*" if is_summary else "# Literature"
    match = re.fullmatch(title + r"\n\n\*\*Updated:\*\* (\d{4}-\d\d-\d\d)", header)
    if not match or len(re.findall(r"^# ", text, re.M)) != 1:
        yield f"start with the title and **Updated:** YYYY-MM-DD as in assets/{path.name}"
    else:
        try:
            date.fromisoformat(match[1])
        except ValueError:
            yield "invalid Updated date"
    if is_summary:
        yield from summary(parts, expected)
    else:
        yield from literature(parts, expected, names)
