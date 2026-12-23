"""Views over an index. Every excerpt has a way back to its source and a way to continue."""

from bisect import bisect_right
from collections import Counter
from fnmatch import fnmatchcase
import re
import unicodedata

from sources import SOURCE_ERRORS, companion, load, resolve
from structure import compact, enclosing, header, line_starts, normalize


def show(rows, args):
    start, stop = args.skip, args.skip + args.limit
    print("\n".join(rows[start:stop]) or "(no rows)")
    if stop < len(rows):
        print(f"… {len(rows)-stop} more; continue with --skip {stop}")


def status(doc):
    details = []
    if doc["mode"] == "tex":
        extra = sum(k.lower().endswith((".tex", ".ltx")) and k not in doc["used"] for k in doc["files"])
        count = len(doc["used"])
        details.append(f"{count} input" + ("s" if count != 1 else ""))
        if extra:
            details.append(f"{extra} other TeX files")
    else:
        details.append("inferred boundaries; check rendered pages")
    if doc["notes"]:
        n = len(doc["notes"])
        details.append(f"{n} notice{'s' if n != 1 else ''}: {compact(doc['notes'][0], 95)}")
    if doc["notes"] or any("other TeX" in item for item in details):
        details.append("see `tcs files`")
    return " | ".join([compact(doc["entry"], 75), *details])


def files(doc, args):
    rows = ["! " + compact(n, 200) for n in doc["notes"]]
    for k in (*doc["used"], *sorted(set(doc["files"]) - set(doc["used"]))):
        count = doc["used"].get(k, 0)
        name = "entry" if k == doc["entry"] else f"used ×{count}" if count else "outside"
        rows.append(f"{name:10} {k} ({len(doc['files'][k].splitlines())} lines)")
    show(rows, args)


def location(doc, starts, pos):
    line = bisect_right(starts, pos)
    name, n = doc["loc"][line-1]
    return f"@{line} {name}:{n}"


def describe(doc, starts, b):
    title = header(doc["text"], b)
    labels = " ".join(b.get("labels", [])[:2])
    proofs = " → " + ",".join(b["proofs"]) if b.get("proofs") else ""
    level = "  " * max(0, b.get("level", 2) - 2)
    kind = "" if b["kind"] == "section" else b["kind"] + " "
    if b["kind"] == "proof" and not b.get("title"):
        title = "for " + ", ".join(b["for"]) if b.get("for") else ""
    where = location(doc, starts, b["start"])
    return (f"{level}{b['id']} {kind}{compact(title, 82)}" +
            (f" [{compact(labels, 56)}]" if labels else "") + f"{proofs}  {where}")


def lookup(doc, key):
    """Source IDs never pretend to be rendered numbers. Label lookup also works without a block."""
    hit = next((b for b in doc["blocks"] if b["id"] == key.upper()), None)
    if hit:
        return hit
    label = key.removeprefix("label:")
    positions = doc["labels"].get(label, [])
    if len(positions) > 1:
        starts = line_starts(doc["text"])
        where = ", ".join(location(doc, starts, p) for p in positions[:6])
        raise ValueError(f"duplicate label {label}; choose an @line: {where}")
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
        page = "p." + key[5:]
        bounds = [i for i, (name, _) in enumerate(doc["loc"]) if name == page]
        if not bounds:
            raise ValueError(f"no {page}; use a PDF or a text with page markers")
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
            raise ValueError(f"multiple printed hits for {key}; pass --pdf with " +
                             ", ".join(b["id"] for b in candidates[:8]))
        raise ValueError(f"no clear printed heading; try `tcs search \"{kind} {number}\" DOC --pdf` or inspect pages")
    raise ValueError(f"unknown ID/label {key!r}; try `tcs outline DOC --all` or `tcs search \"phrase\" DOC`")


def outline(doc, args):
    starts = line_starts(doc["text"])
    blocks = doc["blocks"]
    if args.inside:
        parent = lookup(doc, args.inside)
        blocks = [b for b in blocks if parent["start"] <= b["start"] < parent["end"]]
    counts = Counter(b["kind"] for b in blocks)
    print(f"Headings: {counts['section']} | theorems: {counts['theorem']} | lemmas: {counts['lemma']} | "
          f"proofs: {counts['proof']} | IDs ≠ printed numbers")
    rows = []
    for b in blocks:
        if args.kind:
            if b["kind"] != args.kind.lower():
                continue
        elif not (args.all or args.inside):
            if b["kind"] not in ("abstract", "section", "theorem") or b.get("level", 0) > 4:
                continue
        row = describe(doc, starts, b)
        if b["kind"] == "section" and not (args.kind or args.all or args.inside):
            results = sum(x["kind"] not in ("section", "proof", "abstract") and
                          b["start"] < x["start"] < b["end"] for x in blocks)
            if results:
                row += f"  ({results} item{'s' if results != 1 else ''})"
        rows.append(row)
    show(rows, args)
    if not (args.all or args.inside or args.kind) and len(rows) < len(blocks):
        print("More: --in S1 or --kind lemma. Use --all only if needed (can be long).")
    if not rows:
        print("Try `intro`, `read DOC body`, `search` or `files`; missing markup is not missing content.")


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
    """Keep long figure code out of discovery only; leave an explicit jump and all captions."""
    for selection in ranges:
        pos = selection["start"]
        for b in doc["blocks"]:
            if (b["kind"] != "figure" or b["start"] < pos or b["end"] > selection["end"]
                    or not b.get("captions") or b["end"] - b["start"] < 1000):
                continue
            if pos < b["start"]:
                yield dict(selection, start=pos, end=b["start"])
            captions = "\n".join(b["captions"])
            yield dict(b, replacement=f"[{b['id']} figure code omitted; read {b['id']} or inspect PDF]\n{captions}")
            pos = b["end"]
        if pos < selection["end"]:
            yield dict(selection, start=pos)


def proof_ranges(doc, block):
    by_id = {b["id"]: b for b in doc["blocks"]}
    results = [block]
    for key, reason in block.get("proofs", {}).items():
        proof = by_id[key]
        print(f"{key}: {reason}" + ("; inferred boundaries" if proof.get("inferred") else "")
              + " — check attribution and completeness")
        results.append(proof)
    if len(results) == 1 and block["kind"] != "proof":
        print("No linked proof. Try `links`, the enclosing section, `--around 15`, "
              "or search the appendix and PDF for a restatement.")
    return results


def excerpt(doc, blocks, args):
    """Paginate the selected source characters, not the surrounding metadata."""
    text = doc["text"]
    starts = line_starts(text)
    def size(b):
        return len(b["replacement"]) if "replacement" in b else b["end"] - b["start"]

    total = sum(map(size, blocks))
    if args.offset >= total:
        raise ValueError(f"offset outside selection ({total} characters)")
    stop = min(total, args.offset + args.chars)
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
        first = bisect_right(starts, i)-1
        end = bisect_right(starts, j-1)
        if b["id"] == "raw":
            print(f"[raw {doc['loc'][first][0]}:{first+1}:{end}]")
        else:
            print(f"[{b['id']} {location(doc, starts, i)} … {location(doc, starts, j-1)}]")
        if args.number:
            for line in range(first, end):
                if line > first and doc["loc"][line][0] != doc["loc"][line-1][0]:
                    print(f"[{location(doc, starts, starts[line])}]")
                a = max(i, starts[line])
                stop_at = min(j, starts[line+1]) if line+1 < len(starts) else j
                label = str(line+1) if b["id"] == "raw" else f"@{line+1}"
                print(f"{label}: {text[a:stop_at].rstrip()}")
            continue
        # Keep visible file/page boundaries even when they fall inside a statement or proof.
        for line in range(first+1, end):
            if doc["loc"][line][0] != doc["loc"][line-1][0]:
                print(text[i:starts[line]], end="")
                print(f"[{location(doc, starts, starts[line])}]")
                i = starts[line]
        print(text[i:j])
    if stop < total:
        print(f"… {total-stop} chars remain; repeat with --offset {stop}")


def read(doc, args):
    key = args.target
    raw = re.fullmatch(r"(.+?):(\d+)(?:[:-](\d+))?", key)
    if raw and raw[1] in doc["files"]:
        name, rawline, last = raw.groups()
        text = doc["files"][name]
        starts = line_starts(text)
        n = int(rawline)
        if not 1 <= n <= int(last or n) <= len(starts):
            raise ValueError(f"{name}: choose lines 1–{len(starts)}")
        a = max(0, n-1-args.before)
        end = int(last or n) + args.after if last or args.before or args.after else n + 24
        loc = [(name, i+1) for i in range(len(starts))]
        excerpt(dict(text=text, loc=loc), [dict(id="raw", start=starts[a],
                end=starts[end] if end < len(starts) else len(text))], args)
        return
    b = lookup(doc, key)
    blocks = proof_ranges(doc, b) if args.proof else [b]
    if args.before or args.after:
        starts = line_starts(doc["text"])
        ranges = []
        for block in blocks:
            pos = bisect_right(starts, block["start"]) - 1
            last = (pos+1 if block["kind"] == "lines" else bisect_right(starts, block["end"]-1))
            stop = last + args.after
            start = starts[max(0, pos-args.before)]
            end = starts[stop] if stop < len(starts) else len(doc["text"])
            if ranges and start <= ranges[-1]["end"]:
                ranges[-1]["end"] = max(end, ranges[-1]["end"])
            else:
                ranges.append(dict(id=block["id"], start=start, end=end))
        blocks = ranges
    excerpt(doc, blocks, args)


def links(doc, args):
    b = lookup(doc, args.target)
    start, end = b["start"], b["end"]
    blocks, text = doc["blocks"], doc["text"]
    starts = line_starts(text)
    rows = []
    parents = [x for x in blocks if x != b and x["kind"] == "section" and x["start"] <= start < x["end"]]
    if parents:
        rows.append("section: " + describe(doc, starts, parents[-1]))
    related = [b]
    for x in blocks:
        for field in ("proofs", "for"):
            if x["id"] in b.get(field, {}):
                rows.append(f"{b[field][x['id']]}: " + describe(doc, starts, x))
                if field == "proofs":
                    related.append(x)
    before = [x for x in blocks if x["start"] < start and x["kind"] != "section"]
    after = [x for x in blocks if x["start"] >= end and x["kind"] != "section"]
    rows.extend("near: " + describe(doc, starts, x) for x in before[-2:] + after[:2] if x not in related)
    for label, pos in doc["refs"]:
        if any(x["start"] <= pos < x["end"] for x in related):
            dests = doc["labels"].get(label, [])
            if not dests:
                rows.append(f"ref {label}: unresolved")
            for dest in dests:
                obj = enclosing(doc, dest)
                rows.append(f"ref {label}: " + (describe(doc, starts, obj) if obj and
                            label in obj.get("labels", []) else location(doc, starts, dest)))
        elif label in b.get("labels", []):
            owner = enclosing(doc, pos)
            rows.append(f"cited as {label} in {owner['id'] if owner else 'prose'}: {location(doc, starts, pos)}")
    tokens = set(re.findall(r"\\([A-Za-z@]+)", "\n".join(text[x["start"]:x["end"]] for x in related)))
    for macro in sorted(tokens.intersection(doc["macros"])):
        for pos in doc["macros"][macro]:
            rows.append(f"macro \\{macro}: {location(doc, starts, pos)}")
    print("Navigation leads only. Also check nearby prose, standing assumptions and unreferenced lemmas.")
    show(list(dict.fromkeys(rows)), args)


def printed_hint(source, pdf, target):
    """Rank nearby TeX statements by distinctive word triples, without assigning numbers."""
    block = lookup(pdf, target)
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
        print("Possible TeX matches (word overlap, verify): " +
              ", ".join(k for _, k in sorted(scores, reverse=True)[:3]) + " — read without --pdf")
    else:
        print("No clear TeX match; search a distinctive phrase in the source.")


def search_text(text, pattern, regex):
    """Whitespace-insensitive literal search with source offsets and PDF line-break hyphenation."""
    if regex:
        for hit in pattern.finditer(text):
            yield hit.start(), hit.end(), compact(text[max(0, hit.start()-42):hit.end()+65], 140)
        return
    # Keep one searchable string but map each line back to the original location.
    lines, starts, offsets = [], [], []
    size = index = 0
    for line in text.split("\n"):
        item = " ".join(unicodedata.normalize("NFKC", line).replace("~", " ").split())
        if item:
            if (lines and lines[-1].endswith("-") and item[0].isalpha()
                    and lines[-1][-2:-1].isalpha() and "-" not in pattern.pattern):
                lines[-1] = lines[-1][:-1]
                size -= 1
            elif lines:
                lines.append(" ")
                size += 1
            offsets.append(index)
            starts.append(size)
            lines.append(item)
            size += len(item)
        index += len(line)+1
    joined = "".join(lines)
    for hit in pattern.finditer(joined):
        i = bisect_right(starts, hit.start()) - 1
        j = bisect_right(starts, hit.end()-1) - 1
        yield offsets[i], offsets[j]+1, compact(joined[max(0, hit.start()-42):hit.end()+65], 140)


def search(paths, args):
    rows, skipped, notices = [], [], []
    if not args.phrase.strip():
        raise ValueError("specify a nonempty phrase")
    flags = re.M
    if args.ignore_case or (not args.regex and not args.case_sensitive):
        flags |= re.I
    literal = " ".join(unicodedata.normalize("NFKC", args.phrase).replace("~", " ").split())
    try:
        pattern = re.compile(args.phrase if args.regex else re.escape(literal), flags)
    except re.error as error:
        raise ValueError(f"invalid regex: {error}") from error
    count = 0
    for key, path in paths:
        try:
            if args.pdf:
                path = companion(path)
            doc = load(path, args.main)
        except SOURCE_ERRORS as e:
            skipped.append(compact(f"{key}: {e}", 115))
            continue
        if doc["notes"]:
            notices.append(key)
        inputs = doc["files"].items() if args.files else [(None, doc["text"])]
        for name, text in inputs:
            if args.glob and not fnmatchcase(name, args.glob):
                continue
            starts = line_starts(text)
            for pos, stop, snippet in search_text(text, pattern, args.regex):
                count += 1
                if count <= args.skip or count > args.skip + args.limit:
                    if args.files_with_matches:
                        break
                    continue
                if args.files_with_matches:
                    rows.append(key + (f" {name}" if name else ""))
                    break
                first = bisect_right(starts, pos)
                last = bisect_right(starts, max(pos, stop-1))
                if name:
                    where = f"{name}:{first}"
                else:
                    b = enclosing(doc, pos + re.match(r"[ \t]*", text[pos:pos+128]).end())
                    where = ((b["id"] + " ") if b else "") + location(doc, starts, pos)
                rows.append(f"{key} {where} | {snippet}")
                if args.before or args.after:
                    for n in range(max(1, first-args.before), min(len(starts), last+args.after)+1):
                        if n < first or n > last:
                            end = starts[n] if n < len(starts) else len(text)
                            label = str(n) if name else f"@{n}"
                            rows.append(f"  {label}: {compact(text[starts[n-1]:end], 145)}")
    unit = "matching files" if args.files_with_matches else "matches"
    print(f"{count} {unit} | {len(paths)-len(skipped)} documents | {len(skipped)} skipped" +
          (f" | {len(notices)} with notices (see files)" if notices else ""))
    for message in skipped[:3]:
        print("! " + message)
    if count:
        print("\n".join(rows) or "(past last match)")
        if count > args.skip + args.limit:
            print(f"… continue with --skip {args.skip + args.limit}")
    else:
        print("Try a shorter phrase, alternate terminology, --files for raw input, or --pdf for printed text.")
    return 2 if skipped else int(not count)


def navigate(args, root):
    path = resolve(args.doc, root)
    target = getattr(args, "target", "")
    printed = re.fullmatch(r"[a-zA-Z ]+:(?:[A-Z]\.)?\d+(?:\.\d+)*", target)
    if args.pdf:
        path = companion(path)
    doc = load(path, args.main)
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
        if args.action == "links":
            raise ValueError("use the TeX block ID from outline or a source label for links")
        pdf = load(companion(path))
        printed_hint(doc, pdf, target)
        doc = pdf
        print("Printed locator: using companion PDF. IDs and @lines below require --pdf.")
    print(status(doc))
    if args.action == "abstract":
        blocks = [b for b in doc["blocks"] if b["kind"] == "abstract"]
        if not blocks:
            print("No abstract recognized. Try `tcs intro DOC`, `tcs read DOC body` or inspect page:1.")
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
        print(("No clear introduction heading; opening fallback" if fallback else "Front matter candidates")
              + ": " + ", ".join(b["id"] for b in ranges) + " | check outline for other parts")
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
