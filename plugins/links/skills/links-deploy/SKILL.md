---
name: links-deploy
description: "This skill should be used when the user runs \"/links-deploy\" or says \"publish my links page\", \"put my links page online\", \"set up my domain\", \"connect links.mydomain.com\", or has trouble with Cloudflare, DNS or a custom domain for their links page."
metadata:
  version: "0.1.0"
---

# Publish the links page

Read the `links-rules` skill first. Never push, deploy or change DNS without the user's yes in this conversation.

## Pick a route

Ask once (*Choices*):
1. **Cloudflare from GitHub (Recommended)**: free, counts clicks, and every push publishes the page.
2. **Cloudflare from my computer**: one command each time (`npx wrangler deploy`). Counts clicks.
3. **GitHub Pages or another static host**: simplest, but no click counts. Set `tracking.mode` to `none` and rebuild first.

## Routes 1 and 2: Cloudflare

1. Copy `../links-rules/references/worker.js` and `wrangler.jsonc` into the project root. In `wrangler.jsonc`, set `name` to a short Worker name (lowercase, hyphens), such as `my-links`.
2. Make sure `site/` is freshly built (links-build) and committed. Cloudflare serves `site/` as it is; it doesn't run the Python builder.
3. Route 1: push the project to the user's GitHub repo (with their yes). Then walk them through, one step at a time:
   - Cloudflare dashboard, **Workers & Pages → Create application**, **Import a repository**, pick the repo. Leave the build command empty; the deploy command is `npx wrangler deploy`. Deploy.
   Route 2: on their computer, in the project folder: `npx wrangler login`, then `npx wrangler deploy`.
4. Branch builds: Cloudflare runs `npx wrangler preview` for branches other than `main`. That command needs the `previews` block, which the template `wrangler.jsonc` already has (preview clicks count into `links_clicks_preview`). If a branch build fails with "missing a `previews` block", the project's `wrangler.jsonc` is missing it; copy it from the template.
5. Check the test address Cloudflare gives (`<name>.<account>.workers.dev`): the page loads, and a link click goes through `/go/...` to the right place.

## Custom domain (Cloudflare)

The domain must already use Cloudflare's nameservers in the same Cloudflare account as the Worker.

1. In the Worker: **Settings → Domains & Routes → Add → Custom domain**. Enter the full address, such as `links.yourname.com`. Cloudflare adds the DNS record and certificate.
2. **If it says "No zones match"** even though the domain is in the account (this dialog sometimes fails to find it), add it by hand instead:
   - **Domain → DNS → Records → Add record**: type **AAAA**, name `links` (the subdomain), IPv6 address `100::`, proxy status **Proxied** (orange cloud). `100::` is a placeholder that gives Cloudflare a hostname to attach the Worker to.
   - **Worker → Domains & Routes → Add → Route**: route `links.yourname.com/*`, zone `yourname.com`.
3. If the domain isn't on Cloudflare at all, don't move nameservers casually: it can break the user's email and existing site. Explain the trade-off and let them decide, or use the free `workers.dev` address for now.
4. When the domain works, make sure `site.url` in `links.json` matches it exactly, then rebuild and redeploy so the QR code points to the right address.

## Route 3: GitHub Pages

1. Set `tracking.mode` to `none`, rebuild.
2. Push `site/` as the published folder (Pages from the `main` branch, `/site` folder, or a GitHub Action). For a custom domain, add a `CNAME` file in `site/` with the address, and a CNAME DNS record pointing to `<username>.github.io`.

## After publishing

- Open the live page on a phone if the user can, and scan the QR code.
- Suggest replacing the old link-in-bio address everywhere (Instagram bio, LinkedIn, email signature) with tagged links from links-share.
- Click counts start appearing within a few minutes. links-stats reads them.
