# TCS research skill

Research workflow, paper navigation, project records and report templates. The installer sets up both this skill and [LaTeX](https://github.com/akaviani05/latex-skill), including the `tcs` and `texbuild` commands.

## Install or update

Run as your regular user on Ubuntu 22.04+ or Debian 12+ with `curl`. Missing system dependencies (including TeX Live, fonts, Biber and Poppler) are installed with apt using sudo when needed. Allow several GB for a fresh TeX installation. For a machine already provisioned with Python 3.10+, Git and the TeX tools, replace `bash` at the end of a pipeline with `bash -s -- --skip-deps`.

**Private repositories with GitHub CLI:** sign in with `gh auth login` using an account with read access to both repositories.

```bash
gh api -H 'Accept: application/vnd.github.raw+json' 'repos/akaviani05/tcs-skill/contents/install.sh?ref=main' | bash
```

**Private repositories with SSH:** use your GitHub SSH key without GitHub CLI:

```bash
mkdir -p "$HOME/.agents/skills"
git clone git@github.com:akaviani05/tcs-skill.git "$HOME/.agents/skills/tcs"
bash "$HOME/.agents/skills/tcs/install.sh"
```

**Public repositories:**

```bash
curl -fsSL https://raw.githubusercontent.com/akaviani05/tcs-skill/main/install.sh | bash
```

**Private curl** with GitHub CLI credentials:

```bash
curl -fsSL -H "Authorization: Bearer $(gh auth token)" \
  -H 'Accept: application/vnd.github.raw+json' \
  'https://api.github.com/repos/akaviani05/tcs-skill/contents/install.sh?ref=main' | bash
```

The [installer](install.sh) uses authenticated GitHub CLI, HTTPS Git credentials or SSH. To force SSH set `export SKILLS_GIT_BASE=git@github.com:akaviani05`. It installs Git checkouts under `~/.agents/skills/{tcs,latex}` and symlinks under `~/.local/bin`. Add `export PATH="$HOME/.local/bin:$PATH"` to your shell profile if needed. Restart your agent and load [TCS](SKILL.md) or LaTeX in clients supporting this skills directory.

Rerun `bash ~/.agents/skills/tcs/install.sh` to fast-forward clean installations. Existing unrelated directories, commands and modified checkouts are protected.

## Use

In a research project start with `tcs guide`, `tcs list` and `tcs outline DOC`. For a new workspace see [initialization](references/initialization.md). Use `tcs new SLUG` to create a dated TCS report, `texbuild build report/STEM.tex` to publish a checked PDF and `tcs check --names` to validate project records.

Run `python3 tests/test_tcs.py` from this repository for integration tests.
