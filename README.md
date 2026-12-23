# TCS research skill

Navigate papers, follow proofs across TeX files, and keep research findings in a consistent format.

## Install or update

Installs both TCS and [LaTeX](https://github.com/akaviani05/latex-skill) with dependencies on Ubuntu 22.04+ or Debian 12+.

```bash
curl -fsSL https://raw.githubusercontent.com/akaviani05/tcs-skill/main/install.sh | bash
```

Ensure `~/.local/bin` is on your `PATH`, then restart your agent.

If Git histories diverge, the installer saves the old checkout under `~/.agents/backups/` before replacing it. Uncommitted changes stop the install.

## Read a paper

Replace `paper.pdf` with a PDF, TeX master, source archive or keyword from `tcs list`.

```bash
tcs abstract paper.pdf
tcs outline paper.pdf             # Sections and theorem locations
tcs outline paper.pdf --kind lemma
tcs read paper.pdf L2 -B 10 --proof  # Include setup and likely proof
tcs grep -i 'potential|invariant' paper.pdf
```

Use IDs from the outline, not printed theorem numbers. Run `tcs guide` for more examples.

## Write a report

From an [initialized project](references/initialization.md), run `tcs new my-result`. Edit the generated file, publish it with `texbuild build report/STEM.tex`, then update the inventory and run `tcs check --names`.

[Agent instructions](SKILL.md) · [Reading guide](references/navigation.md) · [Research records](references/research-memory.md)
