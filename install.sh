#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="${SCRIPT_DIR}/skills"

if [[ ! -d "${SKILLS_SRC}" ]]; then
  echo "Error: skills directory not found at ${SKILLS_SRC}" >&2
  exit 1
fi

TARGETS=()
CUSTOM_HOME="${HOME}"

usage() {
  cat <<'EOF'
Faceless Viral Studio Installer (Free Open-Source Pack)

Usage:
  ./install.sh [OPTIONS]

Options:
  --claude        Install to ~/.claude/skills/
  --cursor        Install to ~/.cursor/skills/
  --codex         Install to ~/.codex/skills/
  --copilot       Install to ./.github/skills/ (current workspace)
  --grokbot       Install to ~/.grokbot/skills/
  --all           Install to all 5 platforms
  --home DIR      Override HOME directory (useful for testing/sandbox installs)
  -h, --help      Show this help message
EOF
}

if [[ $# -eq 0 ]]; then
  usage
  exit 0
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude)  TARGETS+=("claude") ;;
    --cursor)  TARGETS+=("cursor") ;;
    --codex)   TARGETS+=("codex") ;;
    --copilot) TARGETS+=("copilot") ;;
    --grokbot) TARGETS+=("grokbot") ;;
    --all)     TARGETS=("claude" "cursor" "codex" "copilot" "grokbot") ;;
    --home)
      shift
      CUSTOM_HOME="${1:?--home requires a directory path}"
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done

if [[ ${#TARGETS[@]} -eq 0 ]]; then
  echo "Error: no target platform selected (pass --claude, --cursor, --codex, --copilot, --grokbot, or --all)." >&2
  usage >&2
  exit 1
fi

install_to() {
  local dest="$1"
  mkdir -p "${dest}"
  local count=0
  for skill_dir in "${SKILLS_SRC}"/*/; do
    [[ -d "${skill_dir}" ]] || continue
    local name
    name="$(basename "${skill_dir}")"
    rm -rf "${dest}/${name}"
    cp -R "${skill_dir}" "${dest}/${name}"
    count=$((count + 1))
  done
  echo "  [OK] Installed ${count} skills -> ${dest}"
}

echo "Installing Faceless Viral Studio skills..."
for target in "${TARGETS[@]}"; do
  case "${target}" in
    claude)  install_to "${CUSTOM_HOME}/.claude/skills" ;;
    cursor)  install_to "${CUSTOM_HOME}/.cursor/skills" ;;
    codex)   install_to "${CUSTOM_HOME}/.codex/skills" ;;
    copilot) install_to "${PWD}/.github/skills" ;;
    grokbot) install_to "${CUSTOM_HOME}/.grokbot/skills" ;;
  esac
done
echo "Done. Restart or reload your agent session to pick up the new skills."
