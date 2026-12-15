#!/usr/bin/env bash
# Installs Claude agents and skills from the repo into the active Claude profile.
#
# Target defaults to ~/.claude and follows CLAUDE_CONFIG_DIR when set — the same
# variable Claude Code itself uses to pick a profile. To deploy a second profile:
#   CLAUDE_CONFIG_DIR=~/.claude-work scripts/install-claude.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-${HOME}/.claude}"

echo "Installing Claude agents and skills from: ${REPO_ROOT}"
echo "                                    into: ${CLAUDE_DIR}"

mkdir -p "${CLAUDE_DIR}/agents"
mkdir -p "${CLAUDE_DIR}/skills"
mkdir -p "${CLAUDE_DIR}/commands"

# Agents and commands are copied flat, so the same prune applies: without it a
# removed agent lingers and stays spawnable. These two dirs are wholly repo-owned.
rm -f "${CLAUDE_DIR}/agents/"*.md "${CLAUDE_DIR}/commands/"*.md
find "${REPO_ROOT}/claude/agents" -name "*.md" -exec cp -v {} "${CLAUDE_DIR}/agents/" \;
# <AI-Generated START>
# Full resync, same as install-agents.sh. cp -r never deletes, so remove (a)
# every skill the repo ships now and (b) every skill the last run installed, per
# the manifest -- (b) is what drops a skill that was deleted from the repo.
# Skills you added by hand are in neither list and are left untouched.
MANIFEST="${CLAUDE_DIR}/skills/.ai-toolkit-installed"
if [[ -f "${MANIFEST}" ]]; then
  while IFS= read -r name; do
    [[ -n "${name}" && "${name}" != */* && "${name}" != .* ]] && rm -rf "${CLAUDE_DIR:?}/skills/${name}"
  done < "${MANIFEST}"
fi
for d in "${REPO_ROOT}/skills/"*/; do rm -rf "${CLAUDE_DIR:?}/skills/$(basename "$d")"; done
cp -rv "${REPO_ROOT}/skills/"* "${CLAUDE_DIR}/skills/"
for d in "${REPO_ROOT}/skills/"*/; do basename "$d"; done > "${MANIFEST}"
# <AI-Generated END>
find "${REPO_ROOT}/claude/commands" -name "*.md" -exec cp -v {} "${CLAUDE_DIR}/commands/" \;
cp -v "${REPO_ROOT}/claude/global/statusline.sh" "${CLAUDE_DIR}/statusline.sh"
chmod +x "${CLAUDE_DIR}/statusline.sh"

echo "Done."
echo "  Agents      → ${CLAUDE_DIR}/agents/"
echo "  Skills      → ${CLAUDE_DIR}/skills/"
echo "  Commands    → ${CLAUDE_DIR}/commands/"
echo "  Status line → ${CLAUDE_DIR}/statusline.sh"
echo ""
echo "Global config (manual — edit YOUR_USERNAME first):"
echo "  mkdir -p ~/.claude/hooks && cp ${REPO_ROOT}/claude/global/hooks/*.sh ~/.claude/hooks/ && chmod +x ~/.claude/hooks/*.sh"
echo "  cp ${REPO_ROOT}/claude/global/CLAUDE.md ~/.claude/CLAUDE.md"
echo "  Merge ${REPO_ROOT}/claude/global/settings.json (permissions + hooks + status line) into"
echo "  ~/.claude/settings.json — see claude/global/README.md for the jq one-liner that keeps your"
echo "  own keys and fills in YOUR_USERNAME."
