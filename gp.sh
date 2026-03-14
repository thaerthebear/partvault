#!/data/data/com.termux/files/usr/bin/bash
# ═══════════════════════════════════════════════════
#  gp — Git Push Shortcut
#  Usage: gp "your commit message"
#         gp          (auto-generates message from changes)
# ═══════════════════════════════════════════════════

MSG="${1:-}"

if [ -z "$MSG" ]; then
  # Auto-generate commit message from changed files
  CHANGED=$(git diff --name-only HEAD 2>/dev/null | head -3 | tr '\n' ', ' | sed 's/,$//')
  ADDED=$(git ls-files --others --exclude-standard | head -2 | tr '\n' ', ' | sed 's/,$//')
  
  if [ -n "$ADDED" ]; then
    MSG="feat: add $ADDED"
  elif [ -n "$CHANGED" ]; then
    MSG="update: $CHANGED"
  else
    MSG="chore: $(date '+%Y-%m-%d %H:%M')"
  fi
fi

# Stage everything, commit, push — silent unless error
git add -A && \
git commit -m "$MSG" --quiet && \
git push origin HEAD --quiet && \
echo "✓ Pushed → $(git remote get-url origin | sed 's/.*github.com\///' | sed 's/.git$//')" || \
echo "✗ Push failed — run: git pull --rebase && gp"
