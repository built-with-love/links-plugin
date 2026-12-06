---
name: links-rules
description: "This skill should be used whenever a links-plugin task touches the user's links page: before running links-setup, links-build, links-update, links-deploy, links-share or links-stats, or when the user says \"update my links page\", \"change my links\", \"my link in bio page\" or edits links.json. It holds the standing rules, the file layout and the links.json format."
metadata:
  version: "0.1.0"
---

# Links plugin: standing rules

The links plugin builds a person's own multi-section links page (like Linktree, but self-hosted). Claude drafts, builds, checks and explains. The user decides what goes on the page, owns the domain and the hosting account, and approves anything that publishes.

## 1. Files

One project folder per page. Keep it in a Git repository when the user deploys from GitHub.

| File | What it is | Who edits it |
|---|---|---|
| `links.json` | Everything on the page: profile, sections, links, colors, tracking | Claude, through the skills |
| `photo.jpg` (any name) | The user's photo, as supplied | The user |
| `site/` | The built page: `index.html`, `go.json`, `avatar.jpg` | Only `build.py`. Never edit by hand |
| `worker.js`, `wrangler.jsonc` | Cloudflare Worker that serves the page and counts clicks | Copied from `references/` by links-deploy |

The scripts live next to this file: `scripts/build.py` (build), `scripts/stats.py` (click counts). The page template is `references/template.html` and the `links.json` format is in `references/schema.md`. Read the schema before writing or changing `links.json`.

Never edit `site/index.html` directly. Change `links.json` and rebuild, so the next build doesn't wipe the change.

## 2. Building

- Run `python3 <this skill>/scripts/build.py links.json --out site`. It needs `segno` (and `pillow` when there is a photo): `pip install segno pillow`.
- For a local look, also build `--out preview --preview`. Preview uses direct links, so it works when opened as a file. Don't deploy the preview folder.
- `build.py` prints a short report. Relay any color it adjusted ("light mode uses #8a0000 for readability") in plain words.
- After every build, check the page: open it (or screenshot it) at phone width (390px) and desktop width (1200px), in light and dark mode. Confirm the QR code decodes to the page address when you can run a QR reader.

## 3. Content rules

- Don't put the user's email address or phone number on the page unless they ask for it. Pages get scraped.
- Every link opens in a new tab and says so to screen readers. The builder handles this.
- Section titles are short (1 to 3 words). Subtitles are one short line.
- 1 to 4 sections. 2 or 3 is the sweet spot; 4 shows as a 2×2 grid on desktop. Everything stacks on phones.
- Keep link slugs stable once the page is live. A slug is the `/go/<slug>` address and the key for its click counts. Renaming a slug breaks QR codes and old shares and starts its count at zero.
- Colors: accept what the user picks. If it fails the 4.5:1 contrast check, the builder picks a readable shade for text and icons; tell the user, and offer to keep theirs anyway with `accentDark` or a darker `accent`.

## 4. Tracking and privacy

- `tracking.mode` is `cloudflare` (counts clicks through `/go/` links and a Worker) or `none` (direct links, works on any static host).
- The Worker counts only: the kind (view or click), the link slug, the `?src=` tag and the visitor's country. No cookies, no IP addresses, no personal data. Say this plainly when the user asks about privacy. Don't call it legal advice or promise compliance with a specific law.
- `?src=` tags are short, lowercase and descriptive: `resume`, `linkedin`, `email`, `card`, `qr`. The QR code on the page already uses `qr`.

## 5. Approvals

Never deploy, push to GitHub, change DNS or delete files without the user's go-ahead in this conversation. Building and previewing locally are fine without asking.

## 6. How to ask

- One question per message. Wait for the answer before the next.
- Offer 2 to 4 tappable choices with the recommended one first, labeled "(Recommended)", when a question has likely answers. Use the client's multiple-choice tool when there is one.
- Take extra answers when given and never re-ask.
- Accept "skip" and move on.
- After the third question, show a one-line tally: what's captured, what's next.
