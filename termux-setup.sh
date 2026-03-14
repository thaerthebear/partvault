#!/data/data/com.termux/files/usr/bin/bash
# ═══════════════════════════════════════════════════
#  PartVault — Android/Termux One-Time Setup
#  Run once: bash termux-setup.sh
#  After this: Claude Code has full GitHub access
# ═══════════════════════════════════════════════════

set -e

echo "▸ Updating packages..."
pkg update -y -q && pkg upgrade -y -q

echo "▸ Installing deps..."
pkg install -y -q git nodejs openssh python ffmpeg

echo "▸ Installing Claude Code..."
npm install -g @anthropic-ai/claude-code 2>/dev/null || true

# ── Git identity (uses your handle) ──────────────
git config --global user.name "thaerthebear"
git config --global user.email "thaer@bearlab.dev"  # update if needed
git config --global init.defaultBranch main
git config --global pull.rebase true
git config --global push.autoSetupRemote true

# ── Credential cache (24hr — no repeat auth) ─────
git config --global credential.helper 'cache --timeout=86400'

# ── Token setup ──────────────────────────────────
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Paste your GitHub Personal Access Token"
echo "  (Settings → Developer settings → PAT → Fine-grained)"
echo "  Needs: Contents read+write, Metadata read"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
read -rsp "Token (hidden): " GITHUB_TOKEN
echo ""

# Save to env
echo "" >> ~/.bashrc
echo "# PartVault GitHub" >> ~/.bashrc
echo "export GITHUB_TOKEN=$GITHUB_TOKEN" >> ~/.bashrc
echo "export GH_TOKEN=$GITHUB_TOKEN" >> ~/.bashrc

# Configure git to use token automatically
git config --global url."https://thaerthebear:${GITHUB_TOKEN}@github.com/".insteadOf "https://github.com/"

# ── Anthropic key for Claude Code ─────────────────
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
read -rsp "Anthropic API Key (hidden): " ANTHROPIC_KEY
echo ""
echo "export ANTHROPIC_API_KEY=$ANTHROPIC_KEY" >> ~/.bashrc
echo "export ANTHROPIC_BASE_URL=https://api.anthropic.com" >> ~/.bashrc

# ── Reload shell ──────────────────────────────────
source ~/.bashrc

# ── Create workspace ─────────────────────────────
mkdir -p ~/repos && cd ~/repos

echo ""
echo "▸ Testing GitHub connection..."
curl -sf -H "Authorization: Bearer $GITHUB_TOKEN" \
  "https://api.github.com/user" | python3 -c \
  "import sys,json; u=json.load(sys.stdin); print(f'  ✓ Logged in as: {u[\"login\"]}')" \
  2>/dev/null || echo "  ✗ Check your token"

echo ""
echo "══════════════════════════════════════════"
echo "  ✓ Setup complete"
echo ""
echo "  Start Claude Code:"
echo "    cd ~/repos && claude"
echo ""
echo "  Clone your repo:"
echo "    git clone https://github.com/thaerthebear/partvault"
echo "    cd partvault && claude"
echo ""
echo "  Push shortcut (in Claude Code chat):"
echo "    /project:push"
echo "    or just type: push to github"
echo "══════════════════════════════════════════"
