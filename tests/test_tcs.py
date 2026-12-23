"""Offline end-to-end tests, using disposable papers. Run with python3 tests/test_tcs.py."""

import gzip
import io
import os
from pathlib import Path
import re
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
        self.assertIn("outside    unused.tex", files)
        self.assertNotIn("missing", files)
        intro = self.cli("intro", "1234")
        self.assertIn("Abstract in the preamble", intro)
        self.assertIn("Active branch", intro)
        self.assertIn("parts/intro.tex:1", intro)
        self.assertIn("overview separate", intro)
        self.assertNotIn("standing assumption", intro)
        outline = self.cli("outline", "1234", "--in", "sec:work")
        self.assertIn("unreferenced observation", outline)
        self.assertIn("lemma Exchange", outline)
        self.assertNotIn("Not a heading", self.cli("outline", "1234"))
        proof = self.cli("read", "1234", "l:swap", "--proof")
        for expected in ("heading ref", "parts/lemma.tex", "proofs.tex", "details.tex", "concludes"):
            self.assertIn(expected, proof)
        neighbors = self.cli("links", "1234", "l:swap")
        for expected in ("d:cut", "macro \\Val", "unreferenced observation"):
            self.assertIn(expected, neighbors)
        self.assertIn("No linked proof", self.cli("read", "1234", "O1", "--proof"))
        self.assertIn("standing assumption", self.cli("read", "1234", "l:swap", "--around", "4"))
        self.cli("search", "obsolete treatment", "1234", code=1)
        self.assertIn("unused.tex:1", self.cli("search", "obsolete treatment", "1234", "--files"))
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
        self.assertIn("T1 theorem", result)
        self.assertIn("second.tex:5", result)
        self.assertLess(result.index("S1 Opening"), result.index("T1 theorem"))
        self.assertLess(result.index("T1 theorem"), result.index("S2 Applications"))
        self.assertNotIn("L1 lemma", result)
        self.assertIn("L1 lemma", self.cli("outline", "applications", "--all"))

    def test_regex_and_context_in_prose(self):
        self.tar(INPUTS)
        out = self.cli("grep", "-i", r"^the local\s+standing (assumption|condition)", "1234", "-A", "1")
        self.assertIn(r"A balanced cut", out)
        self.assertIn("parts/work.tex:2", out)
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
        self.assertIn("--skip 2", self.cli("search", "argument", "--limit", "2"))
        self.assertIn("no companion", self.cli("read", "one", "lemma:1", code=2))

    def test_text_pagination_and_duplicate_printed_results(self):
        text = self.src / "notes.txt"
        text.write_text("[PDF page 5]\n1   Introduction\nA simple idea.\n[PDF page 6]\n"
                        "2   Proofs\nLemma 4.2. A technical argu-\nment works.\nProof. Check it.\n"
                        "[PDF page 8]\nLemma 4.2. Another statement.\n")
        self.assertIn("p.6", self.cli("search", "technical argument", text))
        self.assertIn("multiple printed", self.cli("read", text, "lemma:4.2", code=2))
        self.assertIn("Another statement", self.cli("read", text, "page:8"))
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
        self.cli("read", "paper", "lemma:1", code=2)
        self.assertIn("Indexed 1/1", self.cli("index"))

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
            self.assertIn(issue, self.cli("check", code=1))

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
