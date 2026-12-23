# Project initialization

Inspect the target and applicable instructions. Preserve supplied files and established records. Start with the actual prompt and label provisional choices and unknowns. Ask only about ambiguities that affect the assigned work.

Capture the problem (objects, admissible instances, inputs, outputs, feasibility, objective or predicate), target guarantee, model (representation, parameters, randomness, error, complexity and hardness assumptions), supplied baseline and sources, first assignment, audience, deliverables, template overrides, and deadlines. Separate the long-term goal from the first assignment. Mark supplied baselines unverified and incomplete source identifiers unresolved. Use project-specific facts and paths.

## Scope the first assignment

- **Setup only.** Create the requested workspace and records. List supplied literature as unread and leave verification pending.
- **Introductory verification.** Check definitions, baseline statements, assumptions, versions, and corrections against authorized primary sources. Produce the requested analysis or report.
- **Literature review.** Follow the [source workflow](../SKILL.md#establish-and-use-the-literature) within the assigned topic or named-source limit.
- **Technical work.** Set up what it needs and proceed with the assigned argument. Verify its prerequisites within scope.

Setup alone confers no source permissions. Record authorized scope, including topic and limits. Directly relevant papers within an assigned topic can be reviewed without separate approval. If expansion becomes necessary and authorization is unclear, ask while working with available sources. Honor pinned versions, record routine version choices explicitly, and consult the supervisor if differences materially change the target.

## Install the skill and write standing instructions

Default to a complete project-local copy at `.agents/skills/tcs/` (entrypoint, references, assets, and agents metadata). Copy with filesystem tools and check resources exist. Reuse an existing installation and preserve its selected version unless authorized to update. For an explicitly chosen shared installation, verify the actual entrypoint and bundled resources in the target environment. Loading the rationale or template is unnecessary for setup.

Put this block near the start of generated `AGENTS.md`, replacing the link for a verified shared installation:

```markdown
## Required TCS workflow

Every agent, including authorized subagents, must read and follow [the TCS skill](.agents/skills/tcs/SKILL.md) before substantive work in a new session. Invoke `$tcs` when supported or open the linked entrypoint directly. Reuse the current version if already read in context. Load the references required for each task before doing that work. Then read `PREFERENCES.md`, `SUMMARY.md`, `LITERATURE.md`, and the relevant reports and source arguments. The supervisor selects the research direction. Historical questions confer no assignments, and mandatory reading confers no delegation authority.
```

Record the problem, justified working definition, target, unsettled scope and unverified baselines. Make standing rules usable by recording project-specific choices for supervision, claim status and evidence, source scope and versions, writing and template, report naming and location, scratch location, build, record updates and handoff, and delegation authorization and coordination. Use the linked skill for the general workflow. Keep current assignments and results in the summary.

## Create and check the records

Use existing conventions or these defaults. Honor a narrower requested file list and identify deferred records. Create directories as needed.

| Path | Initial content or purpose |
| --- | --- |
| `AGENTS.md` | Mandatory reading and standing choices above. |
| `PREFERENCES.md` | [Supervisor preferences](../SKILL.md#supervisor-preferences), with both sections. Mark a section with no known preferences as “None recorded.” |
| `SUMMARY.md` | Date, problem/model, latest assignment and status, supplied baselines awaiting verification, verified results, exact obligations, and evidence links. State when no result has been established. Keep future directions separate. Preserve past results and corrections. |
| `LITERATURE.md` | Authorized scope and version policy. For each source record known citation, identifier/link, local path, relevance, version and reading status. Mark missing selections and unread work. Add evidence and locators through the source workflow. Track authorization, retrieval, reading and verification separately. |
| `report/`, `report/README.md` | Reports and assets, with an inventory created alongside the directory. Use [report conventions](reports-and-records.md). |
| `literature/sources/` | Authorized primary files and provenance. |
| `scratch/` | Code, inputs, outputs, certificates and reproduction notes. |

Check available tools and record the actual build command and cache configuration where known. Use the bundled template when creating a report, or preserve and copy the user or venue template. The complete package supplies the needed guidance and assets.

Compare the setup with the prompt. Verify the mandatory-reading link and complete package from a new agent's perspective, links to records, mode-specific routing, and dependencies. Record missing installations and repair them within scope before claiming setup complete. Report files created, the first assignment, unresolved choices and missing dependencies. Continue any authorized research.
