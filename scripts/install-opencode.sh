#!/usr/bin/env bash
# Installs OpenCode agents and skills from the repo into ~/.config/opencode/

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OPENCODE_DIR="${HOME}/.config/opencode"

echo "Installing OpenCode agents and skills from: ${REPO_ROOT}"

mkdir -p "${OPENCODE_DIR}/agents"
mkdir -p "${OPENCODE_DIR}/skills"
mkdir -p "${OPENCODE_DIR}/commands"

# Agents and commands are copied flat, so the same prune applies: without it a
# removed agent lingers and stays spawnable. These two dirs are wholly repo-owned.
rm -f "${OPENCODE_DIR}/agents/"*.md "${OPENCODE_DIR}/commands/"*.md
find "${REPO_ROOT}/opencode/agents" -name "*.md" -exec cp -v {} "${OPENCODE_DIR}/agents/" \;
# <AI-Generated START>
# Full resync, same as install-agents.sh. cp -r never deletes, so remove (a)
# every skill the repo ships now and (b) every skill the last run installed, per
# the manifest -- (b) is what drops a skill that was deleted from the repo.
# Skills you added by hand are in neither list and are left untouched.
MANIFEST="${OPENCODE_DIR}/skills/.ai-toolkit-installed"
if [[ -f "${MANIFEST}" ]]; then
  while IFS= read -r name; do
    [[ -n "${name}" && "${name}" != */* && "${name}" != .* ]] && rm -rf "${OPENCODE_DIR:?}/skills/${name}"
  done < "${MANIFEST}"
fi
for d in "${REPO_ROOT}/skills/"*/; do rm -rf "${OPENCODE_DIR:?}/skills/$(basename "$d")"; done
cp -rv "${REPO_ROOT}/skills/"* "${OPENCODE_DIR}/skills/"
for d in "${REPO_ROOT}/skills/"*/; do basename "$d"; done > "${MANIFEST}"
# <AI-Generated END>
find "${REPO_ROOT}/opencode/commands" -name "*.md" -exec cp -v {} "${OPENCODE_DIR}/commands/" \;

echo "Done."
echo "  Agents   → ${OPENCODE_DIR}/agents/"
echo "  Skills   → ${OPENCODE_DIR}/skills/"
echo "  Commands → ${OPENCODE_DIR}/commands/"
echo ""
echo "Global config (manual — edit YOUR_USERNAME first):"
echo "  cp ${REPO_ROOT}/opencode/global/AGENTS.md ~/.config/opencode/AGENTS.md"
echo "  cp ${REPO_ROOT}/opencode/global/opencode.json ~/.config/opencode/opencode.json"
