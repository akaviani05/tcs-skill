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

Replace `paper.pdf` with a PDF, TeX master, source archive or keyword. Use `tcs list WORDS` to find papers by title, keyword or path.

```bash
tcs grep -i 'potential|invariant' paper.pdf
tcs read paper.pdf @80 -C 20      # Use an @line from grep
tcs read paper.pdf page:3
tcs outline paper.pdf             # Sections and theorem locations
tcs outline paper.pdf --kind lemma
tcs read paper.pdf L2 -B 10 --proof  # Include setup and likely proof
```

For original TeX lines inside an archive, use `tcs read paper.tar.gz parts/main.tex:10-40`. To follow a result, use `tcs read paper.tar.gz parts/main.tex:12 --proof`. Add `-C 2` to grep for context or `--full` for complete lines. Use IDs from the same view, not printed theorem numbers. Run `tcs guide` for more examples.

## Write a report

From an [initialized project](references/initialization.md), run `tcs new my-result`. Edit the generated file, publish it with `texbuild build report/STEM.tex`, then update the inventory and run `tcs check --names`.

[Agent instructions](SKILL.md) · [Reading guide](references/navigation.md) · [Research records](references/research-memory.md)
