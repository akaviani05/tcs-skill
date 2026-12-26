# Research memory

Use the [summary template](../assets/SUMMARY.md) and [literature template](../assets/LITERATURE.md) in every project. Keep the heading order, field names and Markdown structure. Replace all `{{…}}` slots. `Updated` is the record's edit date, not a claim of fresh verification. Write for a colleague arriving today; revise the handoff rather than appending a diary. Run `tcs check --names` from the root after edits.

## One home per responsibility

- `AGENTS.md`: standing workflow, skill location, project-specific operational constraints and commands.
- `PREFERENCES.md`: reference the selected skill's preferences, then record confirmed local choices and overrides. Follow the [merge rule](../SKILL.md#supervisor-preferences) for new general preferences.
- `SUMMARY.md`: intellectual handoff and map of our work.
- `LITERATURE.md`: discovery map and evidence status for external work.
- `report/README.md`: complete inventory with status and artifacts. Reports contain precise definitions, derivations, proofs, examples and counterexamples.
- `scratch/`: implementation, inputs, outputs and replay instructions. `transcript/` preserves discussions when requested or required. Link significant evidence from the relevant record.

Avoid a parallel running `STATE.md`. A focused technical note is appropriate when it contains an independent argument. If a fact is not written anywhere else, preserve it before shortening the summary.

## What goes in `SUMMARY.md`

1. **Objective and current position.** Lead with Goal, Model and Status. Distinguish the proved scope from the target.
2. **Current direction and motivation.** Preserve the supervisor's reasoning and intuitions that polished reports omit. End with the precise Open question. Label speculation.
3. **Main discoveries.** Explain the mechanism, scope, significance and evidence of each central result. Link to the report rather than reproducing the proof.
4. **Obstacles and lessons.** Identify the failed implication and where to find the witness. Distinguish refuted from merely unsuccessful.
5. **Other directions.** Explain each one's purpose. Mark deferred, independent or superseded work. A lead is not an assignment.
6. **Research map.** A two-column table, organized by topic, pointing to specific report sections, source notes or replays. The report inventory handles chronology.

Keep all six headings, even at setup. Use a short honest sentence for empty sections and `No reports yet.` in place of an empty map. At interruption put the exact unfinished step and live processes under Status; link replay instructions from the map.

## What goes in `LITERATURE.md`

Start with Scope and Versions. Group papers under topic headings (`##`). Each paper gets one heading (`###`) and exactly three bullets, always in the same order. Use a **code-formatted local link** to the indexed archive, master, unpacked folder or PDF-only source. Give concurrent versions distinct keyword names. Until a local source is selected, keep leads and their status under Scope. For an empty register omit the sample topic and write `No sources selected.` below Versions.

```md
### [`bounded-charity`](literature/sources/1907.04596v3.src.gz) — A Little Charity Guarantees Almost Envy-Freeness

- **Result:** For monotone valuations, all-good EFX with at most n−1 unallocated goods and no envy of the pool.
- **Use:** Minimal envied subsets drive cycle updates. The exact analysis depends on valuation gaps.
- **Evidence:** Proof checked · Chaudhury et al. [v3](https://arxiv.org/abs/1907.04596v3), `updated-EFX.tex` §2, Lemma 7 and Theorem 8 · [PDF](literature/sources/1907.04596v3.pdf).
```

Begin Evidence with `Unread`, `Oriented`, `Statement checked`, `Partial check` or `Proof checked`, optionally linked to detailed notes. Scope the status to the named claims. Keep the useful technique and consequential caveats in the index. Include authors, provenance, source version, PDF, entrypoint, locators, corrections and access limits inline or in the linked note. For PDF-only work include the companion text and extraction method.

For repository snapshots, link each keyword directly to its nested master or PDF. If the matching PDF has a different name or directory, put `[PDF](literature/sources/path/to/paper.pdf)` in Evidence. No top-level symlinks are needed. To preserve provenance for a whole collection or code archive, optionally end the register with `## Repository collections` and plain bullets such as `- [Snapshot](literature/sources/repo.tar.gz) — revision and scope`. These appear in `tcs list` and are excluded from batch indexing and search. Older keyword entries under that heading also work. `tcs check --names` checks local paths and record shape; check Markdown anchors and source coverage separately.

If detailed verification, conflicting versions or a long argument obscure discovery, link to `literature/notes/<keyword>.md` or the report containing the audit. Preserve exact assumptions, quantifiers, model, parameters and transfer conditions there. Keep consequential caveats visible in the index. Large projects can move older detail to linked topic indexes; keep keyword links in the root register for `tcs`.
