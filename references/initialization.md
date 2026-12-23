# Project initialization

Inspect the target and applicable instructions. Read [Research memory](research-memory.md). Preserve supplied files and established records. Start with the actual prompt and label provisional choices and unknowns. Ask only about ambiguities that affect the assigned work.

Capture the problem (objects, admissible instances, inputs, outputs, feasibility, objective or predicate), target guarantee, model (representation, parameters, randomness, error, complexity and hardness assumptions), supplied baseline and sources, first assignment, audience, deliverables, template overrides, and deadlines. Separate the long-term goal from the first assignment. Mark supplied baselines unverified and incomplete source identifiers unresolved. Use project-specific facts and paths.

## Scope the first assignment

- **Setup only.** Create the requested workspace and records. List supplied literature as unread and leave verification pending.
- **Introductory verification.** Check definitions, baseline statements, assumptions, versions, and corrections against authorized primary sources. Produce the requested analysis or report.
- **Literature review.** Follow the [source workflow](../SKILL.md#establish-and-use-the-literature) and [reading guide](navigation.md) within the assigned topic or named-source limit. Start with introductions and overviews across the relevant papers. Deepen the review around mechanisms and evidence, including less prominent results.
- **Technical work.** Set up what it needs and proceed with the assigned argument. Verify its prerequisites within scope.

Setup alone confers no source permissions. Record authorized scope, including topic and limits. Directly relevant papers within an assigned topic can be reviewed without separate approval. If expansion becomes necessary and authorization is unclear, ask while working with available sources. Honor pinned versions, record routine version choices explicitly, and consult the supervisor if differences materially change the target.

## Install the skill and write standing instructions

Reuse an existing installation and preserve its selected version unless authorized to update. For personal projects with the shared skill available, verify the entrypoint, bundled resources and `tcs` executable. For a portable or pinned project, copy the complete skill to `.agents/skills/tcs/` (entrypoint, preferences, references, scripts, assets, tests and agents metadata; omit repository internals, caches and temporary migration notes). Use its own `scripts/tcs` so the command matches the selected skill. Check `texbuild` before report production.

Put this block near the start of generated `AGENTS.md`, replacing the link for a verified shared installation:

```markdown
## Required TCS workflow

Every agent, including authorized subagents, must follow [the TCS skill](.agents/skills/tcs/SKILL.md) before substantive work in a new session. Invoke `$tcs` if it resolves to this installation or open the linked entrypoint. Reuse current readings. Load the applicable references, read project preferences, summary and literature index, then follow relevant evidence. The supervisor chooses the direction. Historical questions confer no assignments or delegation authority.
```

Keep standing instructions short. Add project-specific constraints and actual command paths. Inherit general workflow from the skill. Put the current problem, assignments and results in the summary and source scope in the literature index.

## Create and check the records

Copy [SUMMARY.md](../assets/SUMMARY.md) and [LITERATURE.md](../assets/LITERATURE.md) for missing records. Fill the placeholders following [Research memory](research-memory.md); keep the exact headings and field order. Never overwrite an existing record with a blank template. Honor a narrower requested file list and identify deferred records. Create directories as needed.

| Path | Initial content or purpose |
| --- | --- |
| `AGENTS.md` | Mandatory reading and standing choices above. |
| `PREFERENCES.md` | Link to the selected installation's [shared preferences](../PREFERENCES.md) using the actual project-relative or absolute path. Add only confirmed local choices and overrides. Omit empty sections. |
| `SUMMARY.md` | Goal, model, date, current question and motivation, status, exact obstacle, relevant results and evidence links. Mark unknowns and distinguish deferred work. |
| `LITERATURE.md` | Authorized scope, pinned versions, keyword links, useful ideas and reading status. Mark unselected or unread work. Follow the [register format](research-memory.md#what-goes-in-literaturemd). |
| `report/`, `report/README.md` | Reports and assets, with an inventory created alongside the directory. Use [report conventions](reports-and-records.md). |
| `literature/sources/` | Authorized primary files and provenance. |
| `scratch/` | Code, inputs, outputs, certificates and reproduction notes. |

Verify `tcs list` and `tcs check --names` from the root. When authorized to read the collection, `tcs index` precomputes the local cache; individual commands also work without that step. Keep source scope narrow when requested.

Record one [production workflow](reports-and-records.md#production) in the inventory. Default to `tcs new SLUG` and `texbuild build report/STEM.tex`. `texbuild` needs no `.latexmkrc`. If supporting manual previews, ignore `/report/.build/` in Git and configure the preview directory without overwriting an existing recipe.

Compare the setup with the prompt. Verify the mandatory-reading link and complete package from a new agent's perspective, links to records, mode-specific routing, and dependencies. Record missing installations and repair them within scope before claiming setup complete. Report files created, the first assignment, unresolved choices and missing dependencies. Continue any authorized research.
