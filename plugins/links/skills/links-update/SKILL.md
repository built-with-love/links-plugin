---
name: links-update
description: "This skill should be used when the user runs \"/links-update\" or asks to change their links page: \"add a link\", \"remove my old article\", \"rename this section\", \"make the photography color darker\", \"move X to the top\", \"mark this as new\", \"change my photo\" or \"add a section\"."
metadata:
  version: "0.1.0"
---

# Update the links page

Read the `links-rules` skill first.

1. Read `links.json`. If the request is unclear about which link or section, ask one question with the likely candidates as choices.
2. Make the smallest change that does what was asked. Keep existing slugs: renaming a link's title must not change its slug, so its click count and any QR codes keep working. New links get a new, descriptive slug.
3. Removing a link: remove it from `links.json`. Its `/go/` address will then send visitors to the home page instead of an error. Mention that.
4. Changing a link's address: keep the slug, change only `url`. Old shares and QR codes follow the new address automatically when tracking is on.
5. Colors: offer the color picker from links-setup ("Choosing colors") when the user wants to see options; otherwise apply the hex they give.
6. Featuring: "feature X" sets `feature: true` (accent border); "make X a featured card" sets `feature: "card"` and asks for a one or two sentence `blurb`, then moves it first in its section. If more than two links would be featured, suggest un-featuring the oldest.
7. Look: background, fonts, heading style and animations live in `theme` (see the schema). Show a before and after when changing them.
8. Adding a section beyond 4: say the page works best with up to 4, and suggest a group inside an existing section instead.
9. Rebuild with links-build, show what changed (a before and after screenshot when the change is visual), and offer to publish with links-deploy.
