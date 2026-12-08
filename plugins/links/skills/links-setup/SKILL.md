---
name: links-setup
description: "This skill should be used when the user runs \"/links-setup\", says \"set up my links page\", \"make me a Linktree\", \"build a link in bio page\", \"replace my Linktree\", or wants to start a new links page or redo its sections from scratch."
metadata:
  version: "0.1.0"
---

# Set up a links page

Interview the user, write `links.json`, then hand off to links-build. Read the `links-rules` skill first, including "How to ask" and `references/schema.md`.

## Before the first question

0. Show this notice once, word for word, before anything else: "Heads up: Links is free and provided as is, with no guarantees. Use it at your own risk. You're responsible for your page, your domain and your Cloudflare and GitHub accounts. The full disclaimer is in the plugin's README." Then carry on. Do not ask the user to accept it.
1. Ask where the project should live (*Choices*: A new folder here (Recommended), A GitHub repo I'll name, A folder on my computer). If `links.json` already exists there, ask whether to update it (run links-update instead) or start over.
2. If the user has an existing links page (on another link-in-bio site, or their own site), ask for its address and read it with a web fetch. Use what's there to pre-fill the answers below and say what you found. Ask them to confirm instead of retyping.
3. Explain once: "Say *skip* for anything you want to leave for later."

## Show the two-role example

Before asking about sections, show this example so the user can picture the layout. Keep it short:

> **Example: Product Manager + Photographer**
> Section 1, *Product Management*: Portfolio, LinkedIn, Résumé, then a small "Lab & Notebook" group (articles, a side project, a podcast).
> Section 2, *Photography*: Fine art site, Instagram, Prints & inquiries, then "Featured galleries" as small buttons, plus an award line.
>
> **Another example: Real estate agent + Podcaster**
> Section 1, *Homes*: Current listings, Book a showing, Reviews, Home value estimate.
> Section 2, *The Podcast*: Latest episode, Spotify, Apple Podcasts, Become a sponsor.

If the files are available, offer to show the example pages built from `../../examples/pm-photographer.json` and `../../examples/agent-podcaster.json` (build them with `--preview`).

## Interview, in this order

1. **Name** as it should appear on the page.
2. **Page address** (the final https address, such as `links.yourname.com`). *Choices*: A subdomain of a domain I own (Recommended), A new domain, Not sure yet. If not sure, use a placeholder and remind them at deploy time; the QR code needs the real address.
3. **Number of sections.** *Choices*: 2 (Recommended), 1, 3, 4. Say: 2 sit side by side, 3 in a row, 4 as a 2×2 grid, and everything stacks on phones.
4. For each section, one at a time:
   a. **Title** (1 to 3 words) and a one-line description. Offer to draft the description.
   b. **Links**: title and address for each, in the order they should appear. Accept a pasted list. Suggest a short subtitle and an icon for each, and confirm them all at once.
   c. **Groups**: ask whether any links belong under a small heading inside the section, such as "Writing" or "Featured galleries", and whether any should be small pill buttons instead of full rows.
   d. **Extras**: a highlighted note (award, credential, "Booking for spring") and whether any link is "New" or featured. Featured links: suggest one or two per page at most. *Choices*: Outline (Recommended) keeps the normal card with an accent border; Featured card makes a larger tinted card with a one or two sentence blurb, placed first in its section.
   e. **Color**: see "Choosing colors" below.
5. **Bio line**: 2 to 4 short phrases, such as "Product Manager · Photographer · Parent". Ask whether phones should break it into two lines and where.
6. **Social icons** under the name. *Choices* list the networks they mentioned. Remind them not to add email or phone unless they want it public.
7. **Photo**: ask them to attach one. Square or portrait works; if it's not square, propose a crop centered on the face (`photoCrop`) and show it before saving. Without a photo, the page shows their initials on a blend of the section colors.
8. **Look** (one question at a time, each with *Choices* and a recommended default; skip all with "keep the default look"):
   a. Background: Cream (Recommended), Sage, Eucalyptus, Lichen, Cool grey, Warm grey.
   b. Name font: Fraunces (Recommended), Instrument Serif, Playfair Display, Sora, IBM Plex Serif, Fredericka the Great. If they pick Fredericka the Great, say it's best for the name only and ask for a heading font (IBM Plex Serif recommended).
   c. Section headings: Small labels with a color dot (Recommended) or Larger headings, and whether headings use each section's color.
   d. Animations: On or Off (Recommended: On). Say they're short, skip for visitors who turn on reduce motion, and never block clicks.
   When the client can show widgets, offer a live preview of these choices before saving them.
9. **Footer**: the page always shows "© year Name". Ask whether to keep "Made with the Links plugin" after it (*Choices*: Keep it (Recommended), Remove it) and whether they want a custom line above it.
10. **Click tracking**. *Choices*: Count clicks with Cloudflare (Recommended), No tracking. Explain in two sentences: clicks go through short `/go/` links on their own domain, which count the click and pass the visitor on; no cookies or IP addresses are stored. Tracking needs Cloudflare (free plan is fine); GitHub Pages and other static hosts work with no tracking.
11. **Tag outgoing links** (only if tracking is on). *Choices*: No (Recommended), Yes. Yes adds `utm_source=<their page address>` so their own sites' analytics see visits from this page.

## Choosing colors

Ask for one accent color per section. Offer these ways to answer, as choices:

- **Use the color picker (Recommended)** when the client can show interactive widgets: render `assets/color-picker.html` with `{{SECTION}}` replaced by the section title and `{{ACCENT}}` by a suggested starting color. The user picks on their device's color wheel, pastes a hex code or taps a preset, sees light and dark previews with contrast checks, then taps "Use this color", which sends "Use #xxxxxx as the <section> accent." Take that message as the answer.
- **Pick a preset**: Teal `#1f5f5b`, Crimson `#cc0000`, Navy `#1e3a8a`, Amber `#b45309`, Forest `#2f6b2f`, Plum `#6b2f6b`. Recommend one that differs from colors already chosen.
- **Type a hex code** (or rgb, or a CSS color name; convert it to hex).
- **Describe it** ("my brand red", "something earthy"): suggest 2 or 3 hex codes as choices.
- **Match my logo or site**: read the image or page and offer its main colors as choices.

When the client can't show widgets (for example in a terminal), skip the picker and offer the other ways.

After each pick, compute what the builder will do (see links-rules section 3) and say it in one line if a shade is adjusted, for example "Dark mode will use #ff4d4d so it stays readable."

## Finish

1. Write `links.json` following the schema. Set explicit slugs for every link.
2. Show a short summary: sections, link counts, colors, tracking on or off.
3. Run links-build to make the preview, and show it.
4. Offer the next step: links-deploy.
