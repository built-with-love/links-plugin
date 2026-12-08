# Links plugin for Claude

Build your own link-in-bio page, self-hosted, by talking to Claude.

- **Your sections.** 1 to 4 columns, one per side of what you do (for example *Product Management* and *Photography*). They sit side by side on desktop and stack on phones.
- **Your colors.** Pick each section's color with a color picker, a preset or a hex code. Claude checks contrast in light and dark mode and adjusts shades so everything stays readable.
- **A photo that flips to a QR code.** Tap or swipe the photo, and it turns into a QR code for the page, so someone can scan it from your phone.
- **Click counts.** See which links get clicked, and how many visitors your résumé, LinkedIn or business card sends. No cookies, no IP addresses.
- **Tagged share links.** `yourpage.com/?src=resume`, `?src=linkedin`, `?src=card`, with QR code images for print.
- **Your look.** Six background colors, a choice of fonts for your name and headings, featured links or larger featured cards, and optional animations that respect reduce motion.
- **You own it.** Your domain, your hosting account, your data. Hosting on Cloudflare's free plan costs nothing.

See it live: [links.kevinsegedi.com](https://links.kevinsegedi.com).

## Is it free?

Yes. Using the plugin needs a Claude plan that supports plugins (Pro or higher). Hosting is free on Cloudflare's free plan; you only need a domain if you want your own address.

## Install

**Claude desktop app:** open **Customize**, then **Plugins**, add the marketplace `built-with-love/links-plugin`, and install **Links**.

**Claude Code:**

```
/plugin install links --marketplace built-with-love/links-plugin
```

Then start a chat and say **"Set up my links page"** or run `/links-setup`.

## Updating

The current version is in `plugins/links/.claude-plugin/plugin.json`.

- **Claude desktop app:** Customize, then Plugins, then Update on the links-plugin marketplace.
- **Claude Code:** `/plugin marketplace update links-plugin`, then update the plugin.

## Commands

| Command | What it does |
|---|---|
| `/links-setup` | Interviews you one question at a time: sections, links, colors, photo, tracking. Can read the link-in-bio page you use now on another site to pre-fill everything. |
| `/links-build` | Builds the page and a local preview, and checks it on phone and desktop in light and dark mode. |
| `/links-update` | "Add my new article", "make Photography darker", "move this to the top". |
| `/links-deploy` | Publishes to Cloudflare (from GitHub or your computer) or GitHub Pages, and connects your domain. |
| `/links-share` | Tagged links and QR code images for your résumé, LinkedIn, email signature or business cards. |
| `/links-stats` | Page views, top links and visitors by source, in plain words. |

## How it works

Everything on your page lives in one file, `links.json` ([format](plugins/links/skills/links-rules/references/schema.md)). The builder turns it into a single fast HTML page in `site/`. On Cloudflare, a small Worker serves the page and sends each link through a short `/go/<name>` address that counts the click and passes the visitor on in a few milliseconds. Counts are stored in Cloudflare Workers Analytics Engine in your own account: the link, the `?src=` tag and the country, nothing else.

On GitHub Pages or other static hosts, the page works the same with direct links and no click counts.

## Examples

- [`examples/pm-photographer.json`](plugins/links/examples/pm-photographer.json): two roles, Product Manager + Photographer.
- [`examples/agent-podcaster.json`](plugins/links/examples/agent-podcaster.json): two roles, Real estate agent + Podcaster, warm grey with a featured card.
- [`examples/three-roles.json`](plugins/links/examples/three-roles.json): three sections, Teacher + Musician + Run club, sage.

## Build by hand

You don't need the plugin to use the builder:

```
pip install segno pillow
python3 plugins/links/skills/links-rules/scripts/build.py links.json --out site
python3 plugins/links/skills/links-rules/scripts/build.py links.json --out preview --preview
```

Then publish `site/` with `worker.js` and `wrangler.jsonc` from `plugins/links/skills/links-rules/references/` (`npx wrangler deploy`), or publish `site/` on any static host with `"tracking": {"mode": "none"}`.

## Want it set up for you?

Kevin offers paid setup: building your page with you, connecting your domain, and getting click counts and share links working. [Ask about setup](https://kevinsegedi.com/?src=links-readme#contact).

## Feedback

Open an issue at [github.com/built-with-love/links-plugin/issues](https://github.com/built-with-love/links-plugin/issues).

## Disclaimer

Links is provided "as is", without warranties of any kind, express or implied, including fitness for a particular purpose. Use it at your own risk.

You are responsible for your links page and everything on it, your domain, your Cloudflare and GitHub accounts and any charges on them, and for following the laws and platform rules that apply to you, including privacy rules. Check the page before you publish it and keep your own backups.

Kevin Segedi is not liable for any loss, damage, downtime, lost data or costs that come from using the plugin or the pages it builds. The CC BY-NC 4.0 license's disclaimer of warranties and limitation of liability (Section 5) also applies.

## License

[CC BY-NC 4.0](LICENSE). Free to use and adapt for non-commercial purposes, with credit to Kevin Segedi.
