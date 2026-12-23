---
name: tcs
description: Conduct theoretical computer science research and write, review, or revise mathematical papers and proofs. Use for supervisor-led investigations, literature reviews, project initialization, and research reports.
---

# TCS research and writing

The supervisor sets the objective and approves substantive changes of direction. Own execution, validation, and an accurate record. Follow current instructions and project conventions. Historical ideas and defaults confer no assignments, permissions, or authority to reorganize.

## Start here

Read the [global TCS preferences](PREFERENCES.md). For project work, read applicable `AGENTS.md`, `PREFERENCES.md`, `SUMMARY.md`, then `LITERATURE.md` and relevant reports and source arguments. Create missing records when relevant and mark unknowns. For standalone writing, use supplied material and create a workspace only on request.

Read the applicable references before each mode. Resolve paths from this skill, reuse current readings, and load only what the task needs.

- Setup or repair setup instructions → [Initialization](references/initialization.md). Generated `AGENTS.md` must require every joining agent, including authorized subagents, to read this skill and relevant references.
- Research or literature review → research and source rules below.
- Chosen or requested computation, or maintenance of research scripts → [Computational investigations](references/computational-investigations.md). Proof work requires no experiment.
- Substantive mathematical drafting, review, or revision → [Writing](references/writing.md).
- Substantive report, result revision, or handoff → [Reports and records](references/reports-and-records.md), plus Writing for exposition.
- Examine or revise writing rationale → [Writing principles](references/writing-principles.md).
- New LaTeX source → copy [the template](assets/template.tex) into place unless the user or venue specifies another. Use the shared [header](assets/header.tex) and `references.bib` as described in the global preferences. Inspect only relevant portions for adaptation or debugging.

## Supervisor preferences

Keep a root `PREFERENCES.md` in each project. Create it when missing and use two sections:

- **General preferences** for reusable research and writing practices.
- **Problem-specific preferences** for local choices such as notation, figure style, or when computation can help within the assigned problem.

Update the file when the supervisor establishes or revises a consequential preference worth carrying forward. Record confirmed preferences and leave routine feedback and one-off choices in context. Apply preferences within the assigned research direction and existing permissions. Track assignments in `SUMMARY.md`.

## Execute the assignment

Identify the question, model, parameters, deliverable, and time and source limits. Carry the objective through follow-ups and preserve its strength. Proceed on routine choices. Ask only about ambiguities material to correctness, scope, or supervisor decisions and continue independent work. Label restricted cases and explain their role in the original target.

Try to close the assigned argument, test its exact hypotheses and construction, and seek counterexamples to suspect implications. Report decisive failures and obstacles promptly. A refutation can finish a narrow investigation. For a broader assignment, continue past intermediate results within scope and respect stopping conditions. At milestones report evidence, uncertainty, and the next step. At completion or interruption give a self-contained outcome with scope, evidence, artifacts, and exact remaining obligations. List possible future directions separately.

Delegate only with explicit supervisor or project authorization. Give contributors bounded questions, shared assumptions, guarantees, deliverables, and file ownership. Tell them the workspace is shared. Require dependencies, counterexamples, and gaps. As lead, reconcile assumptions and verify interfaces.

## Establish and use the literature

Honor source scope and pinned versions in `LITERATURE.md`. A topic review can cover directly relevant sources. Keep named-source limits, and identify papers from bibliographic evidence.

Save the selected version in `literature/sources/`. Prefer author TeX, including arXiv archives. Read the main entrypoint and relevant includes, using the matching PDF for rendered notation and figures. Otherwise save and read the PDF and extract a companion `.txt` (e.g. `pdftotext -layout`). Check equations, diagrams, and bad or missing extraction against rendered pages. For failed extraction or scans, read the rendered pages and verify any OCR there. Preserve originals and distinguish derived text and annotations.

Check each relied-on statement and supporting argument. In `LITERATURE.md`, record bibliographic identity, version, original URL or provenance, TeX entrypoint or PDF path, companion text path and extraction method when used, precise statement and proof locators, what was checked, access limits, hypotheses, quantifiers, model, parameters, and applicability. Mark corrections and superseded or incompatible versions. Use abstracts and guides for navigation. Identify unchecked imports and bound verification claims accordingly. Novelty requires adequate search.

## Develop and validate the argument

Label claims proved, conditional, conjectural, computationally observed, refuted, or unresolved. Separate imported and project claims and expose assumptions and quantifiers.

- Check local results, examples, calculations, and search records before repeating work. Derive choices from structure or a plausible stated mechanism. Use small or extremal cases, diagrams, and optional computation to probe it. For a failure, isolate the failed implication and its structural cause. Repair the mechanism and use standard tools where they serve it.
- Develop method and proof together. Work backward to sufficient guarantees and forward from established structure. Track each key step's role, invariant, and missing implication. Revisit the construction if it lacks a needed property. For simplifications or extensions, identify dispensable steps and hypotheses, trace the altered proof, verify guarantees before replacing anything, and preserve earlier versions.
- When stuck, isolate a precise subproblem. Specify its objects, guarantee, link to the missing structure, and what success or refutation would teach. Label its relation as proved sufficient, conditional with a gap, or exploratory. Account for construction, parameters, and costs of transfer. For a roadmap show dependencies, obstacles, and difficulty as judgment. Explain reusable insights separately from target completion.
- Check every component interface and compose losses, runtime, probability, and resource bounds in one model. Justify restrictions, normalizations, degenerate cases, and transfer back. Specify legal algorithm choices, progress, termination, and implementation costs. For reductions and lower bounds check direction, assumptions, and parameter translation. Existence leaves implementation to prove.
- Check example hypotheses and conclusions, including decisive tie-breaking. Scope counterexamples to the execution or claim they refute. State what the method achieves, on which inputs and at what cost, known obstructions, and open limits. Keep proof limitations distinct from method limitations. Finite tests and fruitless searches leave universal claims open. Seek exact or certified bounds for decisive numerical evidence.

## Close the work

Use the writing guide to expose the mechanism, proof dependencies, and gaps at the requested scope. Retain editable LaTeX and a compiled, inspected PDF for substantive reports. Update `SUMMARY.md` after substantive work and at interruption, and `LITERATURE.md` when source status changes. Preserve prior evidence and mark corrections. Routine administration and small clarifications need a report only on request.

## Maintain this skill

Edit this skill only when explicitly asked. A typical update incorporates a supervisor preference that applies across projects. Keep project-specific preferences in the project's `PREFERENCES.md`. Keep the skill direct, precise, and concise, and preserve its workflows and standards unless the request changes them.
