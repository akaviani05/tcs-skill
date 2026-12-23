#!/usr/bin/env bash
# Install both skills as the current user. Only system packages require sudo.
set -euo pipefail

die() { echo "install: $*" >&2; exit 1; }

main() {
    local skills="$HOME/.agents/skills" bin="$HOME/.local/bin"
    local name cmd dest url base="${SKILLS_GIT_BASE:-}" pkg
    local -a missing=() elevate=() auth=()
    case "${1:-}" in
        --skip-deps) ;;
        "")
            command -v apt-get >/dev/null && command -v dpkg-query >/dev/null ||
                die "Install dependencies manually, then run with --skip-deps."
            for pkg in ca-certificates curl git python3 latexmk biber poppler-utils \
                texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended \
                texlive-fonts-extra texlive-science texlive-bibtex-extra \
                texlive-plain-generic texlive-xetex texlive-luatex; do
                if [[ $(dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null || :) != 'install ok installed' ]]; then
                    missing+=("$pkg")
                fi
            done
            if ((${#missing[@]})); then
                if ((EUID != 0)); then elevate=(sudo); fi
                "${elevate[@]}" apt-get update </dev/null
                "${elevate[@]}" apt-get install -y --no-install-recommends "${missing[@]}" </dev/null
            fi ;;
        *) die "Usage: bash install.sh [--skip-deps]" ;;
    esac
    python3 -c 'import sys; sys.exit(sys.version_info < (3,10))' || die "Python 3.10+ required"
    command -v git >/dev/null || die "Git required"
    mkdir -p "$skills" "$bin"
    export GIT_TERMINAL_PROMPT=0
    if [[ -z "$base" ]]; then
        base=https://github.com/akaviani05
        if command -v gh >/dev/null && gh auth token --hostname github.com >/dev/null 2>&1; then
            auth=(-c 'credential.https://github.com.helper=!gh auth git-credential')
        elif ! git ls-remote --exit-code "$base/tcs-skill.git" refs/heads/main >/dev/null 2>&1; then
            base=git@github.com:akaviani05
        fi
    fi
    for name in latex tcs; do
        dest="$skills/$name"
        cmd=$name
        if [[ $name == latex ]]; then cmd=texbuild; fi
        if [[ -e "$bin/$cmd" || -L "$bin/$cmd" ]]; then
            [[ -L "$bin/$cmd" && $(readlink "$bin/$cmd") == "$dest/scripts/$cmd" ]] ||
                die "Refusing to replace $bin/$cmd"
        fi
        if [[ -e "$dest" || -L "$dest" ]]; then
            [[ -d "$dest/.git" && ! -L "$dest" ]] || die "Existing installation at $dest; move it aside first."
            url=$(git -C "$dest" remote get-url origin)
            case "$url" in
                "$base/$name-skill.git"|"https://github.com/akaviani05/$name-skill.git"|"git@github.com:akaviani05/$name-skill.git") ;;
                *) die "Unexpected origin at $dest" ;;
            esac
            [[ $(git -C "$dest" branch --show-current) == main && -z $(git -C "$dest" status --porcelain) ]] ||
                die "Expected a clean main branch at $dest; preserve your changes first."
        fi
    done
    for name in latex tcs; do
        dest="$skills/$name"
        url="$base/$name-skill.git"
        if [[ -d "$dest/.git" ]]; then
            git "${auth[@]}" -C "$dest" pull --ff-only "$url" main
        else
            git "${auth[@]}" clone --branch main "$url" "$dest"
        fi
    done
    for cmd in texbuild tcs; do
        name=$cmd
        if [[ $cmd == texbuild ]]; then name=latex; fi
        [[ -x "$skills/$name/scripts/$cmd" ]] || die "Missing executable: $cmd"
        if [[ ! -L "$bin/$cmd" ]]; then ln -s "$skills/$name/scripts/$cmd" "$bin/$cmd"; fi
    done
    "$bin/tcs" --help >/dev/null
    "$bin/texbuild" doctor
    echo "Installed tcs and latex in $skills. Restart your agent to discover the skills."
    case ":$PATH:" in
        *":$bin:"*) ;;
        *) echo 'Add this to your shell profile and run it now: export PATH="$HOME/.local/bin:$PATH"' ;;
    esac
}

main "$@"
