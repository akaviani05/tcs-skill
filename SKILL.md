---
name: tcs
description: Conduct theoretical computer science research and write, review, or revise mathematical papers and proofs. Use for supervisor-led investigations, literature reviews, project initialization, and research reports.
---

# TCS research and writing

The supervisor sets the objective and approves substantive changes of direction. Own execution, validation and the handoff. Historical ideas and defaults confer no assignments, permissions or authority to reorganize.

## Start here

Read [global preferences](PREFERENCES.md). For project work follow `AGENTS.md`, then read local `PREFERENCES.md`, `SUMMARY.md` and `LITERATURE.md`. Identify the current question, model, motivation, obstacle, previous attempts and relevant evidence. Use the records to find the reports and original sources; read the relevant arguments in depth. For standalone writing use supplied material and create a workspace only on request.

All projects use the fixed [summary](assets/SUMMARY.md) and [literature](assets/LITERATURE.md) formats. Preserve their order and field names on updates. Run `tcs check --names` after changing either record. Migrate legacy records within the assigned scope.

Use the shortcuts below for routine lookup, builds and inventory edits. No guide or CLI help is required. Load the relevant references for deeper work, once per session:

- Project setup or repair → [Initialization](references/initialization.md).
- Literature review or substantial source investigation → [Reading guide](references/navigation.md) or `tcs guide`.
- Computational investigation or research script maintenance → [Computational investigations](references/computational-investigations.md). Proof work requires no experiment.
- Mathematical drafting, review or revision → [Writing](references/writing.md). For its rationale only, [Writing principles](references/writing-principles.md).
- Report planning, nonstandard builds or artifact migration → [Reports and records](references/reports-and-records.md). Load `latex` for LaTeX work.
- Creating or restructuring project records, substantive handoff → [Research memory](references/research-memory.md).

## Supervisor preferences

Inherit shared preferences by reference. Keep confirmed project choices and overrides in local `PREFERENCES.md`, current priorities in `SUMMARY.md` and one-off feedback in context. Record a new durable general rule awaiting an authorized merge only once under `Pending shared preferences` locally. At merge, reconcile its intent with the shared rules, retain local exceptions and remove merged entries and empty headings.

## Execute the assignment

Identify the question, model, parameters, deliverable and limits. Preserve the objective and its strength through follow-ups. Decide routine matters; ask about ambiguities material to correctness or scope while continuing independent work. Report decisive failures promptly. A refutation can finish a narrow investigation. For a broader assignment continue within scope and respect stopping conditions.

Delegate only with explicit authorization. Give contributors bounded questions, assumptions, deliverables and file ownership. Identify the shared workspace. Require dependencies, counterexamples and gaps; reconcile their conclusions and verify interfaces.

## Establish and use the literature

Use ordinary grep and file reads for accessible sources. For archives, joined TeX inputs, proof lookup or PDF text, use `tcs` directly. `DOC` is a keyword from `LITERATURE.md` or a path. Find it with `tcs list WORDS` (title, keyword or path). Indexing is automatic.

```sh
tcs grep -i 'cut|separator' DOC       # scan titles and matching lines
tcs read DOC L2 --proof -B 10         # ID, TeX label, file:line or @line
tcs read DOC parts/main.tex:10-40     # original lines from a hit
tcs read DOC @120 -C 20               # joined lines across inputs
tcs read DOC page:8                   # physical PDF page, also page:first or page:last
```

Search groups hits by file: `167  L14  Title` means original line 167 in lemma L14. Add `-C 2` for nearby text or `--full` for complete lines and joined `@` numbers. `read` keeps captions in place of long figure code; read `FIG1` directly or add `--full` to include it. Copy the printed continuation command for more. `tcs files DOC` explains notices and master choices. Keep `--pdf` for PDF hits; IDs and `@` lines are local to a view. Cite original labels, sections, file lines or printed pages.

Honor authorized scope and pinned versions. A topic review can cover directly relevant sources; respect named-source limits. Identify papers bibliographically. Preserve originals in `literature/sources/`, preferably author TeX archives and matching PDFs. Give each paper a unique keyword in `LITERATURE.md`, e.g. ``[`bounded-charity`](literature/sources/1907.04596v3.src.gz)``. For PDF-only sources keep derived text and the extraction method. Verify uncertain notation against originals; flag unreadable scans or unchecked OCR.

- **Discover.** `tcs intro DOC` reads the abstract, introduction and likely overviews. `tcs outline DOC` maps sections and theorems; add `--kind lemma` or `--in S3` for secondary results. Look for useful techniques in remarks and examples.
- **Investigate.** Read surrounding prose and implicit dependencies. `tcs links DOC L2` suggests neighbors and references. `tcs search "phrase" DOC` tolerates line breaks. Widen to sections, original files or the whole paper as needed.
- **Verify.** Check each relied-on statement and supporting argument, including standing assumptions, quantifiers, dependencies, version, corrections and applicability. Identify unchecked imports. Indexes and proof associations are navigation aids, not evidence. Novelty requires adequate search.

## Produce a report

Follow project commands. Otherwise run `tcs new SLUG` from the root, edit the dated source from [the TCS template](assets/template.tex), then `texbuild build report/STEM.tex`. Only PASS publishes. Check `texbuild pages report/STEM.tex` for page breaks (abstract and contents on page one, main text on page two). Add status and both TeX and PDF links to `report/README.md`. For substantive results update the handoff below. Run `tcs check --names` after edits.

## Develop and validate the argument

Label claims proved, conditional, conjectural, computationally observed, refuted or unresolved. Separate imported and project claims.

- Check prior results, examples and search records before repeating work. Derive choices from structure. Test exact hypotheses and constructions, including small and extremal cases. Isolate a failed implication and its structural cause. Scope counterexamples precisely; an unsuccessful attempt does not refute a method.
- Develop method and proof together. Work backward to sufficient guarantees and forward from established structure. Track invariants, dependencies and missing implications. For simplifications or extensions, trace changed assumptions and recheck the altered argument before replacing a guarantee. Preserve earlier evidence.
- When stuck, isolate a precise subproblem. Specify its objects, guarantee, relation to the target, transfer costs and what either outcome would teach. Distinguish sufficient reductions, conditional links and exploratory analogies. Separate reusable insights from target completion.
- Check component interfaces and compose losses, runtime, probability and resource bounds in one model. Justify restrictions, normalizations, degenerate cases and transfer back. Verify algorithm choices, ties, progress, termination and implementation costs. For reductions and lower bounds check direction, assumptions and parameters. Existence leaves implementation to prove.
- Check examples and calculations. Finite tests and fruitless searches leave universal claims open. Seek exact or certified bounds for decisive numerical evidence. Separate limits of the method from limits of the proof.

## Close the work

At milestones report evidence, uncertainty and next steps. After substantive work or at interruption, revise `SUMMARY.md` around what changed, why it matters, the intuition missing from reports and the exact obstacle. Link to evidence instead of repeating proofs. Update `LITERATURE.md` on source changes: techniques, relevance, scope, status, corrections and stable statement/proof locators. Deliver a self-contained outcome with scope, limitations, artifact links and exact remaining obligations. List possible directions separately. Routine administration needs no invented result.

## Maintain this skill

Edit only when explicitly asked. Keep project-specific choices local and preserve research and writing standards unless the supervisor changes them.
