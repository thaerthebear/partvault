# CLAUDE CODE — ANDROID GITHUB PUSH PROMPT
# ══════════════════════════════════════════
# Copy the block between the dashes and paste into Claude Code on Android
# Works for ANY repo in ~/repos/
# ──────────────────────────────────────────

Push all changes in this repo to GitHub.

Rules:
- Run exactly: git add -A && git commit -m "<auto>" && git push origin main
- Auto-generate commit message from changed filenames (no lookup, infer from context)
- If branch is behind: git pull --rebase first, then push
- Do NOT read files, do NOT cat, do NOT git status
- Report only: ✓ pushed or ✗ error + one-line fix

Execute now.

# ──────────────────────────────────────────
# ALTERNATIVE — if you want to specify message:
# ──────────────────────────────────────────

Push all changes. Commit message: "feat: add partvault site — search + order flow"
git add -A && git commit && push. No explanation.

# ──────────────────────────────────────────
# SETUP PROMPT — Paste this FIRST TIME only:
# ──────────────────────────────────────────

One-time setup. Do not re-run:
1. git config user.name "thaerthebear"  
2. git config user.email "thaer@bearlab.dev"
3. git config credential.helper 'cache --timeout=86400'
4. git config pull.rebase true
Run all 4 silently. Confirm: ✓ git configured
