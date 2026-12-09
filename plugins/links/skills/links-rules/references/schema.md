# links.json format

```json
{
  "site": {
    "url": "https://links.example.com/",
    "title": "Jordan Lee | Links",
    "description": "One sentence for search results and link previews."
  },
  "profile": {
    "name": "Jordan Lee",
    "monogram": "JL",
    "photo": "photo.jpg",
    "photoCrop": { "x": 270, "y": 150, "size": 540 },
    "bioLines": [["Product Manager", "Photographer"], ["Parent", "Runner"]]
  },
  "social": [
    { "type": "linkedin", "url": "https://www.linkedin.com/in/example", "slug": "linkedin" }
  ],
  "sections": [
    {
      "title": "Product Management",
      "accent": "#1f5f5b",
      "accentDark": "#7cc4bc",
      "lede": "One line about this side of you.",
      "items": [
        { "title": "Portfolio", "subtitle": "example.com", "url": "https://example.com", "icon": "monitor", "slug": "portfolio" },
        { "type": "group", "title": "Writing" },
        { "title": "New article", "tag": "New", "feature": true, "url": "https://example.com/a", "icon": "book" },
        { "type": "chips", "items": [ { "title": "Gallery one", "url": "https://example.com/g1" } ] },
        { "type": "note", "icon": "award", "text": "**Award-winning.** Short supporting line." }
      ]
    }
  ],
  "tracking": { "mode": "cloudflare", "utmSource": "links.example.com" },
  "theme": {
    "background": "cool-grey",
    "nameFont": "Fredericka the Great",
    "headingFont": "IBM Plex Serif",
    "headingStyle": "title",
    "headingColor": "accent",
    "animations": true
  },
  "footer": "",
  "credit": true
}
```

## Fields

**site**
- `url` (required): the page's final https address. The QR code points here.
- `title`, `description`: browser tab and link-preview text.
- `favicon`: optional path to the browser-tab icon (SVG or a square PNG). Defaults to the Links logo.
- `ogImage`: optional path to the link-preview image shown when the page is shared on LinkedIn, Slack or iMessage. It's cropped to 1200 × 627. Without one, the build makes one from the photo, name and bio.

**profile**
- `name` (required).
- `monogram`: 1 to 3 letters shown until there's a photo. Defaults to initials.
- `photo`: path to the user's photo, relative to `links.json`. Cropped to a square and saved as `site/avatar.jpg` (three times the shown size, at least 420px).
- `avatarSize`: optional size of the round photo in pixels, 80 to 160. Defaults to 104. Larger suits detailed images such as line art.
- `photoCrop`: optional square crop in pixels `{x, y, size}`. Without it the builder takes the center square. For a portrait-shaped photo, set it so the face is centered.
- `bioLines`: a list of lines; each line is a list of short phrases. Desktop shows everything on one row joined by " · ". Phones start a new row for each line. A single string in `bio` also works.

**social**: round icon buttons under the name. `type` is one of `linkedin`, `medium`, `instagram`, `github`, `youtube`, `x`, `tiktok`, `facebook`, `threads`, `bluesky`, `spotify`, `website`, `email`. Optional `label` overrides the screen-reader name. Optional `slug` (see below).

**sections** (1 to 4)
- `title` (required), `lede` (one line).
- `accent` (required): 6-digit hex. The builder derives the light tint, a readable text shade and a dark-mode shade.
- `accentDark`, `accentSoft`, `accentSoftDark`: optional overrides for those derived colors.
- `items`, in order:
  - link (default): `title`, `url` (required); `subtitle`, `icon`, `tag` (small pill, like "New"), `feature`, `blurb`, `slug`.
    - `feature: true` gives the card a permanent accent border.
    - `feature: "card"` makes a larger tinted card that can carry a `blurb` (one or two sentences). Put it first in its section.
    - Feature one or two links per page at most; the builder warns past two.
  - `group`: a small heading that starts a sub-group, like "Lab & Notebook".
  - `chips`: a row of small pill buttons; `items` is a list of `{title, url, slug}`.
  - `note`: a highlighted line with an icon; `text` allows `**bold**`.

**Icons**: `monitor`, `linkedin`, `file`, `book`, `code`, `people`, `mic`, `list`, `camera`, `instagram`, `chat`, `award`, `link`, `calendar`, `cart`, `music`, `play`, `star`, `home`, `map`, `heart`, `mail`, `briefcase`, `dollar`.

**slug**: the `/go/<slug>` address and the click-count key. Lowercase letters, numbers and hyphens. Optional: the builder makes one from the title, and adds `-2` when two titles match. Set slugs explicitly once the page is live so renaming a link doesn't reset its count.

**tracking**
- `mode`: `cloudflare` (default) sends links through `/go/<slug>` for counting; `none` writes direct links.
- `utmSource`: optional. When set, outgoing links get `utm_source=<value>&utm_medium=links`, plus `utm_campaign=<src>` when the visitor arrived with a `?src=` tag. Links that already have `utm_source` are left alone.

**theme** (all optional; leaving it out keeps the original look)
- `background`: `cream` (default), `sage`, `eucalyptus`, `lichen`, `cool-grey`, `warm-grey`. Each has matching light and dark mode colors.
- `nameFont`: font for the name. `Fraunces` (default), `Fredericka the Great`, `IBM Plex Serif`, `Instrument Serif`, `Playfair Display`, `Sora`, `Inter`. Fredericka the Great is decorative: use it for the name only.
- `headingFont`: font for section headings, group labels and the monogram. Defaults to `nameFont`; set it when the name font is decorative.
- `headingStyle`: `label` (default: small uppercase with a color dot) or `title` (larger heading in `headingFont`, no dot).
- `headingColor`: `ink` (default) or `accent` (each heading in its section's color; the builder keeps it readable).
- `animations`: `true` adds a short entrance, a springier QR flip and one pulse on the first "New" tag, using GSAP (bundled, about 25 KB compressed, loaded after the page). Visitors with reduce motion turned on, or without JavaScript, see the page without animation.

**footer**: optional custom line above the copyright, such as "Booking for spring"; allows `**bold**`.

**credit**: `true` (default) adds "Made with the Links plugin" after the copyright line; `false` removes it. The copyright line (© year and name) is always shown.
