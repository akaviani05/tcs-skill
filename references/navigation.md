# Reading with `tcs`

Use ordinary grep and read for loose files. `tcs` reads TeX archives, joined inputs, reports, PDF and text directly. `DOC` is a path, keyword or unique name fragment. `tcs list WORDS` filters keywords, paths and paper titles. Copy the last command printed to continue a long result.

## Find a passage and read around it

```sh
tcs grep -i 'cut|separator' DOC
tcs read DOC L2 --proof           # ID from a hit, label, file:line or @line
tcs read DOC parts/main.tex:8-40  # original file, including comments
tcs read DOC @80 -C 20            # joined lines, crossing file boundaries
tcs search "balanced cut" DOC     # literal phrase across line wraps
tcs read DOC page:8               # physical PDF page; page:first and page:last also work
```

Start without context. Both `grep` and `search` show one result per matching line, grouped in reading order:

```text
parts/main.tex
  12  L2  Exchange across a cut
  37  P4  …a balanced cut exists…
```

To follow the lemma use `tcs read DOC L2 --proof` or `tcs read DOC parts/main.tex:12 --proof`. `links` accepts the same single-line targets. If several blocks share a line, choose an ID. For just the original line, use `tcs read DOC parts/main.tex:12 -C0`. Add `-B 25 -A 10` for setup and discussion.

Add `-C 2` to grep for context (`>` marks hits). Previews shorten long lines and TeX headings; context skips blank lines, structural markup and drawing code around figure labels. `--full` restores complete lines and context with joined `@` numbers. In a PDF, `p.8 @412` is physical page 8, extracted line `@412`.

`grep` uses case-sensitive Python regex; use `-F` for literal TeX, `-i` to ignore case. `search` ignores case and layout spaces by default. Omit `DOC` only for authorized project-wide searches. `-l` lists matching documents.

## Discover techniques

`tcs intro DOC` reads the abstract, introduction and likely overviews. Use `tcs abstract DOC` for just the abstract and `intro DOC --no-abstract` to continue. `tcs outline DOC` places theorems among section headings. It favors titles and descriptive labels over repeated setup. Add `--full` for statement previews, labels and joined line numbers. Check appendices, remarks and examples for unexpected techniques.

## Follow an idea

```sh
tcs outline DOC --in S3          # all items in a section
tcs outline DOC --kind lemma     # also try remark, observation, algorithm
tcs links DOC L2                 # neighbors, explicit refs, uses, macros
tcs read DOC L2 -B 30 -A 5      # preceding setup and following discussion
```

`outline --all` includes all recognized blocks. IDs are local to the view: `S` sections, `H` paragraphs, `L` lemmas, `T` theorems, `D` definitions, `P` proofs. Arrows suggest proof associations. `tcs read DOC lemma:4.2` looks for the printed number in the PDF and suggests TeX matches. Verify them.

`intro` and block reads show a caption and ID in place of long captioned figures. Use `tcs read DOC FIG1` for the whole figure, or `--full` on the original command. Original file and `@` line reads always retain the code. When changing views or adding `--full`, restart the selection without a previous offset.

## When references run out

```sh
tcs files DOC                    # coverage, notices and available master choices
tcs grep -i 'cut|separator' DOC --files
tcs grep '\\label\{' DOC -g 'parts/*.tex'
tcs search "balanced cut" DOC --pdf
```

`-g` or `--files` searches raw inputs, including unused drafts in a folder or archive. A loose master loads only reachable inputs. For multiple masters choose a printed `--main path.tex` or pass the individual master as `DOC`. For a nested paper, link the master directly in the [register](research-memory.md#what-goes-in-literaturemd). `tcs doctor` locates the running skill and any separate local installation.

Read surrounding prose, preceding definitions, entire sections and appendices. Try alternate terminology, labels or notation. `tcs read DOC` starts at the body. `--pdf` switches to extracted PDF text; keep that flag when using its IDs or `@` lines. Check uncertain extraction against the source, or record the verification gap. Follow the LaTeX skill for figure inspection. An empty search proves nothing.

For verification, check complete statements and proofs against the pinned source. A neighboring proof, printed match or reference list may be wrong or incomplete. Cite stable labels, sections, file names and printed pages, never generated IDs alone.
