"""Conservative source navigation: preserve locations, never execute a paper or infer TeX counters."""

from bisect import bisect_right
from collections import Counter, defaultdict
import posixpath
import re
import unicodedata


def compact(s, limit=100):
    s = " ".join(s.split())
    return s if len(s) <= limit else s[:limit-1] + "…"


def line_starts(text):
    return [0] + [m.end() for m in re.finditer("\n", text)]


def blank(s):
    return re.sub(r"[^\n]", " ", s)


def group(text, pos, brackets="{}"):
    """Balanced mandatory/optional argument, allowing escaped delimiters and nested groups."""
    while pos < len(text) and text[pos].isspace():
        pos += 1
    if not text.startswith(brackets[0], pos):
        return "", pos
    stack = [brackets[1]]
    start = pos + 1
    pos += 1
    while pos < len(text):
        char = text[pos]
        if char == "\\":
            pos += 2
            continue
        if char == stack[-1]:
            stack.pop()
            if not stack:
                return text[start:pos], pos + 1
        elif char == "{":
            stack.append("}")
        elif char == "[" and stack[-1] == "]":
            stack.append("]")
        pos += 1
    return "", start - 1


LITERAL = (r"\\begin\s*\{(verbatim\*?|lstlisting|minted|Verbatim|comment|filecontents\*?)\}"
           r".*?\\end\s*\{\1\}|\\verb\*?([^\w\s]).*?\2")
PROTECTED = re.compile(LITERAL + r"|\\[\\%]|%[^\n]*", re.S)
MACRO = re.compile(r"\\(?:(?:re)?newcommand|providecommand|DeclareMathOperator|DeclareRobustCommand|"
                   r"(?:g|e|x)?def)\*?\s*(?:\{\s*)?\\([A-Za-z@]+)\s*\}?")


def clean(text, switches=None):
    # Keep line offsets stable even when an entire branch or a comment is skipped.
    def comment(m):
        return blank(m[0]) if m[0].startswith("%") or m[1] == "comment" else m[0]
    source = PROTECTED.sub(comment, text)
    scan = re.sub(LITERAL + r"|\\\\", lambda m: blank(m[0]), source, flags=re.S)
    masked = []
    for m in MACRO.finditer(scan):
        pos = m.end()
        if scan.startswith("#", pos):
            pos = scan.find("{", pos, pos + 100)
            if pos == -1:
                continue
        for _ in range(2):
            _, pos = group(scan, pos, "[]")
        _, end = group(scan, pos)
        if end > pos:
            masked.append((pos, end))
    for start, end in reversed(masked):
        scan = scan[:start] + blank(scan[start:end]) + scan[end:]
    # Only literal booleans and simple, single-assignment preamble flags are handled.
    stack = []
    for m in re.finditer(r"\\(if[a-zA-Z@]*|else|fi)\b", scan):
        if m[1].startswith("if"):
            if scan[max(0, m.start()-8):m.start()].rstrip().endswith(r"\newif"):
                continue
            stack.append([m, None])
        elif m[1] == "else" and stack:
            stack[-1][1] = m
        elif m[1] == "fi" and stack:
            test, alt = stack.pop()
            flags = {"iftrue": True, "iffalse": False, **(switches or {})}
            if test[1] not in flags:
                continue
            i = (alt or m).end() if flags[test[1]] else test.end()
            j = m.start() if flags[test[1]] else (alt or m).start()
            if j > i:
                source = source[:i] + blank(source[i:j]) + source[j:]
                scan = scan[:i] + blank(scan[i:j]) + scan[j:]
    return source, scan


INCLUDE = re.compile(
    r"\\(?P<stop>endinput\b|end\s*\{document\})|"
    r"\\(?P<cmd>input|include|includeonly|subfile|(?:sub)?(?:import|includefrom|inputfrom))\b\*?\s*"
    r"(?:(?:\{(?P<braced>[^{}]*)\})|(?P<plain>[^\\\s{}]+))?")


def expand(files, entry, notes):
    """Expand literal input at its call site, preserving repeated files and cross-file blocks."""
    used = Counter()
    lines, masks, loc = [], [], []
    base = posixpath.dirname(entry)
    only = None
    seen_bytes = 0
    prepared = {}
    preamble = re.sub(r"(?<!\\)%.*", "", files[entry]).split(r"\begin{document}", 1)[0]
    flags = {}
    for flag in re.findall(r"\\newif\s*\\if([a-zA-Z]+)\b", preamble):
        assignments = re.findall(rf"\\{flag}(true|false)\b", preamble)
        if len(assignments) == 1 and not re.search(rf"\\if{flag}\b", preamble.split(
                "\\" + flag + assignments[0], 1)[0].replace("\\newif\\if" + flag, "")):
            flags["if" + flag] = assignments[0] == "true"
    if flags:
        notes.append("inferred preamble switches " + str(flags) + "; compare variants with the pinned PDF")
    prepared[entry] = clean(files[entry], flags)
    active = prepared[entry][0].split(r"\begin{document}", 1)[0]
    # Common conference/full-version idiom: a delimited macro with an empty replacement.
    dropped = re.findall(r"\\def\\([a-zA-Z]+)#1\\([a-zA-Z]+)\s*\{\s*\}", active)
    if dropped:
        notes.append("empty delimited macros skipped: " + ", ".join(x for x, _ in dropped))

    def visit(name, chain, import_dir="", subfile=False):
        nonlocal only, seen_bytes
        if name in chain or len(chain) >= 70:
            notes.append(f"cycle/depth: {' -> '.join(chain + [name])}")
            return
        seen_bytes += len(files[name])
        if seen_bytes > 16_000_000 or sum(used.values()) > 3000:
            raise ValueError("include expansion too large; narrow the source tree")
        used[name] += 1
        if name not in prepared:
            prepared[name] = clean(files[name], flags)
        source, scan = prepared[name]
        starts = line_starts(source)
        for first, last in dropped:
            for hit in re.finditer(rf"(?m)^[ \t]*\\{first}\b[\s\S]*?\\{last}\b", scan):
                source = source[:hit.start()] + blank(hit[0]) + source[hit.end():]
                scan = scan[:hit.start()] + blank(hit[0]) + scan[hit.end():]

        def append(i, j):
            if j <= i:
                return
            first = bisect_right(starts, i)
            raw = source[i:j].split("\n")
            view = scan[i:j].split("\n")
            if raw[-1] == "":
                raw.pop()
            for n, line in enumerate(raw):
                if not line.strip() and (not lines or not lines[-1]):
                    continue
                lines.append(line.rstrip())
                masks.append(view[n][:len(lines[-1])])
                loc.append((name, first + n))

        begin = re.search(r"\\begin\s*\{document\}", scan) if subfile else None
        pos = begin.end() if begin else 0
        for m in INCLUDE.finditer(scan):
            if m.start() < pos:
                continue
            if m["stop"]:
                append(pos, m.start() if m["stop"] == "endinput" or subfile else m.end())
                return
            cmd = m["cmd"]
            token = (m["braced"] or m["plain"] or "").strip().strip('"')
            end = m.end()
            if cmd == "includeonly":
                only = {item.strip().removesuffix(".tex") for item in token.split(",")}
                continue
            if cmd == "include" and only is not None and token.removesuffix(".tex") not in only:
                notes.append(f"{name}: includeonly excluded {token}")
                continue
            folder = import_dir
            if cmd not in ("input", "include", "subfile"):
                folder = posixpath.join(import_dir if cmd.startswith("sub") else base, token)
                token, end = group(scan, end)
            location = f"{name}:{bisect_right(starts, m.start())}"
            if not token or any(x in token for x in ("\\", "#", "$")):
                notes.append(f"{location}: dynamic or unsupported \\{cmd} {token}")
                continue
            choices = []
            for directory in dict.fromkeys([folder or base, base, posixpath.dirname(name)]):
                candidate = posixpath.normpath(posixpath.join(directory, token))
                for key in (candidate, candidate + ".tex"):
                    if key in files and key not in choices:
                        choices.append(key)
            if not choices:
                notes.append(f"{location}: missing {token} (\\{cmd})")
                continue
            if len(choices) > 1:
                notes.append(f"{location}: using {choices[0]}, also found {', '.join(choices[1:])}")
            append(pos, m.start())
            visit(choices[0], chain + [name], folder, cmd == "subfile")
            pos = end
        append(pos, len(source))

    visit(entry, [])
    if not lines:
        raise ValueError(f"{entry}: no readable source lines")
    return "\n".join(lines), "\n".join(masks), loc, used


ALIASES = {"thm": "theorem", "lem": "lemma", "defn": "definition", "def": "definition",
           "cor": "corollary", "obs": "observation", "ex": "example", "prop": "proposition",
           "conj": "conjecture", "prf": "proof", "proofsketch": "proof", "sketch": "proof",
           "algorithm2e": "algorithm", "figure": "figure", "table": "table"}
RESULTS = set("theorem lemma claim corollary proposition definition observation fact property "
              "invariant assumption hypothesis example remark conjecture problem question open "
              "algorithm proof abstract notation convention construction".split())
OTHER = set("document enumerate itemize description list trivlist compactenum compactitem center "
            "flushleft flushright minipage subfigure tabular tabularx longtable wrapfigure array "
            "split gather gathered aligned align alignat equation eqnarray multline displaymath "
            "math cases matrix pmatrix bmatrix vmatrix smallmatrix alignedat tikzpicture scope "
            "samepage subtable ieeeeqnarray titlepage ccsxml listing "
            "pgfonlayer pgfinterruptboundingbox axis picture algorithmic algorithmicx quote quotation "
            "small footnotesize scriptsize tiny lrbox tcolorbox mdframed thebibliography keywords "
            "acks acknowledgment acknowledgments multicols subequations".split())
LEVEL = {"part": 0, "chapter": 1, "section": 2, "subsection": 3, "subsubsection": 4,
         "paragraph": 5, "subparagraph": 6}
EVENT = re.compile(r"\\(?:(?P<heading>part|chapter|(?:sub){0,2}section|(?:sub)?paragraph)\b\*?"
                   r"|(?P<op>begin|end)\s*\{(?P<env>[^{}\n]+)\})")
LABEL = re.compile(r"\\label\s*\{([^{}\n]+)\}")
REF = re.compile(r"\\(?:[cC]ref|[aA]utoref|[pP]ageref|eqref|[vV]ref|ref|nameref|labelcref|"
                 r"crefrange|Crefrange)\*?\s*\{([^{}]+)\}|\\hyperref\s*\[([^\]]+)\]")
MANUAL = re.compile(r"(?im)^[ \t]*(?:\\noindent\s*)?(?:\{?\\(?:em|it|bf|textit|textbf|emph)\b[ {]*)?"
                    r"Proof(?: of [^.\n]{1,100})?[.:]")


def refs(text):
    return [(label.strip(), m.start()) for m in REF.finditer(text)
            for label in (m[1] or m[2]).split(",")]


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().replace("~", " ").split())


def header(text, block):
    if block.get("title"):
        return block["title"]
    body = text[block["start"]:block["end"]]
    body = re.sub(r"\\begin\{restatable\*?\}\s*\{[^}]*\}\s*\{[^}]*\}", "", body)
    return compact(re.sub(r"\\(?:begin|end|label)\s*\{[^}]*\}", "", body), 100)


PREFIX = {
    "abstract": "A", "section": "S", "proof": "P", "lemma": "L", "theorem": "T", "definition": "D",
    "corollary": "C", "claim": "CL", "proposition": "PR", "observation": "O", "algorithm": "ALG",
    "remark": "R", "example": "EX", "fact": "F", "figure": "FIG", "table": "TAB", "property": "PROP",
    "conjecture": "CJ", "problem": "Q", "invariant": "I", "assumption": "AS", "notation": "N",
}


def assign_blocks(blocks, doc):
    """Give every block a document-order ID. Names and page numbers remain separate."""
    blocks.sort(key=lambda b: (b["start"], -b["end"]))
    counts = Counter()
    sections = []
    for block in blocks:
        kind = block["kind"]
        prefix = "H" if block.get("level", 0) >= 5 else PREFIX.get(kind, "X")
        counts[prefix] += 1
        block["id"] = prefix + str(counts[prefix])
        if kind == "section":
            while sections and sections[-1]["level"] >= block["level"]:
                sections.pop()["end"] = block["start"]
            sections.append(block)
    doc["blocks"] = blocks
    for name, positions in doc["labels"].items():
        if len(positions) > 1:
            doc["notes"].append(f"duplicate label {name}")
        for pos in positions:
            b = enclosing(doc, pos)
            if b and (b["kind"] != "section" or pos - b["start"] < 160):
                b.setdefault("labels", []).append(name)


def enclosing(doc, pos):
    return min((b for b in doc["blocks"] if b["start"] <= pos < b["end"]),
               key=lambda b: b["end"] - b["start"], default=None)


def link_proofs(doc, scan):
    """Report evidence for a link; adjacency is a lead, never a proof of attribution."""
    blocks = doc["blocks"]
    repeated = {b["repeat"]: b for b in blocks if b.get("repeat")}
    for i, proof in enumerate(blocks):
        if proof["kind"] != "proof":
            continue
        matches = []
        title = proof.get("title", "")
        for label, _ in refs(title):
            for pos in doc["labels"].get(label, []):
                owner = enclosing(doc, pos)
                if owner and owner != proof:
                    matches.append((owner, "heading ref"))
        for kind, number in re.findall(r"(?i)\b(lemma|theorem|proposition|claim|corollary)\s+(\d+(?:\.\d+)*)", title):
            matches.extend((b, "printed heading") for b in blocks
                           if b.get("number") == number and b["kind"] == kind.lower())
        before = scan[max(0, proof["start"]-300):proof["start"]]
        call = re.search(r"\\([A-Za-z]+)\*\s*$", before)
        if call and call[1] in repeated:
            matches.append((repeated[call[1]], "restatement"))
        if not matches and i and not re.search(r"\bproof\s+of\b", title, re.I):
            prev = blocks[i-1]
            gap = scan[prev["end"]:proof["start"]]
            if prev["kind"] not in ("section", "proof", "abstract", "figure", "table") and (
                    prev["end"] <= proof["start"] and
                    (not gap.strip() or re.fullmatch(r"(?:\s|\\(?:smallskip|medskip|bigskip|noindent|par)\b)*", gap))):
                matches.append((prev, "adjacent"))
        for b, reason in matches:
            b.setdefault("proofs", {})[proof["id"]] = reason
            proof.setdefault("for", {})[b["id"]] = reason


def parse_tex(files, entry, notes):
    text, scan, loc, used = expand(files, entry, notes)
    start = re.search(r"\\begin\s*\{document\}", scan)
    body = start.end() if start else 0
    labels = defaultdict(list)
    macros = defaultdict(list)
    for m in LABEL.finditer(scan, body):
        labels[m[1].strip()].append(m.start())
    for m in MACRO.finditer(scan):
        macros[m[1]].append(m.start())
    doc = dict(entry=entry, mode="tex", files=files, used=used, text=text, loc=loc, notes=notes,
               labels=labels, macros=macros, refs=refs(scan), body=body)
    types = {x: x for x in RESULTS}
    types.update(ALIASES)
    declarations = re.finditer(r"\\newtheorem\*?\s*\{(\w+)\}\s*(?:\[[^\]]+\]\s*)?\{([^{}]+)\}", scan)
    for d in declarations:
        key, kind = d[1].lower(), d[2].lower().strip()
        types[key] = "theorem" if re.search(r"\btheorem\b", kind) else (
            kind if kind.isalpha() else types.get(key, key))
    for d in re.finditer(r"\\declaretheorem\s*(?:\[[^\]]*\]\s*)?\{(\w+)\}", scan):
        types.setdefault(d[1].lower(), d[1].lower())
    blocks = []
    stacks = defaultdict(list)
    unknown = Counter()
    starts = line_starts(text)

    def where(pos):
        name, n = loc[bisect_right(starts, pos)-1]
        return f"{name}:{n}"

    for m in EVENT.finditer(scan):
        if m.start() < body and m["env"] != "abstract":
            continue
        if m["heading"]:
            _, pos = group(scan, m.end(), "[]")
            title, _ = group(scan, pos)
            if not title:
                notes.append(f"{where(m.start())}: empty or unsupported heading")
            blocks.append(dict(start=m.start(), end=len(text), kind="section",
                               level=LEVEL[m["heading"]], title=compact(title or "(untitled)", 200)))
            continue
        name = m["env"]
        key = name.lower().rstrip("*")
        if m["op"] == "end":
            if stacks[name]:
                b = stacks[name].pop()
                b["end"] = m.end()
                if b["kind"] in ("figure", "table", "algorithm"):
                    captions = []
                    part = scan[b["start"]:b["end"]]
                    for caption in re.finditer(r"\\caption\*?\b", part):
                        _, pos = group(part, caption.end(), "[]")
                        value, _ = group(part, pos)
                        if value:
                            captions.append(" ".join(value.split()))
                    if captions:
                        b["title"] = compact(captions[-1])
                        b["captions"] = captions
                blocks.append(b)
            elif key in types and key != "document":
                notes.append(f"{where(m.start())}: unmatched end {name}")
            continue
        title, pos = group(scan, m.end(), "[]")
        repeat = ""
        if key == "restatable":
            key, pos = group(scan, pos)
            repeat, pos = group(scan, pos)
            key = key.lower()
        if key.endswith("rep") and key[:-3] in types:
            key = key[:-3]
        kind = types.get(key)
        if not kind:
            if key not in OTHER:
                unknown[key] += 1
            continue
        b = dict(start=m.start(), kind=kind, title=compact(title, 160))
        if repeat:
            b["repeat"] = repeat
        stacks[name].append(b)
    for name, stack in stacks.items():
        for b in stack:
            notes.append(f"{where(b['start'])}: unclosed {name}; use file:line")
    for m in re.finditer(r"\\abstract\s*(?=\{)", scan):
        body_text, stop = group(scan, m.end())
        if body_text and not any(b["start"] <= m.start() < b["end"] for b in blocks if b["kind"] == "abstract"):
            blocks.append(dict(start=m.start(), end=stop, kind="abstract"))
    if not any(b["kind"] == "abstract" for b in blocks):
        # Some masters just input prose from abstract.tex, with no abstract environment.
        lines = [i for i, (name, _) in enumerate(loc) if name != entry and
                 re.search(r"(?:^|[./_-])abstract\.tex$", name, re.I)]
        if lines:
            i = lines[0]
            stop = next((j for j in range(i+1, len(loc)) if loc[j][0] != loc[i][0]), len(loc))
            blocks.append(dict(start=starts[i], end=starts[stop] if stop < len(loc) else len(text),
                               kind="abstract", inferred=True, title="inferred from " + loc[i][0]))
    if unknown:
        notes.append("unclassified environments (searchable): " + ", ".join(sorted(unknown)))
    if not any(b["kind"] == "section" for b in blocks):
        notes.append("no recognized section headings; try body or search")
    # Some authors write proofs as prose, sometimes with a commented-out proof environment.
    boundaries = sorted(b["start"] for b in blocks)
    for m in MANUAL.finditer(scan, body):
        if any(b["kind"] == "proof" and b["start"] <= m.start() < b["end"] for b in blocks):
            continue
        j = bisect_right(boundaries, m.start())
        end = boundaries[j] if j < len(boundaries) else len(text)
        marker = re.search(r"\\(?:qed|hfill\s*\$?\\(?:square|blacksquare))\b", scan[m.end():end])
        blocks.append(dict(start=m.start(), end=m.end()+marker.end() if marker else end,
                           kind="proof", title=compact(m[0]), inferred=True))
    if re.search(r"\\(?:if[a-zA-Z@]+|if)\b(?!\w)", re.sub(r"\\if(?:true|false)\b", "", scan[body:])):
        notes.append("conditional TeX: possible alternate branches; compare PDF")
    assign_blocks(blocks, doc)
    link_proofs(doc, scan)
    missing = {label for label, _ in doc["refs"] if label not in labels}
    if missing:
        notes.append(f"{len(missing)} unresolved refs: " + ", ".join(sorted(missing)[:10]))
    return doc


PRINTED = re.compile(
    r"^(Lemma|Theorem|Corollary|Definition|Claim|Proposition|Observation|Fact|Example|Remark|"
    r"Property|Conjecture|Problem|Algorithm|Figure|Table|Open Problem)\s+([A-Z]?\d+(?:\.\d+)*|[A-Z]\.\d+)"
    r"(?!\.\d)(?:[.:—–]|[ ]*\(|\s+(?=(?-i:[A-Z]))|$)", re.I)
HEADING = re.compile(r"^(\d+(?:\.\d+)*|[A-Z](?:\.\d+)*)\.?\s+([A-Z][^.;]{1,95})$")
FRONT = re.compile(r"^(?:introduction|overview|technical overview|preliminaries|conclusions?|"
                   r"background|references|appendix|our (?:results|techniques|contributions))$", re.I)
PAGE_MARK = re.compile(r"(?im)^[ \t]*(?:\[PDF page (\d+)\]|[-=]+\s*(?:PDF )?Page (\d+)\s*[-=]+)[ \t]*$")


def parse_text(entry, text, notes, pdf):
    """Treat printed headings, statement boundaries and proof associations as candidates."""
    raw = text.replace("\r\n", "\n").replace("\r", "\n")
    markers = list(PAGE_MARK.finditer(raw))
    if markers and not pdf:
        chunks = [(int(m[1] or m[2]), raw[m.end():markers[i+1].start() if i+1 < len(markers) else None])
                  for i, m in enumerate(markers)]
        if raw[:markers[0].start()].strip():
            chunks.insert(0, (0, raw[:markers[0].start()]))
    elif "\f" in raw or pdf:
        chunks = list(enumerate(raw.removesuffix("\f").split("\f"), 1))
    else:
        chunks = [(0, raw)]
        notes.append("no page markers; using text line numbers only")
    lines, loc = [], []
    for page, chunk in chunks:
        if not chunk.strip():
            notes.append(f"page {page}: no text; check source or verified OCR")
        for n, line in enumerate(chunk.strip("\n").split("\n"), 1):
            lines.append(line.rstrip())
            loc.append((f"p.{page}" if page else entry, n))
    text = "\n".join(lines)
    if not text.strip():
        raise ValueError("no text extracted; supply source or verified OCR")
    doc = dict(entry=entry, mode="pdf" if pdf else "text", text=text, loc=loc, notes=notes,
               files={entry: raw}, used={entry: 1}, labels={}, refs=[], macros={}, body=0)
    blocks = []
    for i, (line, start) in enumerate(zip(lines, line_starts(text))):
        s = line.strip()
        if not s or re.search(r"\.{3,}|(?:\.\s){4,}|\s{5,}\d+\s*$", s):
            continue
        heading = HEADING.match(s)
        result = PRINTED.match(s)
        b = dict(start=start, end=len(text), title=compact(s), inferred=True)
        if re.match(r"^Abstract\b", s, re.I) and i < 120:
            b.update(kind="abstract")
        elif heading or FRONT.fullmatch(s):
            if heading and len(heading[1]) == 1 and heading[1].isalpha() and not re.match(r"^[A-Z]\s{2,}", s):
                continue
            if heading and pdf:
                # Layout extraction preserves gaps. Avoid diagram labels, footnotes
                # and lists of numbered pseudocode steps interrupting a proof.
                if re.search(r"\s{18}", s):
                    continue
                if heading[1].isdigit() and loc[i][1] > 1:
                    prev = lines[i-1].strip()
                    following = lines[i+1].strip() if i+1 < len(lines) else ""
                    if prev and not prev.isdigit() and (
                            re.match(r"^\d+\.? \S", s) or re.match(r"^\d+\s", prev + " ")
                            or following.startswith(str(int(heading[1]) + 1) + " ")
                            or re.search(r"←|//|[∈∪∩]", s)):
                        continue
            b.update(kind="section", level=2 + (heading[1].count(".") if heading else 0))
            if heading:
                b["number"] = heading[1]
        elif result and (result.end() < len(s) or result[0][-1] in ".:" or len(line) - len(s) < 16):
            b.update(kind=result[1].lower(), number=result[2])
        elif re.match(r"^Proof(?:[.:]|\s+of\b)", s, re.I):
            b.update(kind="proof", title=re.split(r"[.:](?:\s|$)", s, 1)[0])
        else:
            continue
        if blocks and blocks[-1]["kind"] != "section":
            blocks[-1]["end"] = start
        blocks.append(b)
    if not blocks:
        notes.append("no recognizable structure; use body, page numbers or search")
    assign_blocks(blocks, doc)
    link_proofs(doc, text)
    return doc
