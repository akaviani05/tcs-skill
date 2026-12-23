# Reports and records

Use project conventions or the defaults below. Apply [Writing](writing.md) to exposition and the [template rule](../SKILL.md#start-here) to new sources. Revise existing reports from their source and preamble.

## Report and verify

Scale coverage to the result. State the question, strongest outcome and status, obstacle, mechanism, and relation to the target. Define problem, notation, model, parameters, and imported guarantees. Distinguish supplied, verified, and provisional assumptions. Specify the method and consequential choices and stopping conditions. Give checkable proof, interface and resource accounting, or reproducible evidence following [Computational investigations](computational-investigations.md). Flag gaps where encountered, cite exact source locations, link artifacts, and state limits and exact remaining obligations. Documenting an investigation can be complete while its research question remains open.

Keep both `.tex` and compiled `.pdf`. Build from the report directory with the configured compiler and record how to reproduce it. Resolve undefined references, missing citations and consequential layout issues. Inspect the PDF for statements, notation, examples, figures and readability. Report any specific build or inspection blocker and deliverable status.

## Name and preserve artifacts

In new projects use `report/` and `YYYY-MM-DD-NN-name`. Check the inventory and files, index from `01` to one above the day's maximum, and retain stem and index on revision. The report's TeX, PDF, and build companions share a stem. Keep `header.tex` and `references.bib` shared as described in the [global preferences](../PREFERENCES.md). Figure directories and archives retain their report's dated index. Standalone HTML and other standalone companions get their own index. Update `report/README.md` with status and files. Inventories need no indices.

Mark corrections in reports and summary, link replacements and preserve old scope and evidence. Migrate only when requested. Inventory first, map paths, include companions, nested assets, archives and references, including hidden and ignored files. Check for collisions, missing files and stale links. For creation-time ordering preserve metadata first and disclose missing/tied times and fallbacks. Retain historical checksums separately from new ones. Rebuild PDFs with changed links or printed filenames.

## Update the records and hand off

After substantive work, record date, assignment and status, claims with assumptions and scope, evidence category and short justification, report and artifact links, exact remaining obligations and corrections in `SUMMARY.md`. Keep detailed derivations in reports and unassigned ideas separate. For proved-result entries in sustained research, explain exact generality, reusable structure and why it transfers, target progress and remaining barriers. Assess value independently of novelty or proof difficulty. Revise as evidence changes.

Update `LITERATURE.md` on source selection, reading, verification, correction or inapplicability using the [source workflow](../SKILL.md#establish-and-use-the-literature).

At interruption record unfinished work, artifacts, replay commands, relevant processes, and the exact unresolved step. Resume from that handoff. Report outcome, scope, evidence, limitations and links, distinguishing proofs, experiments and open steps. Routine administration needs no invented result entry.
