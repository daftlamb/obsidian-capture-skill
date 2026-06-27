#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
skill_dir="$repo_dir/obsidian-capture"

install_link() {
  local target="$1"
  mkdir -p "$(dirname "$target")"
  if [[ -L "$target" ]]; then
    rm "$target"
  elif [[ -e "$target" ]]; then
    echo "Target already exists and is not a symlink: $target" >&2
    echo "Move it aside, then run this installer again." >&2
    return 1
  fi
  ln -s "$skill_dir" "$target"
  echo "Linked $target -> $skill_dir"
}

install_link "$HOME/.codex/skills/obsidian-capture"
install_link "$HOME/.agents/skills/obsidian-capture"

echo
echo "Installed Obsidian Capture skill."
echo "Next: create ~/.config/obsidian-capture/config.json or set OBSIDIAN_VAULT."
