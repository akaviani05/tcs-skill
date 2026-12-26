"""Views over an index. Every excerpt has a way back to its source and a way to continue."""

from bisect import bisect_right
from collections import defaultdict
from difflib import get_close_matches
from fnmatch import fnmatchcase
from itertools import groupby
import re
import shlex
import sys
import unicodedata

from sources import (SOURCE_ERRORS, MultipleMasters, companion, discovery_base, load,
                     register_links, resolve)
from structure import ALIASES, compact, enclosing, group, header, line_starts, normalize


def continuation(option, value):
    """Keep the original selectors, flags and shell quoting when resuming."""
    argv = ["tcs", *sys.argv[1:]]
    end = argv.index("--") if "--" in argv else len(argv)
    for i, arg in enumerate(argv[:end]):
        if arg == option or arg.startswith(option + "="):
            argv[i:i+(2 if arg == option else 1)] = [option, str(value)]
            return shlex.join(argv)
    argv[end:end] = [option, str(value)]
    return shlex.join(argv)


def show(rows, args, render=None):
    start, stop = args.skip, args.skip + args.limit
    page = rows[start:stop]
    if start and not page:
        print(f"Only {len(rows)} rows. Restart: {continuation('--skip', 0)}")
        return
    print((render(page) if render and page else "\n".join(page)) or "(no rows)")
    if stop < len(rows):
        print(f"… {len(rows)-stop} more: {continuation('--skip', stop)}")


def source_rows(rows):
    """Group consecutive rows only: preserve include order and pagination."""
    output = []
    for source, group in groupby(rows, key=lambda row: row[0]):
        if output:
            output.append("")
        if source:
            output.append(source)
        items = list(group)
        number_width = max(len(row[1]) for row in items)
        id_width = max(len(row[2]) for row in items)
        for _, number, badge, text, marker in items:
            prefix = f"{marker} {number:>{number_width}}"
            if id_width:
                prefix += f"  {badge:<{id_width}}"
            output.append(f"{prefix}  {text}" if text else prefix.rstrip())
    return "\n".join(output)


def locator(doc, line, full=False):
    source, number = doc["loc"][line-1]
    if source.startswith("p.") and doc["mode"] != "tex":
        return source, f"@{line}"
    return source, f"{number} @{line}" if full else str(number)


def source_row(source, number, badge, text, marker=" "):
    if number.startswith("@"):
        # A PDF page can have just one match. Keep the page in the line column.
        source, number = "", f"{source} {number}"
    return source, number, badge, text, marker


def route(args, action, *items, key=None, pdf=None):
    """Runnable follow-up in the same source view, unless switching explicitly."""
    command = ["tcs", action, key or args.doc, *items]
    use_pdf = args.pdf if pdf is None else pdf
    if use_pdf:
        command.append("--pdf")
    elif args.main:
        command.extend(["--main", args.main])
    return shlex.join(command)


def coverage(key, args, pdf=False):
    return route(args, "files", key=key, pdf=args.pdf or pdf)


def source_error(key, path, args, error):
    if args.main:
        return f"{error}; inspect masters: {shlex.join(['tcs', 'files', key])}"
    if isinstance(error, MultipleMasters):
        return f"{error}; {coverage(key, args)}"
    root = discovery_base()
    if path.is_relative_to(root) and str(path.relative_to(root)) in register_links(root)[1]:
        if str(error).startswith("no TeX master"):
            return "provenance collection without a TeX master; choose a paper from tcs list"
        return f"provenance collection ({error}); choose a paper from tcs list"
    return str(error)


def status(doc, key, args):
    details = []
    inventory = args.action in ("files", "index")
    extra = 0
    if doc["mode"] == "tex":
        extra = sum(k.lower().endswith((".tex", ".ltx")) and k not in doc["used"] for k in doc["files"])
        count = len(doc["used"])
        if inventory:
            details.append(f"{count} input" + ("s" if count != 1 else ""))
        if extra:
            details.append(f"{extra} other TeX files")
    else:
        pages = {name for name, _ in doc["loc"] if name.startswith("p.")}
        if pages:
            details.append(f"{len(pages)} page" + ("s" if len(pages) != 1 else ""))
        if not inventory:
            details.append("inferred boundaries")
    if doc["notes"]:
        n = len(doc["notes"])
        detail = f": {doc['notes'][0]}" if doc["mode"] == "text" and args.action != "files" else ""
        details.append(f"{n} notice{'s' if n != 1 else ''}" + detail)
    if args.action != "files" and (args.action != "index" or args.doc) and (doc["notes"] or extra):
        details.append(coverage(key, args, doc["mode"] == "pdf"))
    if inventory or doc["mode"] != "tex" or args.main:
        details.insert(0, doc["entry"])
    return " · ".join(details)


def files(doc, args):
    notes = ["! " + n for n in doc["notes"]]
    if doc["mode"] != "tex":
        if notes:
            show(notes, args)
        if any(name.startswith("p.") for name, _ in doc["loc"]):
            print("Read a page: " + route(args, "read", "page:first"))
        else:
            print("Read lines: " + route(args, "read", "@1"))
        return
    rows = []
    if not args.skip and (notes or len(doc["files"]) > len(doc["used"])):
        for notice in notes[:3]:
            print(notice)
        if len(notes) > 3:
            print(f"{len(notes)-3} more notices after the file list")
        cmd = ["tcs", "grep", "--files", "-i", "PATTERN", args.doc]
        if args.main:
            cmd.extend(["--main", args.main])
        print("Raw inputs: " + shlex.join(cmd))
    for k in (*doc["used"], *sorted(set(doc["files"]) - set(doc["used"]))):
        count = doc["used"].get(k, 0)
        name = "entry" if k == doc["entry"] else "outside" if not count else f"×{count}" if count > 1 else ""
        rows.append(f"{name:7} {len(doc['files'][k].splitlines()):>5}  {k}")
    if args.skip < len(rows):
        print("        Lines  File")
    show(rows + notes[3:], args)


def location(doc, starts, pos):
    line = bisect_right(starts, pos)
    name, n = doc["loc"][line-1]
    return f"@{line} {name}:{n}"


def block_title(doc, b, full=False):
    """Prefer author titles. A descriptive label often beats repeated setup prose."""
    labels = b.get("labels", [])
    if b["kind"] == "proof" and b.get("for") and not full:
        return "Proof → " + ", ".join(f"{key} ({reason})" for key, reason in b["for"].items())
    if not full and not b.get("title") and labels and re.search(r"[-_][a-zA-Z]{2,}", labels[0]):
        return labels[0]
    title = header(doc["text"], b)
    if not full and title.startswith(r"\texorpdfstring"):
        tex, end = group(title, len(r"\texorpdfstring"))
        _, stop = group(title, end)
        if tex and stop > end:
            title = tex + title[stop:]
    title = compact(title, 110 if full else 78)
    if labels and (full or not b.get("title")):
        title += " [" + ", ".join(labels) + "]"
    return title


def lookup(doc, key, args):
    """Source IDs never pretend to be rendered numbers. Label lookup also works without a block."""
    hit = next((b for b in doc["blocks"] if b["id"] == key.upper()), None)
    if hit:
        return hit
    label = key.removeprefix("label:")
    positions = doc["labels"].get(label, [])
    if len(positions) > 1:
        starts = line_starts(doc["text"])
        choices = []
        for pos in positions[:6]:
            b = enclosing(doc, pos)
            choices.append((f"{b['id']} " if b else "") + location(doc, starts, pos))
        raise ValueError(f"duplicate label {label}; choose by ID or @line: " + ", ".join(choices))
    if positions:
        b = enclosing(doc, positions[0])
        if b and label in b.get("labels", []) and (b["kind"] == "section" or
                                                   positions[0] - b["start"] < 300):
            return b
        key = "@" + str(bisect_right(line_starts(doc["text"]), positions[0]))
    line_range = re.fullmatch(r"@(\d+)(?:[:-]@?(\d+))?", key)
    if line_range:
        starts = line_starts(doc["text"])
        first = int(line_range[1])
        last = int(line_range[2]) if line_range[2] else min(first + 14, len(starts))
        if not 1 <= first <= last <= len(starts):
            raise ValueError(f"{key}: choose lines 1–{len(starts)}")
        return dict(start=starts[first-1], end=starts[last] if last < len(starts) else len(doc["text"]),
                    kind="range" if line_range[2] else "lines", id=key)
    if key.startswith("page:"):
        pages = list(dict.fromkeys(name for name, _ in doc["loc"] if name.startswith("p.")))
        if not pages:
            raise ValueError(f"no page markers; try {route(args, 'read', '@1')}")
        page = {"first": pages[0], "last": pages[-1]}.get(key[5:], "p." + key[5:])
        bounds = [i for i, (name, _) in enumerate(doc["loc"]) if name == page]
        if not bounds:
            choices = (f"1–{len(pages)}" if pages == [f"p.{n+1}" for n in range(len(pages))]
                       else ", ".join(p[2:] for p in pages[:10]) + ("…" if len(pages)>10 else ""))
            raise ValueError(f"no {page}; choose {choices}, first or last")
        starts = line_starts(doc["text"]) + [len(doc["text"])]
        return dict(start=starts[bounds[0]], end=starts[bounds[-1]+1], kind="page", id=key)
    if key == "body":
        return dict(start=doc["body"], end=len(doc["text"]), kind="document", id=key)
    if ":" in key and doc["mode"] != "tex":
        kind, number = key.rsplit(":", 1)
        candidates = [b for b in doc["blocks"] if b.get("number") == number and b["kind"] == kind.lower()]
        if len(candidates) == 1:
            return candidates[0]
        if candidates:
            starts = line_starts(doc["text"])
            choices = []
            for b in candidates[:6]:
                line = bisect_right(starts, b["start"])
                page = doc["loc"][line-1][0]
                choices.append(f"{b['id']} ({page} @{line})")
            extra = ["--proof"] if getattr(args, "proof", False) else []
            raise ValueError(f"multiple printed hits for {key}: {', '.join(choices)}; "
                             f"e.g. {route(args, args.action, candidates[0]['id'], *extra)}")
        search_cmd = ["tcs", "search", f"{kind} {number}", args.doc]
        if args.pdf:
            search_cmd.append("--pdf")
        raise ValueError(f"no clear printed heading for {key}; try {shlex.join(search_cmd)}")
    prefix = re.fullmatch(r"([a-zA-Z]+)\d+", key)
    if prefix:
        group = [b for b in doc["blocks"] if b["id"].rstrip("0123456789") == prefix[1].upper()]
        if group:
            raise ValueError(f"unknown ID {key}; available: {group[0]['id']}–{group[-1]['id']}. "
                             f"Try {route(args, 'outline', '--kind', group[0]['kind'])}")
    similar = get_close_matches(label, doc["labels"], n=3)
    if similar:
        raise ValueError(f"unknown label {key!r}; similar: {', '.join(similar)}")
    if re.fullmatch(r"\d+(?:\.\d+)+", key):
        raise ValueError(f"specify the printed result type, e.g. {route(args, 'read', 'lemma:'+key)}")
    if re.fullmatch(r"\d+(?:[:-]\d+)?", key):
        raise ValueError(f"for joined lines use {route(args, 'read', '@'+key)}; use file.tex:{key} for original lines")
    raise ValueError(f"unknown ID/label {key!r}; try {route(args, 'outline', '--all')}")


def outline(doc, args):
    starts = line_starts(doc["text"])
    blocks = doc["blocks"]
    if args.inside:
        parent = lookup(doc, args.inside, args)
        blocks = [b for b in blocks if parent["start"] <= b["start"] < parent["end"]]
    kinds = sorted({b["kind"] for b in blocks})
    if args.kind:
        kind = args.kind.lower()
        if kind not in kinds:
            kind = kind.removesuffix("s")
        args.kind = ALIASES.get(kind, kind)
    rows = []
    for b in blocks:
        if args.kind:
            if b["kind"] != args.kind.lower():
                continue
        elif not (args.all or args.inside):
            if b["kind"] not in ("abstract", "section", "theorem") or b.get("level", 0) > 4:
                continue
        source, line = locator(doc, bisect_right(starts, b["start"]), args.full)
        title = block_title(doc, b, args.full)
        if b["kind"] == "section":
            title = "  " * max(0, b["level"] - 2) + title
        elif doc["mode"] == "tex" and not args.kind and not title.lower().startswith(b["kind"]):
            title = b["kind"].capitalize() + "  " + title
        if b.get("proofs"):
            title += " → " + ", ".join(b["proofs"])
        rows.append(source_row(source, line, b["id"], title))
    if not rows:
        if args.kind and kinds:
            print(f"No {args.kind} blocks here. Available: {', '.join(kinds)}")
        elif blocks:
            print("No major headings. Try " + route(args, "outline", "--all"))
        else:
            print("No matching blocks. Try " + route(args, "intro"))
        return
    unit = "entry" if len(rows) == 1 else "entries"
    print(f"{len(rows)} {args.kind or 'outline'} {unit} · local IDs, not printed numbers")
    show(rows, args, source_rows)


def intro_ranges(doc):
    wanted = re.compile(r"\b(introduction|introductory|overview|our (?:main )?(?:results|techniques|"
                        r"contributions|approach)|proof (?:idea|outline|strategy|sketch)|main results|"
                        r"technical ideas|motivation|roadmap|high.level (?:ideas|approach))\b", re.I)
    sections = [b for b in doc["blocks"] if b["kind"] == "section"]
    front = [b for b in doc["blocks"] if b["kind"] == "abstract" or
             (b["kind"] == "section" and wanted.search(b["title"]))]
    fallback = not any(b["kind"] == "section" and re.search(r"\bintroduct", b["title"], re.I) for b in front)
    if fallback:
        # Do not silently drop unheaded introductions after the abstract.
        start = max(doc["body"], next((b["end"] for b in front if b["kind"] == "abstract"), 0))
        end = next((b["start"] for b in sections if b["start"] > start), len(doc["text"]))
        if not doc["text"][start:end].strip() or end - start < 200:
            end = next((b["end"] for b in sections if b["start"] >= start), len(doc["text"]))
        front.append(dict(id="opening", start=start, end=end))
    ranges = []
    for b in sorted(front, key=lambda x: (x["start"], -x["end"])):
        if not ranges or b["start"] >= ranges[-1]["end"]:
            ranges.append(b)
    return ranges, fallback, front


def prose_ranges(doc, ranges):
    """Keep captions in the reading flow. Exact ranges and figure reads bypass this view."""
    starts = line_starts(doc["text"])
    for selection in ranges:
        pos = selection["start"]
        for b in doc["blocks"]:
            if (b["kind"] != "figure" or b["start"] < pos or b["end"] > selection["end"]
                    or not b.get("captions") or b["end"] - b["start"] < 1000):
                continue
            if pos < b["start"]:
                yield dict(selection, start=pos, end=b["start"])
            captions = "\n".join(b["captions"])
            name, number = doc["loc"][bisect_right(starts, b["start"])-1]
            yield dict(b, replacement=f"[{b['id']} · {name}:{number} · figure code omitted; --full to include]\n{captions}")
            pos = b["end"]
        if pos < selection["end"]:
            yield dict(selection, start=pos)


def proof_ranges(doc, block, args):
    if block["kind"] in ("document", "section", "page") and not block.get("proofs"):
        inside = ["--in", block["id"]] if block["kind"] == "section" else ["--all"]
        raise ValueError(f"--proof needs a result. Choose one: {route(args, 'outline', *inside)}")
    by_id = {b["id"]: b for b in doc["blocks"]}
    results = [block]
    if not args.offset and block.get("for"):
        print("Possible statement: " + ", ".join(f"{key} ({why})" for key, why in block["for"].items()))
    for key, reason in block.get("proofs", {}).items():
        proof = by_id[key]
        if not args.offset:
            print(f"Possible proof: {key} ({reason}" +
                  (", inferred boundaries" if proof.get("inferred") and doc["mode"] == "tex" else "") + ")")
        results.append(proof)
    if not args.offset and len(results) == 1 and block["kind"] != "proof":
        print("No linked proof here. Nearby: " + route(args, "links", block["id"]))
    return results


def excerpt(doc, blocks, args):
    """Paginate the selected source characters, not the surrounding metadata."""
    text = doc["text"]
    starts = line_starts(text)
    def size(b):
        return len(b["replacement"]) if "replacement" in b else b["end"] - b["start"]

    total = sum(map(size, blocks))
    if not total:
        print("No text in this selection.")
        return
    if args.offset >= total:
        raise ValueError(f"offset outside selection ({total} characters). Restart: {continuation('--offset', 0)}")
    explicit = len(blocks) == 1 and (blocks[0]["id"] == "raw" or blocks[0].get("kind") == "range")
    stop = min(total, args.offset + (args.chars or (24000 if explicit else 12000)))
    if not args.chars and total-stop < 1000:
        stop = total  # Avoid a follow-up command just for the last paragraph.
    cursor = 0
    for b in blocks:
        length = size(b)
        left, right = max(0, args.offset-cursor), min(length, stop-cursor)
        cursor += length
        if right <= left:
            continue
        if "replacement" in b:
            print(b["replacement"][left:right])
            continue
        i, j = b["start"] + left, b["start"] + right
        if not args.chars and right < length:
            # Keep full lines when possible, without dropping any of the next chunk.
            boundary = text.rfind("\n", max(i, j-1200), j)
            if boundary >= i:
                stop -= j - boundary - 1
                j = boundary + 1
        first = bisect_right(starts, i)-1
        end = bisect_right(starts, j-1)
        numbered = args.number or explicit or b["id"].startswith("@")
        tag = b["id"] if b["id"] != "raw" and not b["id"].startswith(("@", "page:")) else ""
        for source, lines in groupby(range(first, end), key=lambda n: doc["loc"][n][0]):
            chunk = list(lines)
            a, z = chunk[0], chunk[-1]
            stop_at = starts[z+1] if z+1 < end else j
            content = text[max(i, starts[a]):stop_at]
            if not numbered and not content.strip() and (a > first or z+1 < end):
                continue
            lo, hi = doc["loc"][a][1], doc["loc"][z][1]
            if source.startswith("p.") and doc.get("mode") != "tex" and b["id"] != "raw":
                where = f"{source} @{a+1}" + (f"-{z+1}" if a != z else "")
            else:
                where = f"{source}:{lo}" + (f"-{hi}" if hi != lo else "")
            print(f"[{tag + ' · ' if tag else ''}{where}]")
            tag = ""
            if not numbered:
                print(content.strip("\n"))
                continue
            for line in chunk:
                stop_at = starts[line+1] if line+1 < end else j
                label = str(line+1) if b["id"] == "raw" else f"@{line+1}"
                print(f"{label}: {text[max(i, starts[line]):stop_at].rstrip()}")
    if stop < total:
        print(f"… {total-stop} chars remain: {continuation('--offset', stop)}")


def source_range(doc, args):
    """Resolve an original filename, allowing only unambiguous suffixes."""
    key = args.target
    raw = re.fullmatch(r"(.+?):(\d+)(?:[:-](\d+))?", key)
    if not raw or key in doc["labels"]:
        return None
    name, line, last = raw.groups()
    if name not in doc["files"]:
        if "." not in name and "/" not in name:
            return None
        candidates = [p for p in doc["files"] if p.endswith("/" + name)]
        if len(candidates) > 1:
            raise ValueError(f"ambiguous {name}; choose " + ", ".join(candidates[:6]))
        if not candidates:
            raise ValueError(f"unknown file {name}; try {coverage(args.doc, args)}")
        name = candidates[0]
    n = int(line)
    count = len(doc["files"][name].removesuffix("\n").split("\n"))
    if not 1 <= n <= int(last or n) <= count:
        raise ValueError(f"{name}: choose lines 1–{count}")
    return name, n, int(last) if last else None


def selection(doc, args, raw):
    """A single line may identify a block. Never infer one from a whole window."""
    key = args.target
    if not raw:
        block = lookup(doc, key, args)
        if block["kind"] not in ("lines", "range") or (args.action == "read" and not args.proof):
            return block
        if block["kind"] == "lines":
            indices = [int(block["id"][1:])-1]
        else:
            raise ValueError(f"choose a single line or block ID to follow, e.g. {re.split('[:-]', key)[0]}")
    else:
        name, n, last = raw
        if last is not None:
            raise ValueError(f"choose a single line or block ID to follow, e.g. {name}:{n}")
        indices = [i for i, (file, line) in enumerate(doc["loc"]) if file == name and line == n]
    starts = line_starts(doc["text"])
    choices = {}
    for i in indices:
        start = starts[i]
        end = starts[i+1] if i+1 < len(starts) else len(doc["text"])
        if not doc["text"][start:end].strip():
            continue
        blocks = [b for b in doc["blocks"] if b["start"] < end and b["end"] > start]
        # A lemma may lie inside a section or a claim inside a proof.
        for b in blocks:
            if not any(b["start"] <= x["start"] and x["end"] <= b["end"] and x != b for x in blocks):
                choices[b["id"]] = b
    if len(choices) > 1:
        raise ValueError(f"{key} crosses multiple blocks; choose " + ", ".join(list(choices)[:10]))
    if not choices:
        raise ValueError(f"{key}: no indexed block here. Read the text: {route(args, 'read', key, '-C', '5')}")
    b = next(iter(choices.values()))
    if args.action == "read" and b["kind"] == "section" and not b.get("proofs"):
        raise ValueError(f"{key}: prose in {b['id']}. Choose a result: {route(args, 'outline', '--in', b['id'])}")
    return b


def read(doc, args):
    raw = source_range(doc, args)
    if raw and not args.proof:
        name, n, last = raw
        text = doc["files"][name]
        starts = line_starts(text)
        a = max(0, n-1-args.before)
        end = (last or n) + args.after if last or args.window else n + 24
        loc = [(name, i+1) for i in range(len(starts))]
        excerpt(dict(text=text, loc=loc), [dict(id="raw", start=starts[a],
                end=starts[end] if end < len(starts) else len(text))], args)
        return
    b = selection(doc, args, raw)
    blocks = proof_ranges(doc, b, args) if args.proof else [b]
    if args.window:
        starts = line_starts(doc["text"])
        ranges = []
        for block in sorted(blocks, key=lambda x: x["start"]):
            pos = bisect_right(starts, block["start"]) - 1
            last = (pos+1 if block["kind"] == "lines" else bisect_right(starts, block["end"]-1))
            stop = last + args.after
            start = starts[max(0, pos-args.before)]
            end = starts[stop] if stop < len(starts) else len(doc["text"])
            if ranges and start <= ranges[-1]["end"]:
                ranges[-1]["end"] = max(end, ranges[-1]["end"])
            else:
                ranges.append(dict(block, start=start, end=end))
        blocks = ranges
    if not args.full and b["kind"] not in ("figure", "range", "lines", "page"):
        blocks = list(prose_ranges(doc, blocks))
    excerpt(doc, blocks, args)


def links(doc, args):
    b = selection(doc, args, source_range(doc, args))
    start, end = b["start"], b["end"]
    blocks, text = doc["blocks"], doc["text"]
    starts = line_starts(text)

    def position(pos):
        return locator(doc, bisect_right(starts, pos))

    def where(block):
        source, number = position(block["start"])
        return f"{source} {number}" if number.startswith("@") else f"{source}:{number}"

    def describe(block):
        return f"{block['id']}  {block_title(doc, block)}  ({where(block)})"

    rows = [("Selected", describe(b))]
    parents = [x for x in blocks if x != b and x["kind"] == "section" and x["start"] <= start < x["end"]]
    if parents:
        rows.append(("Section", describe(parents[-1])))
    related = [b]
    for x in blocks:
        for field in ("proofs", "for"):
            if x["id"] in b.get(field, {}):
                reason = b[field][x["id"]]
                if field == "proofs":
                    rows.append(("Possible proof", f"{x['id']} ({reason})  {where(x)}"))
                else:
                    rows.append(("Possible statement", f"{describe(x)} · {reason}"))
                if field == "proofs":
                    related.append(x)
    before = [x for x in blocks if x["start"] < start and x["kind"] != "section"]
    after = [x for x in blocks if x["start"] >= end and x["kind"] != "section"]
    rows.extend(("Nearby", describe(x)) for x in before[-2:] + after[:2] if x not in related)
    references, citations, macros = defaultdict(list), defaultdict(list), defaultdict(list)
    for label, pos in doc["refs"]:
        if any(x["start"] <= pos < x["end"] for x in related):
            dests = doc["labels"].get(label, [])
            if not dests:
                references["?"].append(label)
            for dest in dests:
                obj = enclosing(doc, dest)
                if obj and label in obj.get("labels", []):
                    target = obj["id"]
                else:
                    target = ":".join(position(dest))
                references[target].append(label)
        elif label in b.get("labels", []):
            owner = enclosing(doc, pos)
            source, number = position(pos)
            citations[source].append(number + (f" ({owner['id']})" if owner else ""))
    for target, labels in references.items():
        rows.append(("References", f"{target if target != '?' else 'unresolved'}  " +
                     ", ".join(dict.fromkeys(labels))))
    for source, uses in citations.items():
        rows.append(("Cited from", f"{source}: " + ", ".join(dict.fromkeys(uses))))
    tokens = set(re.findall(r"\\([A-Za-z@]+)", "\n".join(text[x["start"]:x["end"]] for x in related)))
    for macro in sorted(tokens.intersection(doc["macros"])):
        for pos in doc["macros"][macro]:
            source, number = position(pos)
            macros[source].append(f"\\{macro}:{number}")
    for source, definitions in macros.items():
        rows.append(("Macros", f"{source}  " + "  ".join(dict.fromkeys(definitions))))

    def grouped(page):
        lines = []
        for group, items in groupby(page, key=lambda row: row[0]):
            entries = [item for _, item in items]
            if len(entries) == 1:
                lines.append(f"{group}: {entries[0]}")
            else:
                lines.append(group + ":")
                lines.extend("  " + entry for entry in entries)
        return "\n".join(lines)
    show(rows, args, grouped)


def printed_hint(source, pdf, args):
    """Rank nearby TeX statements by distinctive word triples, without assigning numbers."""
    block = lookup(pdf, args.target, args)
    if block["kind"] == "page":
        return

    def phrases(text):
        text = re.sub(r"\\(?:begin|end|label|[a-zA-Z]*ref)\{[^}]*\}|\\[A-Za-z]+", " ", text)
        words = re.findall(r"[^\W\d_]{2,}", normalize(text))[:65]
        return set(zip(words, words[1:], words[2:]))

    goal = phrases(pdf["text"][block["start"]:block["end"]])
    scores = []
    for other in source["blocks"]:
        if other["kind"] != block["kind"]:
            continue
        overlap = goal & phrases(source["text"][other["start"]:other["end"]])
        if len(overlap) >= 2:
            scores.append((len(overlap), other["id"]))
    if scores:
        ranked = [k for _, k in sorted(scores, reverse=True)[:3]]
        extra = ["--proof"] if getattr(args, "proof", False) else []
        print("Possible TeX matches (word overlap, verify): " + ", ".join(ranked) +
              " · " + route(args, args.action, ranked[0], *extra, pdf=False))
    else:
        print("No clear TeX match; search a distinctive phrase in the source.")


def search_text(text, pattern, regex):
    """Whitespace-insensitive literal search with source offsets and PDF line-break hyphenation."""
    # Most TeX already has normal Unicode and no words split at a hyphen.
    # Search in place, keeping offsets without allocating a map for every word.
    if regex or (unicodedata.is_normalized("NFKC", text) and
                 ("-" in pattern.pattern or not re.search(r"-[\s~]*\n", text))):
        for hit in pattern.finditer(text):
            yield hit.span()
        return
    # Map normalized words back to the source, including hits late in a long line.
    parts, starts, offsets = [], [], []
    size = previous = 0
    for token in re.finditer(r"[^\s~]+", text):
        word = unicodedata.normalize("NFKC", token[0])
        if (parts and parts[-1].endswith("-") and parts[-1][-2:-1].isalpha()
                and word[0].isalpha() and "-" not in pattern.pattern
                and "\n" in text[previous:token.start()]):
            parts[-1] = parts[-1][:-1]
            size -= 1
        elif parts:
            parts.append(" ")
            size += 1
        starts.append(size)
        offsets.append(token.span())
        parts.append(word)
        size += len(word)
        previous = token.end()
    joined = "".join(parts)
    for hit in pattern.finditer(joined):
        i = bisect_right(starts, hit.start()) - 1
        j = bisect_right(starts, hit.end()-1) - 1
        first = min(offsets[i][1]-1, offsets[i][0]+hit.start()-starts[i])
        last = min(offsets[j][1], offsets[j][0]+hit.end()-starts[j])
        yield first, last


TITLE_LINE = re.compile(r"\s*\\begin\{[^}]+\}\s*\[(.+)\]\s*(?:\\label\{[^}]+\})?\s*")
LABEL_LINE = re.compile(r"\s*(?:\\phantomsubcaption\s*)?\\label\{([^}]+)\}\s*")


def preview(line, start, stop, context):
    """Shorten the display, never the searchable text. Keep the matched part visible."""
    for pattern in (TITLE_LINE, LABEL_LINE):
        match = pattern.fullmatch(line)
        if match and (match.start(1) <= start < stop <= match.end(1) or
                      (context and pattern is TITLE_LINE)):
            start = max(0, start - match.start(1))
            line = match[1]
            break
    width = 90 if context else 120
    if len(line) <= width:
        return " ".join(line.split())
    left = max(0, min(start-42, len(line)-width))
    if left:
        space = line.find(" ", left, start)
        if space != -1:
            left = space + 1
    snippet = " ".join(line[left:].split())
    if len(snippet) > width:
        right = snippet.rfind(" ", width-20, width)
        snippet = snippet[:right if right > 0 else width] + "…"
    return ("…" if left else "") + snippet


def matching_lines(doc, name, text, starts, matches, args):
    """Emit context in reading order, merging overlapping windows."""
    focus, blocks = {}, {}
    visible = set()
    for first, last, pos, stop in matches:
        for n in range(first, last+1):
            p = max(starts[n-1], pos)
            focus[n] = (p, stop)
            if not name:
                blocks[n] = enclosing(doc, p + re.match(r"[ \t]*", text[p:p+128]).end())
        # A label hit should not pull in a window of drawing instructions.
        if (not args.full and first == last and blocks.get(first)
                and blocks[first]["kind"] == "figure" and LABEL_LINE.fullmatch(
                    text[starts[first-1]:starts[first] if first < len(starts) else len(text)])):
            visible.add(first)
            continue
        visible.update(range(max(1, first-args.before), min(len(starts), last+args.after)+1))
    for n in sorted(visible):
        begin = starts[n-1]
        end = starts[n]-1 if n < len(starts) else len(text)
        pos, stop = focus.get(n, (begin, begin))
        line = text[begin:end]
        if not args.full:
            if n not in focus and (not line.strip() or re.fullmatch(
                    r"\s*(?:\\end\{[^}]+\}|\\begin\{(?:equation\*?|itemize|enumerate|align\*?)\}|\})\s*", line)):
                continue
            line = preview(line, pos-begin, stop-begin, n not in focus)
        source, number = (name, str(n)) if name else locator(doc, n, args.full)
        badge = blocks[n]["id"] if blocks.get(n) else ""
        marker = ">" if n in focus and (args.before or args.after) else " "
        yield source_row(source, number, badge, line, marker)


def search(paths, args):
    rows, skipped, notices = [], [], []
    flags = re.M
    if args.ignore_case or (not args.regex and not args.case_sensitive):
        flags |= re.I
    literal = " ".join(unicodedata.normalize("NFKC", args.phrase).replace("~", " ").split())
    if not (args.phrase.strip() if args.regex else literal):
        raise ValueError("specify a nonempty phrase")
    try:
        if args.regex:
            pattern = re.compile(re.escape(args.phrase) if args.fixed_strings else args.phrase, flags)
        else:
            pattern = re.compile(r"[\s~]+".join(map(re.escape, literal.split(" "))), flags)
    except re.error as error:
        raise ValueError(f"invalid regex: {error}; use -F for literal text") from error
    count = scanned = 0
    for key, path in paths:
        hits = []
        try:
            if args.pdf:
                path = companion(path)
            doc = load(path, args.main)
        except SOURCE_ERRORS as e:
            skipped.append(f"{key}: {source_error(key, path, args, e)}")
            continue
        if doc["notes"]:
            notices.append(coverage(key, args))
        inputs = doc["files"].items() if args.files else [(None, doc["text"])]
        for name, text in inputs:
            if args.glob and not fnmatchcase(name, args.glob):
                continue
            scanned += 1
            if args.files_with_matches:
                if next(search_text(text, pattern, args.regex), None) is not None:
                    count += 1
                    if args.skip < count <= args.skip + args.limit:
                        if name and not args.doc:
                            hits.append(name)
                        else:
                            rows.append(name or key)
                continue
            starts = line_starts(text)
            matches = []
            previous = 0
            for pos, stop in search_text(text, pattern, args.regex):
                first = bisect_right(starts, pos)
                if first == previous:
                    continue
                previous = first
                count += 1
                if count <= args.skip or count > args.skip + args.limit:
                    continue
                last = bisect_right(starts, max(pos, stop-1))
                matches.append((first, last, pos, stop))
            hits.extend(matching_lines(doc, name, text, starts, matches, args))
        if hits:
            prefix = f"\n{key}\n" if not args.doc else ""
            body = "\n".join("  " + name for name in hits) if args.files_with_matches else source_rows(hits)
            rows.append(prefix + body)
    if not scanned:
        for message in skipped:
            print("! " + message)
        if args.glob and len(skipped) < len(paths):
            hint = coverage(args.doc, args) if args.doc else "tcs list"
            print(f"No input files match {args.glob!r}. Try {hint}")
        return 2 if skipped else 1
    unit = "matching lines"
    if args.files_with_matches:
        unit = "matching files" if args.files else "matching documents"
    if count == 1:
        unit = unit[:-1]
    summary = [f"{count} {unit}"]
    if count and not args.full and (args.before or args.after) and not args.files_with_matches:
        summary.append("condensed context (--full for all lines)")
    if len(paths) > 1:
        summary.append(f"{len(paths)-len(skipped)} documents")
    if skipped:
        summary.append(f"{len(skipped)} skipped")
    if notices:
        summary.append("notices: " + notices[0] if len(notices) == 1 else
                       f"{len(notices)} with notices (tcs files DOC)")
    print(" · ".join(summary))
    for message in skipped:
        print("! " + message)
    if count:
        print("\n".join(rows) or f"Past last match. Restart: {continuation('--skip', 0)}")
        stop = args.skip + args.limit
        if count > stop:
            print(f"… {count-stop} more: {continuation('--skip', stop)}")
    else:
        if args.regex and not args.ignore_case:
            print("Try -i to ignore case.")
        elif args.files:
            print("Try a shorter phrase or omit the filename filter." if args.glob else "Try a shorter phrase.")
        elif args.pdf:
            print("Try a shorter phrase; PDF extraction can split words.")
        else:
            print("Try a shorter phrase, --files for raw inputs or --pdf for printed text.")
    return 2 if skipped else int(not count)


def navigate(args, root):
    path = resolve(args.doc, root)
    target = getattr(args, "target", "")
    printed = re.fullmatch(r"page:(?:first|last|\d+)|[a-zA-Z ]+:[A-Z]?\.?\d+(?:\.\d+)*", target)
    if args.pdf:
        path = companion(path)
    try:
        doc = load(path, args.main)
    except MultipleMasters as exc:
        if args.action != "files":
            raise ValueError(f"{args.doc}: {exc}; {coverage(args.doc, args)}") from exc
        print(f"{args.doc}: {exc}")
        show([shlex.join(["tcs", "outline", args.doc, "--main", name]) for name in exc.roots], args)
        return
    except SOURCE_ERRORS as exc:
        raise ValueError(source_error(args.doc, path, args, exc)) from exc
    if args.action == "abstract" and not any(b["kind"] == "abstract" for b in doc["blocks"]):
        if doc["mode"] == "tex":
            try:
                candidate = load(companion(path))
                if any(b["kind"] == "abstract" for b in candidate["blocks"]):
                    doc = candidate
                    print("No TeX abstract found; using inferred PDF abstract.")
            except SOURCE_ERRORS:
                pass
    if printed and doc["mode"] == "tex" and target not in doc["labels"]:
        pdf = load(companion(path))
        args.pdf = True
        if not target.startswith("page:") and not getattr(args, "offset", 0):
            printed_hint(doc, pdf, args)
        doc = pdf
        if not getattr(args, "offset", 0):
            print("PDF view · keep --pdf for IDs and @lines")
    summary = status(doc, args.doc, args)
    if summary:
        print(summary)
    if args.action == "abstract":
        blocks = [b for b in doc["blocks"] if b["kind"] == "abstract"]
        if not blocks:
            print("No abstract recognized. Try " + route(args, "intro"))
            return 1
        if doc["mode"] == "tex" and blocks[0].get("inferred"):
            print(blocks[0]["title"])
        excerpt(doc, blocks, args)
    elif args.action == "intro":
        ranges, fallback, front = intro_ranges(doc)
        if args.no_abstract:
            ranges = [b for b in ranges if b.get("kind") != "abstract"]
            if not ranges:
                raise ValueError("no other front matter recognized; use outline or read DOC body")
        if fallback:
            print("No clear introduction heading; opening fallback")
        if not args.offset:
            toc = [b["id"] + " " + compact(b["title"], 44) for b in front if b.get("title")
                   and b["kind"] == "section"]
            if toc:
                print("Jump with read: " + compact(" · ".join(toc), 250))
        if not args.full:
            ranges = list(prose_ranges(doc, ranges))
        excerpt(doc, ranges, args)
    else:
        {"files": files, "outline": outline, "read": read, "links": links}[args.action](doc, args)
