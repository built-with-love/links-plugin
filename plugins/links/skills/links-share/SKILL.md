---
name: links-share
description: "This skill should be used when the user runs \"/links-share\" or asks for a tagged link or QR code for their links page: \"link for my resume\", \"QR code for my business card\", \"track visitors from LinkedIn\", \"link for my email signature\" or \"where are my visitors coming from\" setup."
metadata:
  version: "0.1.0"
---

# Tagged share links and QR codes

Read the `links-rules` skill first. Tags only show up in counts when `tracking.mode` is `cloudflare`.

1. Ask where they'll share the page (*Choices*, multi-select): Résumé (Recommended), LinkedIn profile, Email signature, Business card or print, Instagram bio, Other.
2. For each place, make a tag and a link: `https://<site>/?src=<tag>`. Tags are short and lowercase: `resume`, `linkedin`, `email`, `card`, `instagram`. Don't reuse `qr`; the page's own QR flip uses it.
3. For print (business cards, posters, slides), also make a QR code image for that tagged link with `segno`:
   `python3 -c "import segno; segno.make('<link>', error='m').save('qr-<tag>.png', scale=12, border=4)"`
   Use black on white. Offer an SVG too for print shops (`.svg`).
4. Show a short table: place, link, file (if any). Send the QR files.
5. Remind them in one line: the tag stays with the visitor while they browse the page, so a click on any link counts toward that source. links-stats shows the breakdown.
