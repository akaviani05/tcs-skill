"""Offline end-to-end tests, using disposable papers. Run with python3 tests/test_tcs.py."""

import gzip
import io
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tarfile
import tempfile
import unittest
import zipfile


TOOL = Path(__file__).resolve().parents[1] / "scripts/tcs"
PAPER = r"""\documentclass{article}
\input{macros}
\begin{abstract}Abstract in the preamble.\end{abstract}
\begin{document}
\section{Introduction}
\input{parts/intro}
% \input{missing}
\iffalse \input{wrong} \else Active branch.\fi
\begin{verbatim}
\section{Not a heading}\input{example}
\end{verbatim}
\section{Technical \emph{Overview}}
An overview separate from the introduction.
\include{parts/work}
\appendix
\section{Deferred proofs}
\input{proofs}
\end{document}
\input{unused}
"""
INPUTS = {
    "main.tex": PAPER,
    "macros.tex": r"""\newtheorem{tool}{Lemma}
\newcommand{\Val}{V}
\newcommand{\unused}{\input{illustration}}
""",
    "parts/intro.tex": "The argument starts here. A literal \\% is preserved.\n",
    "parts/work.tex": r"""\section{Mechanism}\label{sec:work}
The local standing assumption.
\begin{definition}\label{d:cut}A balanced cut.\end{definition}
\input
 {parts/lemma}
\begin{observation}A useful unreferenced observation.\end{observation}
""",
    "parts/lemma.tex": r"""\begin{tool}[Exchange]\label{l:swap}
If \Val is suitable, the exchange preserves the cut.
\end{tool}
""",
    "proofs.tex": r"""\begin{proof}[Proof of \Cref{l:swap}]
Use \ref{d:cut}. \input{details} This concludes the argument.
\end{proof}
""",
    "details.tex": "The hard direction is the reverse one.",
    "unused.tex": "Obsolete treatment of exchanges.",
}


class Navigation(unittest.TestCase):
    def setUp(self):
        project = tempfile.TemporaryDirectory()
        self.addCleanup(project.cleanup)
        self.root = Path(project.name)
        self.env = {**os.environ, "XDG_CACHE_HOME": str(self.root / ".cache")}
        self.src = self.root / "literature/sources"
        self.src.mkdir(parents=True)

    def cli(self, *args, code=0):
        run = subprocess.run([TOOL, *args], cwd=self.root, env=self.env, text=True,
                             capture_output=True, timeout=40)
        result = run.stdout + run.stderr
        self.assertEqual(code, run.returncode, result[:900])
        return result

    def tar(self, members):
        with tarfile.open(self.src / "1234.56789v2.src.gz", "w:gz") as archive:
            for name, value in members.items():
                info = tarfile.TarInfo(name)
                data = value.encode()
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))

    def test_multiple_inputs_orientation_and_deferred_proof(self):
        self.tar(INPUTS)
        files = self.cli("files", "1234")
        self.assertRegex(files, r"outside\s+1\s+unused\.tex")
        self.assertNotIn("missing", files)
        intro = self.cli("intro", "1234")
        self.assertIn("Abstract in the preamble", intro)
        self.assertIn("Active branch", intro)
        self.assertIn("parts/intro.tex:1", intro)
        self.assertIn("overview separate", intro)
        self.assertNotIn("standing assumption", intro)
        outline = self.cli("outline", "1234", "--in", "sec:work")
        self.assertIn("unreferenced observation", outline)
        self.assertRegex(outline, r"L1\s+Lemma\s+Exchange")
        self.assertNotIn("Not a heading", self.cli("outline", "1234"))
        proof = self.cli("read", "1234", "l:swap", "--proof")
        for expected in ("heading ref", "parts/lemma.tex", "proofs.tex", "details.tex", "concludes"):
            self.assertIn(expected, proof)
        neighbors = self.cli("links", "1234", "l:swap")
        for expected in ("d:cut", "Macros:", "\\Val:2", "unreferenced observation"):
            self.assertIn(expected, neighbors)
        self.assertIn("No linked proof", self.cli("read", "1234", "O1", "--proof"))
        self.assertIn("standing assumption", self.cli("read", "1234", "l:swap", "--around", "4"))
        self.cli("search", "obsolete treatment", "1234", code=1)
        self.assertRegex(self.cli("search", "obsolete treatment", "1234", "--files"),
                         r"unused\.tex\n\s+1\s+Obsolete")
        self.assertIn("Obsolete", self.cli("read", "1234", "unused.tex:1"))

    def test_keywords_abstract_and_typed_ids(self):
        self.tar(INPUTS)
        register = self.root / "LITERATURE.md"
        register.write_text("### [`balanced-cut`](literature/sources/1234.56789v2.src.gz) — A paper\n")
        self.assertIn("balanced-cut", self.cli("list"))
        abstract = self.cli("abstract", "balanced-cut")
        self.assertIn("Abstract in the preamble", abstract)
        self.assertNotIn("Introduction", abstract)
        intro = self.cli("intro", "balanced-cut", "--no-abstract")
        self.assertIn("Technical", intro)
        self.assertNotIn("Abstract in the preamble", intro)
        self.assertIn("l:swap", self.cli("read", "balanced-cut", "L1"))
        self.assertIn("A balanced cut", self.cli("read", "balanced-cut", "D1"))
        self.assertIn("concludes", self.cli("read", "1234", "P1"))
        alternate = self.src / "second.tex"
        alternate.write_text(r"\begin{document}\begin{theorem}Other\end{theorem}\end{document}")
        self.assertIn("Other", self.cli("read", alternate, "T1"))
        self.assertIn("keyword-name", self.cli("check", "--names", code=1))
        with register.open("a") as out:
            out.write("### [`balanced-cut`](literature/sources/second.tex)\n")
        self.assertIn("ambiguous", self.cli("read", "balanced-cut", "L1", code=2))
        self.assertIn("ambiguous", self.cli("check", "--names", code=1))

    def test_batch_naming_and_default_theorem_positions(self):
        self.tar(INPUTS)
        (self.src / "second.tex").write_text(r"""\documentclass{article}
\begin{document}
\section{Opening}
\begin{lemma}A secondary result.\end{lemma}
\begin{theorem}\label{main}A central result.\end{theorem}
\section{Applications}
\end{document}""")
        register = self.root / "LITERATURE.md"
        original = ("`source`: [author archive](literature/sources/1234.56789v2.src.gz), pin v2.\r\n"
                    "Next [TeX](literature/sources/second.tex).\r\n"
                    "```\r\n[TeX](literature/sources/second.tex)\r\n```\r\n")
        register.write_bytes(original.encode())
        self.cli("name", "1234=balanced", "second=balanced", code=2)
        self.assertEqual(register.read_bytes(), original.encode())
        self.cli("name", "1234=balanced", "second=applications")
        expected = original.replace("[author archive]", "[`balanced`]").replace("[TeX]", "[`applications`]", 1)
        self.assertEqual(register.read_bytes(), expected.encode())
        self.cli("name", "second=different", code=2)
        result = self.cli("outline", "applications")
        self.assertEqual(result.count("second.tex"), 1)
        self.assertRegex(result, r"5\s+T1\s+Theorem\s+A central result")
        self.assertLess(result.index("Opening"), result.index("T1"))
        self.assertLess(result.index("T1"), result.index("Applications"))
        self.assertNotIn("L1", result)
        self.assertRegex(self.cli("outline", "applications", "--all"), r"L1\s+Lemma")

    def test_regex_and_context_in_prose(self):
        self.tar(INPUTS)
        out = self.cli("grep", "-i", r"^the local\s+standing (assumption|condition)", "1234", "-A", "1", "--full")
        self.assertIn(r"A balanced cut", out)
        self.assertRegex(out, r"parts/work\.tex\n>\s+2 @\d+")
        self.assertIn("local standing assumption", self.cli("read", "1234", "L1", "-B", "3"))
        raw = self.cli("read", "1234", "parts/work.tex:2:3", "-n")
        self.assertIn("2: The local", raw)
        self.assertNotIn("Mechanism", raw)
        self.assertNotIn("parts/lemma", raw)
        numbered = int(out.split(" @", 1)[1].split()[0])
        chunk = self.cli("read", "1234", f"@{numbered}:{numbered+1}", "-n")
        self.assertIn("The local standing assumption", chunk)
        self.assertIn("A balanced cut", chunk)
        self.assertNotIn("Exchange", chunk)
        self.assertIn("parts/lemma.tex", self.cli("search", r"\\begin\{tool\}", "1234",
                                                 "--regex", "-g", "parts/*.tex", "-l"))
        self.assertIn("invalid regex", self.cli("grep", "[", "1234", code=2))
        self.cli("grep", "EXCHANGE", "1234", code=1)
        self.assertIn("1234", self.cli("grep", "-i", "EXCHANGE", "-l"))

    def test_grep_read_round_trip(self):
        body = ("\\begin{document}\n\\section{Setup}\nStanding assumption.\n"
                "First NEEDLE and needle.\nSecond needle.\nAfterward.\n" + "long " * 1500 +
                "\nLast line.\n\\end{document}")
        self.tar({"topic paper.tex": body})
        (self.root / "LITERATURE.md").write_text("### [`topic`](literature/sources/1234.56789v2.src.gz) — Topic\n")
        out = self.cli("grep", "needle|unused", "-ni", "topic", "-C1")
        self.assertIn("2 matching lines", out)
        self.assertEqual(out.count("topic paper.tex"), 1)
        self.assertNotIn("@", out)
        self.assertRegex(out, r">\s+4\s+S1\s+First")
        self.assertLess(out.index("Standing"), out.index("First"))
        self.assertLess(out.index("Second"), out.index("Afterward"))
        self.assertEqual(out.count("Second"), 1)
        chunk = self.cli("read", "topic", "topic paper.tex:3-8")
        self.assertIn("8: Last line.", chunk)
        self.assertNotIn("--offset", chunk)
        first = self.cli("grep", "-ni", "needle|unused", "topic", "--limit", "1")
        follow = shlex.split(first.splitlines()[-1].split(": ", 1)[1])
        self.assertIn("Second", self.cli(*follow[1:]))
        first = self.cli("read", "topic", "--chars", "80", "topic paper.tex:3-8")
        follow = shlex.split(first.splitlines()[-1].split(": ", 1)[1])
        self.assertIn("--offset 160", self.cli(*follow[1:]))

    def test_compact_search_and_complete_proof_view(self):
        body = r"""\begin{document}
\begin{lemma}[Transfer of criticality]\label{lem:transfer}
The first condition.
\end{lemma}
\begin{proof}
\input{figure}
Here is the actual argument.
\end{proof}
\end{document}"""
        figure = ("\\begin{figure}\n" + "diagram code " * 120 +
                  "\n\\label{fig:criticality}\n\\caption{Panel one.}\n\\end{figure}\n")
        self.tar({"main.tex": body, "figure.tex": figure})
        args = ("grep", "-ni", "criticality", "1234", "-C", "1")
        hits = self.cli(*args)
        self.assertRegex(hits, r"2\s+L1\s+Transfer of criticality\n")
        self.assertRegex(hits, r"3\s+FIG1\s+fig:criticality")
        self.assertNotIn("diagram code", hits)
        self.assertNotIn(r"\begin{lemma}", hits)
        full = self.cli(*args, "--full")
        self.assertEqual(full.count("diagram code"), 120)
        self.assertIn(r"\begin{lemma}[Transfer of criticality]\label{lem:transfer}", full)
        self.assertIn(r"\begin{lemma}", self.cli("grep", "-F", r"\begin{lemma}", "1234"))
        proof = self.cli("read", "1234", "L1", "--proof")
        for expected in ("Panel one.", "figure code omitted", "actual argument", "adjacent", r"\end{proof}"):
            self.assertIn(expected, proof)
        self.assertNotIn("diagram code", proof)
        for selection in (("L1", "--proof", "--full"), ("FIG1",), ("figure.tex:2",), ("@7:8",)):
            self.assertIn("diagram code", self.cli("read", "1234", *selection))

    def test_long_lines_and_cross_file_context(self):
        self.tar({"main.tex": "\\begin{document}\nBefore\n\\input{other}\nAfter\n\\end{document}",
                  "other.tex": "long " * 150 + "distinctive phrase"})
        for command in ("search", "grep"):
            out = self.cli(command, "distinctive phrase", "1234", "-C2")
            self.assertIn("distinctive phrase", out)
            self.assertEqual(out.count("main.tex"), 2)
            self.assertLess(out.index("Before"), out.index("other.tex"))
            self.assertLess(out.index("other.tex"), out.index("After"))
        self.assertIn("distinctive phrase", self.cli("search", "phrase after", "1234"))

    def test_follow_source_lines_without_guessing(self):
        self.tar(INPUTS)
        out = self.cli("grep", "exchange preserves", "1234", "--full")
        joined = re.search(r"@(\d+)\s+L1", out)[0].split()[0]
        for line in ("parts/lemma.tex:2", "lemma.tex:2", joined):
            proof = self.cli("read", "1234", line, "--proof")
            self.assertIn("Possible proof: P1 (heading ref)", proof)
            self.assertIn("The hard direction", proof)
            self.assertIn("proofs.tex:1", self.cli("links", "1234", line))
            exact = self.cli("read", "1234", line, "-C0")
            self.assertIn("exchange preserves", exact)
            self.assertNotIn(r"\end{tool}", exact)
        self.assertIn("no indexed block", self.cli("read", "1234", "unused.tex:1", "--proof", code=2))
        self.assertIn("--in S", self.cli("read", "1234", "parts/work.tex:2", "--proof", code=2))
        self.assertIn("single line", self.cli("read", "1234", "lemma.tex:1-3", "--proof", code=2))
        self.tar({"main.tex": r"\begin{document}\input{a/same}\input{b/same}\input{a/same}\end{document}",
                  "a/same.tex": r"\begin{lemma}First.\end{lemma}",
                  "b/same.tex": r"\begin{lemma}Second.\end{lemma}"})
        self.assertIn("a/same.tex, b/same.tex", self.cli("read", "1234", "same.tex:1", code=2))
        self.assertIn("L1, L3", self.cli("links", "1234", "a/same.tex:1", code=2))

    def test_lookup_and_recovery(self):
        self.tar(INPUTS)
        (self.src / "second.tex").write_text(r"\begin{document}\section{Two}\end{document}")
        (self.root / "LITERATURE.md").write_text(
            "### [`cut-first`](literature/sources/1234.56789v2.src.gz) — First separator paper\n"
            "### [`cut-next`](literature/sources/second.tex) — Another separator paper\n")
        self.assertIn("cut-first", self.cli("list", "separator", "first"))
        ambiguity = self.cli("outline", "cut", code=2)
        for key in ("cut-first", "cut-next"):
            self.assertIn(key, ambiguity)
        self.assertIn("cut-next", self.cli("outline", "cut-nxt", code=2))
        self.assertIn("Exchange", self.cli("outline", "cut-first", "--kind", "lemmas"))
        error = self.cli("read", "cut-first", "L99", code=2)
        self.assertIn("Exchange", self.cli(*shlex.split(error.split("Try tcs ")[1])))
        self.assertIn("No input files", self.cli("grep", "cut", "cut-first", "-g", "absent/*", code=1))
        self.assertIn("tcs files cut-first", self.cli("grep", "cut", "cut-first", "--main", "bad.tex", code=2))
        out = self.cli("grep", "-i", "exchange", "cut-first", "--skip", "80")
        self.assertIn("preserves", self.cli(*shlex.split(out.split("Restart: tcs ")[1])))
        checked = self.cli("check", "--names", "--limit", "1", code=1)
        more = shlex.split(checked.splitlines()[-1].split(": ", 1)[1])
        self.assertIn("--names", more)
        self.assertIn("PREFERENCES.md", self.cli(*more[1:], code=1))

    def test_literal_search_and_file_listing(self):
        self.tar({"main.tex": "\\begin{document}\n\\input{notes}\n\\end{document}",
                  "notes.tex": "a~wrapped\nphrase\nand re-\nconstruction",
                  "unused.tex": "phrase\nphrase"})
        self.assertIn("re-", self.cli("search", "reconstruction", "1234"))
        self.assertIn("phrase", self.cli("search", "a wrapped phrase", "1234"))
        self.assertIn("2 matching files", self.cli("grep", "-l", "phrase", "1234", "--files"))
        result = self.cli("grep", "-l", "phrase", "1234", "-g", "unused*")
        self.assertEqual(result.splitlines()[-1], "unused.tex")
        self.assertIn("entry", self.cli("files", "1234", "--limit", "1"))
        self.assertIn("choose --pdf", self.cli("grep", "phrase", "1234", "--files", "--pdf", code=2))

    def test_unmarked_abstract_and_explicit_figure_shortcut(self):
        folder = self.src / "book"
        folder.mkdir()
        (folder / "main.tex").write_text(r"""\begin{document}
\input{abstract}
\section{Introduction}
\begin{figure}
""" + "diagram code " * 120 + r"""
\caption{A {nested} caption.}
\end{figure}
Surrounding discussion.
\end{document}""")
        (folder / "abstract.tex").write_text("The opening synopsis.")
        self.assertIn("opening synopsis", self.cli("abstract", "book"))
        intro = self.cli("intro", "book")
        self.assertIn("figure code omitted", intro)
        self.assertIn("nested", intro)
        self.assertIn("Surrounding discussion", intro)
        self.assertIn("diagram code", self.cli("read", "book", "FIG1"))
        self.assertIn("diagram code", self.cli("intro", "book", "--full"))

    def test_cache_includes_absent_files_and_loose_inputs_only(self):
        main = self.src / "master.tex"
        main.write_text(r"\begin{document}\input{part}\end{document}")
        (self.src / "other.tex").write_text("Separate work.")
        self.assertIn("missing part", self.cli("files", main))
        (self.src / "part.tex").write_text(r"\section{One} The original claim.")
        self.assertIn("original claim", self.cli("read", main, "S1"))
        (self.src / "part.tex").write_text(r"\section{Two} The modified claim.")
        self.assertIn("modified claim", self.cli("read", main, "S1"))
        self.assertNotIn("other.tex", self.cli("files", main))
        (self.src / "part.tex").unlink()
        self.assertIn("missing part", self.cli("files", main))

    def test_unpacked_imports_cycles_and_subfiles(self):
        folder = self.src / "book"
        (folder / "sec").mkdir(parents=True)
        (folder / "main.tex").write_text(r"""\begin{document}
\includeonly{keep}
\section{One}\import{sec/}{intro}\include{omit}\include{keep}
\subfile{sec/sub}\input{\dynamic}
\end{document}""")
        (folder / "sec/intro.tex").write_text(r"\subimport{../}{one}\input{intro}")
        (folder / "sec/sub.tex").write_text(r"\documentclass{book}Hidden\begin{document}Nested\end{document}")
        (folder / "one.tex").write_text("Included note")
        (folder / "keep.tex").write_text("Kept")
        (folder / "omit.tex").write_text("Excluded")
        result = self.cli("read", "book", "S1", "--main", "main.tex")
        for text in ("Included note", "Nested", "Kept"):
            self.assertIn(text, result)
        for text in ("Hidden", "Excluded"):
            self.assertNotIn(text, result)
        notices = self.cli("files", "book", "--main", "main.tex")
        for text in ("cycle/depth", "includeonly", "dynamic"):
            self.assertIn(text, notices)

    def test_ambiguity_and_unsafe_members(self):
        with zipfile.ZipFile(self.src / "alternate.zip", "w") as archive:
            for name in ("early.tex", "late.tex"):
                archive.writestr(name, r"\begin{document}\section{Version}" + name + r"\end{document}")
        self.assertIn("choose --main", self.cli("outline", "alternate", code=2))
        menu = self.cli("files", "alternate", "--limit", "1")
        self.assertIn("tcs files alternate --limit 1 --skip 1", menu)
        self.assertIn("Version", self.cli(*shlex.split(menu.splitlines()[1])[1:]))
        self.assertIn("late.tex", self.cli("read", "alternate", "S1", "--main", "late.tex"))
        self.tar({"../escape.tex": "untrusted"})
        self.assertIn("unsafe", self.cli("index", "1234", code=1))
        self.assertFalse((self.root / "literature/escape.tex").exists())

    def test_single_gzip_manual_proof_and_limits(self):
        source = (r"\begin{document}\begin{lemma}\label{l}Short result.\end{lemma}" +
                  "\n" + r"\noindent{\em Proof.} " + "local argument " * 300 +
                  r"terminal step.\qed Extra material.\end{document}")
        (self.src / "one.src.gz").write_bytes(gzip.compress(source.encode()))
        out = self.cli("read", "one", "l", "--proof", "--chars", "400")
        self.assertLess(len(out), 950)
        self.assertIn("inferred", out)
        self.assertIn("--offset 400", out)
        tail = self.cli("read", "one", "l", "--proof", "--offset", "4400")
        self.assertIn("terminal step", tail)
        self.assertNotIn("Extra material", tail)
        self.assertIn("1 matching line", self.cli("search", "argument", "--limit", "2"))
        self.assertIn("no companion", self.cli("read", "one", "lemma:1", code=2))

    def test_text_pagination_and_duplicate_printed_results(self):
        text = self.src / "notes.txt"
        text.write_text("[PDF page 5]\n1   Introduction\nA simple idea.\n[PDF page 6]\n"
                        "2   Proofs\nLemma 4.2. A technical argu-\nment works.\nProof. Check it.\n"
                        "[PDF page 8]\nLemma 4.2. Another statement.\n")
        self.assertIn("p.6", self.cli("search", "technical argument", text))
        self.assertIn("multiple printed", self.cli("read", text, "lemma:4.2", code=2))
        self.assertIn("Another statement", self.cli("read", text, "page:8"))
        self.assertIn("p.8 @", self.cli("read", text, "page:last"))
        self.assertIn("Introduction", self.cli("read", text, "page:first"))
        self.assertIn("5, 6, 8", self.cli("read", text, "page:4", code=2))
        self.assertNotIn("Proofs", self.cli("intro", text))
        text.write_text("A page.\fAnother page.")
        self.assertIn("Another page", self.cli("read", text, "page:2"))
        text.write_text("Plain prose with no markers.")
        self.assertIn("no page markers", self.cli("intro", text))
        self.cli("read", text, "page:1", code=2)

    @unittest.skipUnless(shutil.which("texbuild"), "requires texbuild, TeX and Poppler")
    def test_printed_locator_uses_pdf_not_source_order(self):
        main = self.src / "paper.tex"
        main.write_text(r"""\documentclass{article}
\newtheorem{lemma}{Lemma}
\begin{document}
\setcounter{lemma}{12}
\begin{lemma}\label{one}Every selected vertex has a unique blue neighbor.\end{lemma}
\end{document}""")
        subprocess.run(["texbuild", "build", main], check=True, env=self.env, capture_output=True)
        result = self.cli("read", "paper", "lemma:13")
        self.assertIn("Possible TeX matches", result)
        self.assertIn("Lemma 13", result)
        self.assertIn("p.1", result)
        self.assertIn("tcs links paper L1", self.cli("links", "paper", "lemma:13"))
        self.assertIn("Lemma 13", self.cli("read", "paper", "page:last"))
        self.cli("read", "paper", "lemma:1", code=2)
        self.assertIn("Indexed 1/1", self.cli("index"))
        nested = self.src / "snapshot/build/main.tex"
        nested.parent.mkdir(parents=True)
        main.rename(nested)
        (self.root / "LITERATURE.md").write_text(
            "### [`nested`](literature/sources/snapshot/build/main.tex) — Title\n"
            "- **Evidence:** Unread · [PDF](literature/sources/paper.pdf).\n")
        self.assertIn("Indexed 1/1", self.cli("index", "--pdf"))
        self.assertIn("Lemma 13", self.cli("read", "nested", "page:1"))

    def make_records(self):
        folder = self.root / "report"
        folder.mkdir()
        (folder / "README.md").touch()
        for name in ("AGENTS", "PREFERENCES"):
            (self.root / (name + ".md")).write_text("# Test\n")
        for name in ("SUMMARY.md", "LITERATURE.md"):
            text = (TOOL.parents[1] / "assets" / name).read_text()
            text = text.replace("{{YYYY-MM-DD}}", "2026-03-04")
            if name == "LITERATURE.md":
                text = text.split("## {{", 1)[0] + "No sources selected.\n"
            (self.root / name).write_text(re.sub(r"{{.*?}}", "Test", text))

    def test_record_formats(self):
        self.make_records()
        self.cli("check", "--names")
        self.tar(INPUTS)
        index = self.root / "LITERATURE.md"
        paper = ("### [`balanced-cut`](literature/sources/1234.56789v2.src.gz) — Cuts\n\n"
                 "- **Result:** Exchange.\n- **Use:** Local search.\n"
                 "- **Evidence:** Partial check · §2.\n")
        text = index.read_text().replace("No sources selected.", "## Exchange\n\n" + paper)
        index.write_text(text)
        self.cli("check", "--names")
        for bad, issue in ((text + paper, "duplicate paper"), (text.replace("Use:", "Proof:"), "bullets"),
                           (text.replace("## Exchange", "No sources selected.\n## Exchange"), "topic headings"),
                           (text.replace("Partial check", "Downloaded"), "review status")):
            index.write_text(bad)
            self.assertIn(issue, self.cli("check", "--names", code=1))
        index.write_text(text)
        summary = self.root / "SUMMARY.md"
        original = summary.read_text()
        summary.write_text(original.replace("| Test | Test |", r"| Test | $a\|b$ |"))
        self.cli("check")
        summary.write_text(original.replace("| Test | Test |", "| Test | Extra | Test |"))
        self.assertIn("Research map", self.cli("check", code=1))
        for bad, issue in (("Main discoveries", "six headings"), ("**Goal:**", "fields"),
                           ("| Topic |", "Research map"), ("2026-03-04", "Updated")):
            summary.write_text(original.replace(bad, "2026-02-31"))
            self.assertIn(issue, self.cli("check", "--names", code=1))

    def test_registered_nested_papers_and_provenance(self):
        self.make_records()
        for key in ("first", "second"):
            path = self.src / "snapshot" / key / "build/main.tex"
            path.parent.mkdir(parents=True)
            path.write_text(r"\begin{document}\section{Topic}" + key + r"\end{document}")
        (self.src / "code.tar.gz").write_bytes(b"provenance only")
        register = self.root / "LITERATURE.md"
        entries = "".join(
            f"### [`{key}`](literature/sources/snapshot/{key}/build/main.tex) — Title\n\n"
            "- **Result:** Result.\n- **Use:** Method.\n- **Evidence:** Unread.\n\n"
            for key in ("first", "second"))
        register.write_text(register.read_text().replace("No sources selected.", "## Methods\n\n" + entries +
            "## Repository collections\n\n- [Code](literature/sources/code.tar.gz) — Source revision."))
        self.cli("check", "--names")
        self.assertIn("Indexed 2/2", self.cli("index"))
        self.assertIn("second", self.cli("read", "second", "S1"))
        self.assertIn("tcs files", self.cli("index", "literature/sources/snapshot", code=1))
        self.assertIn("2 candidates", self.cli("files", "literature/sources/snapshot"))
        self.assertIn("[collection]", self.cli("list"))

    @unittest.skipUnless(shutil.which("texbuild"), "requires texbuild")
    def test_report_and_project_records(self):
        self.make_records()
        folder = self.root / "report"
        index = folder / "README.md"
        index.write_text("2026-03-04-04 in use\n")
        (folder / "references.bib").write_text("preserve")
        self.cli("new", "audit", "--date", "2026-03-04")
        src = folder / "2026-03-04-05-audit.tex"
        self.assertEqual(src.read_bytes(), (TOOL.parents[1] / "assets/template.tex").read_bytes())
        self.assertEqual((folder / "references.bib").read_text(), "preserve")
        self.assertIn("unpaired", self.cli("check", code=1))
        pdf = src.with_suffix(".pdf")
        pdf.touch()
        index.write_text(f"[Source]({src.name}) and [PDF]({pdf.name})\n")
        self.cli("check")
        (self.root / "SUMMARY.md").write_text("[Retired](report/STATE.md)")
        self.assertIn("STATE.md", self.cli("check", code=1))


if __name__ == "__main__":
    unittest.main()
