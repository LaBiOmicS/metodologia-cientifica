#!/usr/bin/env sh
# Hook de início de sessão (Claude Code): informa a fase do projeto de pesquisa.
# Silencioso fora de um projeto (sem projeto.yaml) e nunca interrompe a sessão.
DIR="${CLAUDE_PROJECT_DIR:-.}"
[ -f "$DIR/projeto.yaml" ] || exit 0
SCRIPT="$(dirname "$0")/../scripts/estado.py"
if command -v uv >/dev/null 2>&1; then
    uv run --quiet "$SCRIPT" "$DIR" --hook 2>/dev/null || true
elif command -v python3 >/dev/null 2>&1; then
    python3 "$SCRIPT" "$DIR" --hook 2>/dev/null || true
else
    python "$SCRIPT" "$DIR" --hook 2>/dev/null || true  # Windows costuma ter só 'python'
fi
exit 0
