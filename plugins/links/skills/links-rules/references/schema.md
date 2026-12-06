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
  "footer": ""
}
```

## Fields

**site**
- `url` (required): the page's final https address. The QR code points here.
- `title`, `description`: browser tab and link-preview text.

**profile**
- `name` (required).
- `monogram`: 1 to 3 letters shown until there's a photo. Defaults to initials.
- `photo`: path to the user's photo, relative to `links.json`. Cropped to a square and saved as `site/avatar.jpg` (420px).
- `photoCrop`: optional square crop in pixels `{x, y, size}`. Without it the builder takes the center square. For a portrait-shaped photo, set it so the face is centered.
- `bioLines`: a list of lines; each line is a list of short phrases. Desktop shows everything on one row joined by " · ". Phones start a new row for each line. A single string in `bio` also works.

**social**: round icon buttons under the name. `type` is one of `linkedin`, `medium`, `instagram`, `github`, `youtube`, `x`, `tiktok`, `facebook`, `threads`, `bluesky`, `spotify`, `website`, `email`. Optional `label` overrides the screen-reader name. Optional `slug` (see below).

**sections** (1 to 4)
- `title` (required), `lede` (one line).
- `accent` (required): 6-digit hex. The builder derives the light tint, a readable text shade and a dark-mode shade.
- `accentDark`, `accentSoft`, `accentSoftDark`: optional overrides for those derived colors.
- `items`, in order:
  - link (default): `title`, `url` (required); `subtitle`, `icon`, `tag` (small pill, like "New"), `feature` (accent border), `slug`.
  - `group`: a small heading that starts a sub-group, like "Lab & Notebook".
  - `chips`: a row of small pill buttons; `items` is a list of `{title, url, slug}`.
  - `note`: a highlighted line with an icon; `text` allows `**bold**`.

**Icons**: `monitor`, `linkedin`, `file`, `book`, `code`, `people`, `mic`, `list`, `camera`, `instagram`, `chat`, `award`, `link`, `calendar`, `cart`, `music`, `play`, `star`, `home`, `map`, `heart`, `mail`, `briefcase`, `dollar`.

**slug**: the `/go/<slug>` address and the click-count key. Lowercase letters, numbers and hyphens. Optional: the builder makes one from the title, and adds `-2` when two titles match. Set slugs explicitly once the page is live so renaming a link doesn't reset its count.

**tracking**
- `mode`: `cloudflare` (default) sends links through `/go/<slug>` for counting; `none` writes direct links.
- `utmSource`: optional. When set, outgoing links get `utm_source=<value>&utm_medium=links`, plus `utm_campaign=<src>` when the visitor arrived with a `?src=` tag. Links that already have `utm_source` are left alone.

**footer**: optional one line under the sections; allows `**bold**`.
