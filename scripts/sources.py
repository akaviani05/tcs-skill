"""Discover local papers, read author archives without extracting them, and cache indexes."""

import gzip
from difflib import get_close_matches
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
from urllib.parse import unquote

from structure import parse_tex, parse_text


ARCHIVES = (".src.tar.gz", ".tar.gz", ".src.gz", ".tex.gz", ".tgz", ".tar", ".zip", ".gz")
DOCUMENTS = ARCHIVES + (".tex", ".pdf", ".txt")
INPUTS = (".tex", ".ltx", ".sty", ".cls", ".def", ".inc", ".tikz", ".pdf_t",
          ".pgf", ".texi", ".bbl", ".cfg", ".txt")
MAX_BYTES = 48 * 1024 * 1024
CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "tcs" / "navigation"
HERE = Path(__file__).resolve().parent
VERSION = hashlib.sha256((HERE / "structure.py").read_bytes() + Path(__file__).read_bytes()).digest()


def suffix(path):
    return next((ext for ext in DOCUMENTS if path.name.lower().endswith(ext)), "")


def stem(path):
    ext = suffix(path)
    return path.name[:-len(ext)] if ext else path.name


def discovery_base():
    here = Path.cwd()
    return next((p for p in (here, *here.parents) if (p / "literature/sources").is_dir()
                 or (p / "report/README.md").is_file()), here)


def master(text):
    return bool(re.search(r"\\begin\s*\{document\}", re.sub(r"(?<!\\)%.*", "", text)))


@lru_cache(maxsize=1)  # One register per CLI invocation, including batch PDF lookups.
def register_links(root):
    """Read keyword targets, provenance-only collections and explicit companion PDFs."""
    register = root / "LITERATURE.md"
    names, collections, pdfs = {}, set(), {}
    if register.is_file():
        fence = collection = False
        paper = None
        for line in register.read_text(encoding="utf-8").splitlines():
            if re.match(r"\s*(```|~~~)", line):
                fence = not fence
            if fence:
                continue
            if line.startswith("## "):
                collection = line.strip() == "## Repository collections"
            if line.startswith(("## ", "### ")):
                paper = None
            for label, dest in re.findall(r"\[([^]]+)\]\(([^)]+)\)", line):
                relative = unquote(dest.strip("<>").partition("#")[0]).removeprefix("./")
                if not relative.startswith("literature/sources/") or ".." in Path(relative).parts:
                    continue
                relative = str(Path(relative))
                if collection and line.startswith(("### ", "- [")):
                    collections.add(relative)
                if re.fullmatch(r"`[a-z][a-z0-9]*(?:-[a-z0-9]+)*`", label):
                    names.setdefault(relative, set()).add(label[1:-1])
                    if line.startswith("### "):
                        paper = root / relative
                elif paper and label == "PDF" and relative.lower().endswith(".pdf"):
                    pdfs[paper] = root / relative
    return names, collections, pdfs


def paper_names(root):
    return register_links(root)[0]


def catalog(root, include_collections=False):
    """Loose directories are one paper unless the register names individual documents inside."""
    entries = {}
    names, collections, pdfs = register_links(root)
    companions = set(pdfs.values())
    containers = {Path(rel).parts[2] for rel in names if len(Path(rel).parts) > 3}
    for folder in (root / "literature/sources", root / "report"):
        groups = {}
        if not folder.is_dir():
            continue
        for path in sorted(folder.iterdir()):
            if path.name.startswith("."):
                continue
            if path in companions and str(path.relative_to(root)) not in names:
                continue
            if path.is_dir():
                if (folder.name == "sources" and path.name not in containers
                        and any(path.rglob("*.tex"))):
                    groups.setdefault(path.name, []).append(path)
                continue
            ext = suffix(path)
            if not ext or not path.is_file():
                continue
            if ext == ".tex" and not master(path.read_text(errors="replace")):
                continue
            groups.setdefault(stem(path), []).append(path)
        for key, paths in groups.items():
            def priority(p):
                if p.is_dir():
                    return 2
                return {".tex": 1, ".pdf": 3 if shutil.which("pdftotext") else 5,
                        ".txt": 4}.get(suffix(p), 0)
            order = sorted(paths, key=priority)
            # Never merge two different archives or two papers sharing a short name.
            chosen = [p for p in order if priority(p) == priority(order[0])]
            for path in chosen:
                relative = str(path.relative_to(root))
                choices = names.get(relative, set())
                entries[relative] = (next(iter(choices)) if len(choices) == 1 else key, path)
    for relative, choices in names.items():
        path = root / relative
        if len(Path(relative).parts) <= 3:
            continue
        if path.is_dir() or (path.is_file() and suffix(path) and
                             (suffix(path) != ".tex" or master(path.read_text(errors="replace")))):
            entries[relative] = (next(iter(choices)) if len(choices) == 1 else stem(path), path)
    for relative in sorted(collections):
        path = root / relative
        if include_collections and path.exists():
            choices = names.get(relative, set())
            entries[relative] = (next(iter(choices)) if len(choices) == 1 else stem(path), path)
        else:
            entries.pop(relative, None)
    return entries


def titles(root):
    register = root / "LITERATURE.md"
    if not register.is_file():
        return {}
    return dict(re.findall(r"^### \[`([^`]+)`\]\([^)]+\) — (.+)$",
                           register.read_text(encoding="utf-8"), re.M))


def resolve(name, root):
    path = Path(name).expanduser()
    if path.exists():
        # Keep the catalog path for sibling PDFs, including symlinked masters.
        return Path(os.path.abspath(path))
    items = catalog(root, include_collections=True)
    candidates = [(relative, key.casefold(), p) for relative, (key, p) in items.items()]
    q = name.casefold()
    for matches in ([a for a in candidates if a[1] == q],
                    [a for a in candidates if a[2].name.casefold() == q or stem(a[2]).casefold() == q],
                    [a for a in candidates if a[1].startswith(q) or a[2].name.casefold().startswith(q)],
                    [a for a in candidates if q in a[1] or q in a[2].name.casefold()]):
        if len(matches) == 1:
            return matches[0][2]
        if matches:
            choices = [items[rel][0] for rel, _, _ in matches]
            if len(set(choices)) != len(choices):
                choices = [rel for rel, _, _ in matches]
            more = f"; {shlex.join(['tcs', 'list', name])} for all" if len(matches) > 6 else ""
            raise ValueError(f"ambiguous {name!r}; choose " + ", ".join(choices[:6]) + more)
    similar = get_close_matches(q, [key for key, _ in items.values()], n=3)
    hint = "similar: " + ", ".join(similar) if similar else "try `tcs list` or give a file path"
    raise ValueError(f"no paper {name!r}; {hint}")


def companion(path):
    if not path.is_dir() and suffix(path) == ".pdf":
        return path
    pdf = register_links(discovery_base())[2].get(path)
    if not pdf:
        pdf = path.with_name((path.name if path.is_dir() else stem(path)) + ".pdf")
    if not pdf.is_file():
        raise ValueError(f"no companion {pdf.name}; pass a PDF path, or use outline and source IDs")
    return pdf


def decode(data, name, notes):
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        notes.append(f"{name}: non-UTF-8; trying Latin-1, check symbols")
        return data.decode("latin-1")


class LooseMaster(dict):
    """For an explicit .tex file, load just its inputs, not every sibling paper."""

    def __init__(self, path, notes):
        super().__init__()
        self.root, self.notes = path.parent, notes
        self.probes = {}
        self.size = 0

    def __contains__(self, key):
        return self.probe(key) is not None

    def probe(self, key):
        if key in self.probes:
            return self.probes[key]
        if len(self.probes) > 5000:
            raise ValueError("too many include paths")
        self.probes[key] = None
        p = self.root / key
        if Path(key).is_absolute() or ".." in Path(key).parts:
            return None
        if not p.is_file() or not p.resolve().is_relative_to(self.root):
            return None
        self.size += p.stat().st_size
        if self.size > MAX_BYTES:
            raise ValueError("source tree too large")
        data = p.read_bytes()
        self.probes[key] = hashlib.sha256(data).hexdigest()
        self[key] = decode(data, key, self.notes).replace("\r\n", "\n").replace("\r", "\n")
        return self.probes[key]


def source_files(path, notes):
    """Read only source members. All include resolution stays within this map."""
    files = {}
    size = 0

    def add(name, stream):
        nonlocal size
        key = PurePosixPath(name.replace("\\", "/"))
        if key.is_absolute() or ".." in key.parts or str(key) in files:
            raise ValueError(f"unsafe or duplicate source path: {name}")
        data = stream.read(MAX_BYTES - size + 1)
        size += len(data)
        if size > MAX_BYTES or len(files) >= 5000:
            raise ValueError("too many or too large source files; supply a dedicated source directory")
        files[str(key)] = decode(data, name, notes).replace("\r\n", "\n").replace("\r", "\n")

    def wanted(name):
        p = PurePosixPath(name)
        return not any(x.startswith(".") and x != ".." for x in p.parts) and (
            p.suffix.lower() in INPUTS or not p.suffix)

    if path.is_dir():
        folder = path
        for base, dirs, names in os.walk(folder):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and
                             d not in ("node_modules", "__pycache__", "venv"))
            for name in sorted(names):
                f = Path(base) / name
                if (f.suffix.lower() in INPUTS and not f.is_symlink() and f.is_file()
                        and not name.startswith(".")):
                    with f.open("rb") as stream:
                        add(f.relative_to(folder).as_posix(), stream)
    elif zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            for member in archive.infolist():
                if not member.is_dir() and wanted(member.filename):
                    with archive.open(member) as stream:
                        add(member.filename, stream)
    elif tarfile.is_tarfile(path):
        with tarfile.open(path) as archive:
            for member in archive:
                if member.isfile() and wanted(member.name):
                    with archive.extractfile(member) as stream:
                        add(member.name, stream)
    elif path.suffix == ".gz":
        with gzip.open(path) as stream:
            add(stem(path) + ".tex", stream)
    else:
        raise ValueError(f"unsupported archive: {path.name}")
    return files


class MultipleMasters(ValueError):
    def __init__(self, roots):
        self.roots = sorted(roots)
        super().__init__(f"choose --main ({len(roots)} candidates)")


def choose_main(files, main, notes):
    if main:
        main = str(PurePosixPath(main))
        if main not in files:
            choices = get_close_matches(main, files, n=3)
            hint = "; similar: " + ", ".join(choices) if choices else ""
            raise ValueError(f"missing entry {main}{hint}")
        return main
    roots = [k for k, v in files.items() if k.lower().endswith((".tex", ".ltx")) and master(v)]
    if len(roots) == 1:
        return roots[0]
    top = [k for k in roots if "/" not in k]
    if len(top) == 1:
        notes.append(f"using sole top-level master {top[0]}; other masters: "
                     + ", ".join(k for k in roots if k != top[0]) + "; override with --main")
        return top[0]
    if not roots:
        roots = [k for k in files if k.lower().endswith((".tex", ".ltx"))]
        if len(roots) == 1:
            notes.append("no document environment; reading the sole TeX fragment")
            return roots[0]
    if not roots:
        raise ValueError("no TeX master found; try a specific --main or the PDF")
    raise MultipleMasters(roots)


def load(path, main=None, refresh=False):
    """Revalidate all inputs, including added or modified includes, before reusing a cache."""
    path = path.resolve()
    notes = []
    ext = "" if path.is_dir() else suffix(path)
    inputs = None
    digest = hashlib.sha256(VERSION)
    if ext == ".tex":
        if main and main != path.name:
            raise ValueError("pass a directory or archive with --main, or the desired master directly")
        main = path.name
        inputs = LooseMaster(path, notes)
    elif path.is_dir():
        inputs = source_files(path, notes)
        for key, source in inputs.items():
            digest.update(os.fsencode(key) + b"\0" + hashlib.sha256(source.encode()).digest())
    elif ext in DOCUMENTS:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
    else:
        raise ValueError(f"expected a TeX master, folder, archive, PDF or text, got {path.name}")
    identity = hashlib.sha256(os.fsencode(path) + b"\0" + (main or "").encode()).hexdigest()
    dest = CACHE / (identity + ".json")
    fingerprint = digest.hexdigest()
    if not refresh and dest.is_file():
        try:
            cached = json.loads(dest.read_bytes())
            if cached.get("fingerprint") == fingerprint:
                if ext != ".tex":
                    return cached
                # Revalidate missing and shadowed candidates too: a new file can change resolution.
                if all(inputs.probe(k) == v for k, v in cached["probes"].items()):
                    return cached
                notes.clear()
                inputs = LooseMaster(path, notes)
        except (ValueError, AttributeError):
            pass
    if ext in (".pdf", ".txt"):
        if ext == ".pdf":
            if not shutil.which("pdftotext"):
                raise ValueError("install Poppler pdftotext or supply a page-marked .txt")
            run = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", path, "-"],
                                 capture_output=True)
            if run.stderr:
                notes.append("pdftotext: " + run.stderr.decode(errors="replace").splitlines()[0])
            if run.returncode:
                raise ValueError(f"cannot extract {path.name}: " + "; ".join(notes))
            text = run.stdout.decode(errors="replace")
        else:
            text = decode(path.read_bytes(), path.name, notes)
        doc = parse_text(path.name, text, notes, ext == ".pdf")
    else:
        if inputs is None:
            inputs = source_files(path, notes)
        doc = parse_tex(inputs, choose_main(inputs, main, notes), notes)
        if ext == ".tex":
            doc["probes"] = inputs.probes
    doc.update(path=str(path), fingerprint=fingerprint)
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=CACHE, encoding="utf-8", delete=False) as out:
        json.dump(doc, out, ensure_ascii=False, separators=(",", ":"))
    Path(out.name).replace(dest)
    return doc


SOURCE_ERRORS = (ValueError, OSError, EOFError, tarfile.TarError, zipfile.BadZipFile)
