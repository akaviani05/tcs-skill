# Temporary migration note · 23 December 2026

For **existing projects** adopting the shared TCS reading and research-memory workflow. This is a one-time checklist, not startup reading. Remove it from the shared installation once the projects have migrated. The lasting instructions are in [SKILL.md](SKILL.md), [Research memory](references/research-memory.md) and [Reading with tcs](references/navigation.md).

## What changed

| Before | Now |
|---|---|
| Local copies of general instructions and preferences | Inherit the selected skill and shared preferences; keep local differences. |
| Several overlapping accounts of the latest investigation | One intellectual handoff in `SUMMARY.md`, with direct pointers to evidence. |
| A detailed review log read at every startup | `LITERATURE.md` is a compact technique and source map with keyword links. Long audits stay accessible on demand. |
| Navigating tarballs, grepping raw TeX and dumping PDF text | Shared `tcs` commands for discovery, contextual reading and verification. |
| Separate hand-written LaTeX build wrappers | Use `texbuild` for ordinary production. `tcs new` applies the TCS template and numbering; `tcs check` checks records. Keep any necessary project-specific checks. |

## Migrate one project at a time

Use the canonical [SUMMARY.md](assets/SUMMARY.md) and [LITERATURE.md](assets/LITERATURE.md) as outlines, not as replacements for populated records. The six summary headings and the Result / Use / Evidence order are fixed. `tcs check --names` checks the format, source keywords and project links. Update pinned skill copies as part of their authorized migration.

1. **Inventory first.** Confirm authorization, project instructions, source restrictions, uncommitted changes and which skill copy is active. Preserve the old records, pinned originals, revisions, historical claims and corrections. Record any unique material before consolidating files. Never infer that a previous research question is the new assignment.
2. **Choose the installation.** Here the shared entrypoint is `~/.agents/skills/tcs/SKILL.md` and `~/.local/bin/tcs` links to `scripts/tcs`. For a pinned installation update the full skill together, including the sibling Python modules, and call its own executable. Requires Python 3.10+; Poppler `pdftotext` for PDF input, `texbuild` for report creation/builds. Check `tcs --help`, `tcs guide` and `texbuild doctor`. Retain existing project commands until their special checks have a home.
3. **Rewrite standing instructions.** Use the [initialization block](references/initialization.md#install-the-skill-and-write-standing-instructions) with the actual skill path. Keep operational exceptions and delegation limits. Compare preferences by intent. Replace inherited rules with one link, retain local overrides and apply the [merge rule](SKILL.md#supervisor-preferences) to any pending general rules. Redirect references before retiring records.

   **Build consistency:** document the chosen [publication command](references/reports-and-records.md#production). Check whether a legacy `.latexmkrc` supplies essential build steps: `texbuild` ignores it. Keep custom production recipes where needed. For optional manual previews direct outputs to ignored `report/.build/`, keeping old dependency databases separate to avoid stale output paths. Verify that a preview cannot overwrite a checked PDF.
4. **Map sources.** Use `tcs list`. In `LITERATURE.md`, replace a generic local source link such as `[archive](...)` with a stable keyword link such as ``[`bounded-charity`](literature/sources/1907.04596v3.src.gz)``. For unique generic links, `tcs name 1907.04596v3=bounded-charity 2007.07027v1=envy-rank` edits only the labels in one operation. Use the actual pinned archive/master, folder or PDF-only file. Keep the matching PDF, provenance, exact version, entrypoint and extraction information. Do not rename pinned artifacts just to add names. Give concurrent versions distinct keys.
5. **Review to the assigned depth.** A records-only migration preserves existing reading status. If a fresh review is assigned, use `abstract`, `outline` and `intro`, inspect secondary results and discussions, then check relevant proofs against the originals. Look at `files` notices, incomplete includes, alternate masters, and the matching PDF. Update status only for work actually done. Move long checks into linked notes or reports with their locators and limitations.
6. **Rebuild the handoff.** Read relevant reports and recover missing intuition from discussions. Explain the current priority, why, the precise obstacle, what changed and which evidence to consult. Separate established results from provisional ideas, failed attempts and deferred directions. Keep `report/README.md` as the complete inventory. Do not mechanically compress the previous summary.
7. **Reconcile any `STATE.md` or parallel notes.** Compare against reports at the claim level. Transfer unique proofs, definitions, examples and counterexamples to a suitable report or focused technical note. Put rationale in the summary, local terminology in preferences and replay details in `scratch/`. Redirect all links and standing rules. Only then retire redundant material within scope. Preserve historical transcripts.
8. **Test a fresh start.** Run `tcs check --names` and, within scope, `tcs index --details`. Check any legacy inventories, heading anchors and special production requirements separately. Starting with just the onboarding records, locate a prior result, an obstacle, a useful secondary lemma, and a proof in another file. Compare the actual sources. List any lost routes, unresolved notices or verification gaps before declaring the migration complete.

The index is disposable (`$XDG_CACHE_HOME/tcs/navigation`, normally `~/.cache/tcs/navigation`). It stores no research verdicts. Do not commit it. Reading and indexing never rewrite project files, fetch papers or certify proofs.
