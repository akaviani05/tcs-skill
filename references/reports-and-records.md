# Reports and records

Use project conventions or the defaults below. Apply [Writing](writing.md) to exposition and the [template rule](../SKILL.md#start-here) to new sources. Revise existing reports from their source and preamble.

## Report and verify

Scale coverage to the result. State the question, strongest outcome and status, obstacle, mechanism, and relation to the target. Define problem, notation, model, parameters, and imported guarantees. Distinguish supplied, verified, and provisional assumptions. Specify the method and consequential choices and stopping conditions. Give checkable proof, interface and resource accounting, or reproducible evidence following [Computational investigations](computational-investigations.md). Flag gaps where encountered, cite exact source locations, link artifacts, and state limits and exact remaining obligations. Documenting an investigation can be complete while its research question remains open.

## Production

Load `latex`. Use the project's prescribed production command when one exists. Otherwise use this shared workflow from the root:

1. `tcs new SLUG` creates a dated source from [template.tex](../assets/template.tex) and initializes missing `report/header.tex` and `report/references.bib`. Keep the [shared preamble](../assets/header.tex) in `header.tex`, loaded with `\input{header.tex}`. Put metadata, report-specific macros and text in the report. Leave authors empty unless supplied. Cite the shared bibliography and use `\printbibliography`.
2. `texbuild build report/STEM.tex` compiles and publishes only on PASS. `texbuild check report/STEM.tex` is for a candidate without publication. Choose one per revision. The standard template uses pdfLaTeX via `latexmk -pdf` and Biber; check `texbuild doctor` and install missing dependencies with apt on Debian/Ubuntu. Respect a required custom recipe.
3. Check changed passages, notation, examples and figures. Use `texbuild pages report/STEM.tex` for page breaks. For the TCS template, `\reportcontents` immediately follows the abstract: both abstract and contents fit on page one, main text starts on a new page. Resolve consequential warnings. Distinguish a failed candidate from a previous PDF.
4. Retain the source and published PDF together. Update `report/README.md` and run `tcs check --names` plus required project checks. The shared check validates records, links and report pairs; it neither compiles nor verifies mathematics.

**Build files.** `texbuild` reuses a private input mirror and `latexmk -norc` state, ignoring `.latexmkrc`. Add `--clean` for an independent rebuild. Find logs, text and candidate with `texbuild dir report/STEM.tex`. Keep in-project intermediates inside ignored `report/.build/`. For direct `latexmk` previews from `report/`, an optional `report/.latexmkrc` containing `$out_dir = '.build';` keeps even the preview PDF there. Never depend on that file for `texbuild` or publish an unchecked preview over a checked PDF.

## Name and preserve artifacts

In new projects use `report/` and `YYYY-MM-DD-NN-name`. Check the inventory and files, start at `01` or one above the day's maximum, and retain the stem and index on revision. The published TeX and PDF share a stem. Figure directories and archives retain their report's dated index. Standalone HTML and other standalone companions get their own index. Inventories need no indices.

Mark corrections in reports and summary, link replacements and preserve old scope and evidence. Migrate only when requested. Inventory first, map paths, include companions, nested assets, archives and references, including hidden and ignored files. Check for collisions, missing files and stale links. For creation-time ordering preserve metadata first and disclose missing/tied times and fallbacks. Retain historical checksums separately from new ones. Rebuild PDFs with changed links or printed filenames.

## Update the records and hand off

Follow [Research memory](research-memory.md). After substantive work, update `SUMMARY.md` around the current question, motivation, scoped outcomes, corrections and exact remaining obstacle. Explain the reusable insight, why it may transfer and any missing implication. Link directly to the relevant report, section or replay. Keep derivations in the report. Assess value independently of novelty or proof difficulty.

Update `LITERATURE.md` on source selection, reading, verification, correction or inapplicability using the [source workflow](../SKILL.md#establish-and-use-the-literature).

At interruption record unfinished work, artifacts, replay commands, relevant processes, and the exact unresolved step. Resume from that handoff. Report outcome, scope, evidence, limitations and links, distinguishing proofs, experiments and open steps. Routine administration needs no invented result entry.
