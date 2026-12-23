# Reading with `tcs`

Run from the project. `DOC` is a keyword from `tcs list`, a unique ID fragment or a path to a TeX master, folder, archive, PDF or text. The same commands work on reports. Indexing is automatic and local.

## Get oriented

```sh
tcs abstract DOC
tcs outline DOC
tcs intro DOC --no-abstract
```

The default outline places theorems among the section headings, with IDs and file/line or page positions. At the start of a review read the actual introductions and technical overviews. `intro` suggests sections, replacing long captioned figures with captions and a jump; `--full` keeps the code. Check the outline for appendices and unexpected techniques.

## Follow an idea

```sh
tcs outline DOC --in S3          # all items in a section
tcs outline DOC --kind lemma     # also try remark, observation, algorithm
tcs read DOC L2 --proof          # statement and possible proofs
tcs links DOC L2                 # neighbors, explicit refs, uses, macros
tcs read DOC L2 -B 30 -A 5      # preceding setup and following discussion
tcs read DOC @80:135 -n          # inclusive expanded lines, numbered
tcs read DOC parts/main.tex:8:40 # original file lines, including comments
```

`tcs outline DOC --all` includes all recognized lemmas, definitions, proofs, remarks and minor headings. It can be long; use it only when needed. IDs are local to the current view: `S` sections, `H` paragraphs, `L` lemmas, `T` theorems, `D` definitions, `P` proofs. Copy others from the output. Use a TeX label directly or `label:name`. For printed numbers, `tcs read DOC lemma:4.2` looks in the PDF and suggests TeX matches. Verify them. `page:8` selects a physical page.

## When references run out

```sh
tcs search "balanced cut" DOC    # literal, ignores case and layout spaces
tcs grep -i 'cut|separator' DOC -C 2
tcs grep '\\label\{' DOC -g 'parts/*.tex'
tcs grep -il 'transfer|rerout'   # all local papers and reports in scope
```

`grep` (or `search --regex`) uses Python regex, case-sensitive by default. Omit DOC only for authorized project-wide searches. `-g` or `--files` searches raw inputs, including unused drafts. `--pdf` switches to extracted text. Repeat with the printed `--skip` (rows) or `--offset` (characters) to continue.

Read surrounding prose, preceding definitions, entire sections and appendices. Try alternate terminology, labels or notation. `tcs files DOC` shows missing inputs, other masters and unjoined files. Use `--main path.tex` to select a master. With incomplete markup try `read DOC body`, original files or the PDF. For scans, figures and ambiguous extraction inspect rendered pages. An empty search proves nothing.

For verification, check complete statements and proofs against the pinned source. A neighboring proof, printed match or reference list may be wrong or incomplete. Cite stable labels, sections, file names and printed pages, never generated IDs alone.
