# Shared TCS preferences

Apply these defaults across projects. Follow explicit supervisor instructions and confirmed project overrides. The [skill](SKILL.md) specifies the workflow; local preferences record differences.

## Discussion and research

- When the supervisor opens a discussion, think together in chat. Usually reply quickly and concisely with a concrete reason or small example. Take more time when requested or needed for accuracy. Check the intended model, starting assumptions and each intermediate state before proposing a proof. Distinguish an idea from a checked claim. Wait for a request to finalize or write a formal report.
- When closing a discussion, recap what was established, what failed and the precise open question. Preserve the public dialogue in `transcript/YYYY-MM-DD-NN-topic.md`, indexed in `transcript/README.md`. Keep both speakers' wording, order and corrections; omit tool logs and identify missing passages. Link to the checked report when requested and carry the supervisor's directions into the project records.
- For a research question, spend roughly 90% of the time finding and rigorously checking the solution, 9% refining the report and 1% on routine production checks. Correctness and excellent writing matter equally. Adjust the allocation to the task, especially for exposition of known results.

## Reading and handoff

- Begin literature reviews broadly with introductions and technical overviews. Use local navigation to find unexpected techniques, secondary results, examples and remarks, including those without explicit references.
- Write the handoff for a teammate joining today. Explain the current priority, why we chose it and the exact obstacle. Give the supervisor's intuition and changes in direction more space than proof details. Explain what a special case teaches and whether it implies anything for the main question. Distinguish parallel work and historical assignments.
- Revise the whole summary as priorities change. Compress older work to its lasting lesson, scope, status and evidence link. Keep the literature index searchable by technique and explicit about verification limits. Preserve important reasoning absent from reports and avoid duplicate technical accounts.

## Reports

- Optimize for the supervisor's time to understanding. Lead with the outcome, scope and significance. Aim for a self-contained overview within the first page of main text; expand when depth requires it. Explain the baseline, obstacle, motivation for the idea, what changes, why it works and what still fails. Credit borrowed ingredients and identify the contribution without unsupported novelty claims.
- State each essential lemma's exact input and guarantee where needed. Expose the decisive mechanism early; defer detailed proofs, tie cases and exhaustive checks with direct pointers. Use a small worked example when it explains a move faster than more notation.
- Revise the reader's path before polishing sentences. Read the overview alone: can the supervisor explain the contribution, main dependency and remaining gap? Then check each claim against its proof or stated limitation.
- For new TCS reports preserve the supervisor's template, including typography, package options, layout, colors, theorem numbering and bibliography style. Follow explicit user or venue requirements. The [production guide](references/reports-and-records.md#production) covers shared files, page layout and build commands.
- Keep checks brief. Use final logs and extracted text for ordinary revisions. Follow the LaTeX skill's PNG rule: only on explicit request, when figures need inspection, or for final review of a particularly important draft. Inspect Git diffs as needed and at finalization. Keep generated files out of the report listing.
