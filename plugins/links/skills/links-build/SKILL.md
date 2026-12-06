---
name: links-build
description: "This skill should be used when the user runs \"/links-build\", says \"build my links page\", \"rebuild the page\", \"preview my links page\", or after links-setup or links-update changes links.json."
metadata:
  version: "0.1.0"
---

# Build the links page

Read the `links-rules` skill first.

1. Find `links.json` in the project folder. If there isn't one, run links-setup.
2. Install what the builder needs if missing: `pip install segno pillow`.
3. Build both versions:
   - `python3 ../links-rules/scripts/build.py links.json --out site` (the one to deploy)
   - `python3 ../links-rules/scripts/build.py links.json --out preview --preview` (direct links, opens as a local file)
   If the builder lists problems in `links.json`, fix them with the user one at a time, then build again.
4. Check the preview, as links-rules section 2 says: phone and desktop widths, light and dark mode. Look for text that wraps badly, a cropped face in the photo, and colors that clash. If you can run a QR reader, confirm the QR code opens `site.url`.
5. Run an accessibility check when you can (for example axe-core in a headless browser) and fix anything it flags in `links.json`; never patch `site/` by hand.
6. Show the user the preview (send the file, or publish it as an artifact if they want a shareable look). Relay the builder's color notes in plain words.
7. If the page is already deployed, say what changed and offer links-deploy to publish it. Don't push without a yes.
