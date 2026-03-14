# CLAUDE.md — PartVault Project Context
# !! READ ONCE. DO NOT RE-READ OR RE-LOOKUP ANYTHING IN THIS FILE. !!

## Identity
- Owner: Thaer Mohammed
- GitHub handle: thaerthebear
- Mac Mini hostname: BearLABs-Mac-mini | user: bearlab
- Remote access: Tailscale

## Active Repos (use exact names, no lookup needed)
| Repo | Branch | Deploy |
|------|--------|--------|
| partvault | main | Cloudflare Pages |
| launchify-site | main | Cloudflare Pages |
| vyne-rentals | main | Cloudflare Pages |
| tgrsellz-webapp | main | Cloudflare Pages |

## Default Git Config (already set — skip re-setup)
- email: (already in ~/.gitconfig)
- name: thaerthebear
- remote origin: https://github.com/thaerthebear/<REPO>

## Stack (never suggest alternatives, use these)
- Frontend: HTML/CSS/JS or Next.js + Tailwind
- Deploy: Cloudflare Pages
- Automation: n8n (localhost, port 5678)
- Process manager: PM2
- Fonts: Bebas Neue + DM Mono
- Theme: Always dark

## Token Rules (STRICT)
1. NEVER re-read files already in context
2. NEVER run `cat` on files you just wrote
3. NEVER run `git status` before a push — just push
4. NEVER explain what you're about to do — just do it
5. NEVER ask clarifying questions — infer and execute
6. Batch all git commands: add + commit + push = ONE block
7. If error occurs: fix inline, re-push. No explanations.

## GitHub Push Template (copy-paste ready)
```bash
cd /path/to/repo && git add -A && git commit -m "feat: $MSG" && git push origin main
```

## Commit Message Format (auto-infer from changes)
- New file: "feat: add <filename>"
- Edit: "fix: update <what changed>"
- Multiple: "chore: update <count> files — <summary>"
- Website: "deploy: <project> — <one line description>"
