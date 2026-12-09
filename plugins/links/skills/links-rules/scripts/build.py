#!/usr/bin/env python3
"""Build a links page from links.json.

Usage:
  python3 build.py links.json [--out site] [--preview]

Writes <out>/index.html, <out>/go.json (click-tracking map) and, if a photo is
set, <out>/avatar.jpg. --preview writes direct links instead of /go/ links so the
page works when opened as a local file.

Needs: segno (QR code). Pillow is used only when a photo is set.
  pip install segno pillow
"""
import argparse, html, io, json, os, re, shutil, sys

try:
    import segno
except ImportError:
    sys.exit("segno is missing. Run: pip install segno")

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "references", "template.html")

# ---------- icons (24px stroke icons, plus filled social marks) ----------
ICONS = {
    "monitor": '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M8 21h8M12 18v3"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    "book": '<path d="M4 19.5V5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2zM8 7h7M8 11h5"/>',
    "code": '<path d="M16 18l6-6-6-6M8 6l-6 6 6 6"/>',
    "people": '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0M17 11a3 3 0 1 0-1-5.8M21 20a6 6 0 0 0-4-5.6"/>',
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v4M8 21h8"/>',
    "list": '<path d="M4 6h16M4 12h16M4 18h10"/>',
    "camera": '<path d="M3 8a2 2 0 0 1 2-2h2l2-2h6l2 2h2a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><circle cx="12" cy="13" r="4"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5v.01"/>',
    "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="M8.5 14 7 22l5-3 5 3-1.5-8"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h7.6a2 2 0 0 0 2-1.5L21 8H6"/>',
    "music": '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
    "play": '<rect x="2" y="4" width="20" height="16" rx="4"/><path d="M10 9l5 3-5 3z"/>',
    "star": '<path d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9z"/>',
    "home": '<path d="M3 11l9-8 9 8M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    "map": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "heart": '<path d="M20.8 6.6a5 5 0 0 0-8.8-2.3 5 5 0 0 0-8.8 2.3c-.6 4.8 8.8 11.4 8.8 11.4s9.4-6.6 8.8-11.4z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
    "dollar": '<path d="M12 2v20M17 6.5C17 4.6 14.8 3.5 12 3.5S7 4.6 7 6.7c0 4.8 10 2.7 10 7.6 0 2.2-2.2 3.4-5 3.4s-5-1.2-5-3.2"/>',
}
SOCIAL = {
    "linkedin": ("LinkedIn", '<path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/>'),
    "medium": ("Medium", '<path d="M13.54 12a6.8 6.8 0 0 1-6.77 6.82A6.8 6.8 0 0 1 0 12a6.8 6.8 0 0 1 6.77-6.82A6.8 6.8 0 0 1 13.54 12zm7.42 0c0 3.54-1.51 6.42-3.38 6.42-1.87 0-3.39-2.88-3.39-6.42s1.52-6.42 3.39-6.42 3.38 2.88 3.38 6.42M24 12c0 3.17-.53 5.75-1.19 5.75-.66 0-1.19-2.58-1.19-5.75s.53-5.75 1.19-5.75C23.47 6.25 24 8.83 24 12z"/>'),
    "instagram": ("Instagram", '<path d="M12 2.16c3.2 0 3.58.01 4.85.07 1.17.05 1.8.25 2.23.41.56.22.96.48 1.38.9.42.42.68.82.9 1.38.16.42.36 1.06.41 2.23.06 1.27.07 1.65.07 4.85s-.01 3.58-.07 4.85c-.05 1.17-.25 1.8-.41 2.23-.22.56-.48.96-.9 1.38-.42.42-.82.68-1.38.9-.42.16-1.06.36-2.23.41-1.27.06-1.65.07-4.85.07s-3.58-.01-4.85-.07c-1.17-.05-1.8-.25-2.23-.41a3.72 3.72 0 0 1-1.38-.9 3.72 3.72 0 0 1-.9-1.38c-.16-.42-.36-1.06-.41-2.23C2.17 15.58 2.16 15.2 2.16 12s.01-3.58.07-4.85c.05-1.17.25-1.8.41-2.23.22-.56.48-.96.9-1.38.42-.42.82-.68 1.38-.9.42-.16 1.06-.36 2.23-.41C8.42 2.17 8.8 2.16 12 2.16zM12 0C8.74 0 8.33.01 7.05.07 5.78.13 4.9.33 4.14.63c-.79.3-1.46.72-2.12 1.38A5.86 5.86 0 0 0 .63 4.14C.33 4.9.13 5.78.07 7.05.01 8.33 0 8.74 0 12s.01 3.67.07 4.95c.06 1.27.26 2.15.56 2.91.3.79.72 1.46 1.38 2.12.66.66 1.33 1.08 2.12 1.38.76.3 1.64.5 2.91.56C8.33 23.99 8.74 24 12 24s3.67-.01 4.95-.07c1.27-.06 2.15-.26 2.91-.56a5.86 5.86 0 0 0 2.12-1.38 5.86 5.86 0 0 0 1.38-2.12c.3-.76.5-1.64.56-2.91.06-1.28.07-1.69.07-4.95s-.01-3.67-.07-4.95c-.06-1.27-.26-2.15-.56-2.91a5.86 5.86 0 0 0-1.38-2.12A5.86 5.86 0 0 0 19.86.63C19.1.33 18.22.13 16.95.07 15.67.01 15.26 0 12 0zm0 5.84a6.16 6.16 0 1 0 0 12.32 6.16 6.16 0 0 0 0-12.32zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.85a1.44 1.44 0 1 0 0 2.88 1.44 1.44 0 0 0 0-2.88z"/>'),
    "github": ("GitHub", '<path d="M12 .3a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.1c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1.1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.6 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .3"/>'),
    "youtube": ("YouTube", '<path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.2 3.6z"/>'),
    "x": ("X", '<path d="M18.9 1.2h3.7l-8 9.2L24 22.8h-7.4l-5.8-7.6-6.6 7.6H.5l8.6-9.8L0 1.2h7.6l5.2 6.9zm-1.3 19.4h2L6.5 3.3H4.3z"/>'),
    "tiktok": ("TikTok", '<path d="M19.6 6.7a4.8 4.8 0 0 1-3.8-4.3V2h-3.4v13.7a2.9 2.9 0 1 1-2-2.8V9.4a6.3 6.3 0 1 0 5.4 6.3V8.8a8.2 8.2 0 0 0 4.8 1.5V6.9a4.8 4.8 0 0 1-1-.2z"/>'),
    "facebook": ("Facebook", '<path d="M24 12a12 12 0 1 0-13.9 11.9v-8.4H7.1V12h3V9.4c0-3 1.8-4.7 4.5-4.7 1.3 0 2.7.2 2.7.2v3h-1.5c-1.5 0-2 .9-2 1.9V12h3.4l-.5 3.5h-2.9v8.4A12 12 0 0 0 24 12z"/>'),
    "threads": ("Threads", '<path d="M17.7 11.1l-.4-.2c-.2-4.2-2.5-6.6-6.4-6.6-2.3 0-4.3 1-5.5 2.8l2.1 1.5c.9-1.3 2.3-1.6 3.4-1.6 1.3 0 2.3.4 2.9 1.2.5.6.8 1.3.9 2.3a12 12 0 0 0-3-.1c-3 .2-4.9 1.9-4.8 4.3.1 1.2.7 2.3 1.7 2.9.9.6 2 .9 3.2.8 1.6-.1 2.8-.7 3.6-1.8.6-.8 1-1.9 1.2-3.2.7.4 1.3 1 1.6 1.7.5 1.2.5 3.1-1 4.7-1.4 1.4-3 2-5.5 2-2.8 0-4.9-.9-6.2-2.6C3.3 17.5 2.7 15 2.6 12c0-3 .7-5.5 2-7.2C6 3.1 8.1 2.2 10.9 2.2c2.8 0 5 .9 6.5 2.6.7.9 1.3 1.9 1.7 3.1l2.4-.6c-.5-1.5-1.2-2.8-2.2-3.9C17.4 1.2 14.6 0 10.9 0 7.3 0 4.5 1.2 2.6 3.5.9 5.6 0 8.5 0 12s.9 6.4 2.6 8.5C4.5 22.8 7.3 24 10.9 24c3.2 0 5.5-.8 7.4-2.7 2.5-2.5 2.4-5.6 1.6-7.5-.6-1.3-1.7-2.4-3.2-3.1z"/>'),
    "bluesky": ("Bluesky", '<path d="M5.2 2.6C7.9 4.7 10.9 8.8 12 11.1c1.1-2.3 4.1-6.4 6.8-8.5C20.8 1.1 24 0 24 3.6c0 .7-.4 6-.7 6.9-.9 3.1-4.1 3.9-7 3.4 5 .9 6.3 3.7 3.5 6.5-5.2 5.3-7.5-1.3-8.1-3l-.2-.5-.2.5c-.6 1.7-2.9 8.3-8.1 3-2.8-2.8-1.5-5.6 3.5-6.5-2.9.5-6.1-.3-7-3.4C.4 9.6 0 4.3 0 3.6 0 0 3.2 1.1 5.2 2.6z"/>'),
    "spotify": ("Spotify", '<path d="M12 0a12 12 0 1 0 0 24 12 12 0 0 0 0-24zm5.5 17.3a.7.7 0 0 1-1 .3c-2.8-1.7-6.4-2.1-10.6-1.2a.7.7 0 1 1-.3-1.4c4.6-1 8.5-.6 11.6 1.3.3.2.4.7.3 1zm1.5-3.3a.9.9 0 0 1-1.3.3c-3.2-2-8.1-2.6-11.9-1.4a.9.9 0 0 1-.5-1.8c4.3-1.3 9.7-.7 13.4 1.6.4.2.5.8.3 1.3zm.1-3.4C15.3 8.3 8.9 8.1 5.2 9.2a1.1 1.1 0 1 1-.6-2.1c4.3-1.3 11.3-1 15.7 1.6a1.1 1.1 0 0 1-1.2 1.9z"/>'),
    "website": ("Website", '<path d="M12 0a12 12 0 1 0 0 24 12 12 0 0 0 0-24zm7.9 7h-3.3a18 18 0 0 0-1.6-4.3A10 10 0 0 1 19.9 7zM12 2.1c.9 1.3 1.6 2.9 2.1 4.9H9.9c.5-2 1.2-3.6 2.1-4.9zM2.4 14a10 10 0 0 1 0-4h3.8a20 20 0 0 0 0 4zm1.7 3h3.3c.4 1.6 1 3.1 1.6 4.3A10 10 0 0 1 4.1 17zM7.4 7H4.1A10 10 0 0 1 9 2.7 18 18 0 0 0 7.4 7zM12 21.9c-.9-1.3-1.6-2.9-2.1-4.9h4.2c-.5 2-1.2 3.6-2.1 4.9zM14.4 14H9.6a18 18 0 0 1 0-4h4.8a18 18 0 0 1 0 4zm.6 7.3c.6-1.2 1.2-2.7 1.6-4.3h3.3a10 10 0 0 1-4.9 4.3zm2.8-7.3a20 20 0 0 0 0-4h3.8a10 10 0 0 1 0 4z"/>'),
    "email": ("Email", '<path d="M2 5.5A1.5 1.5 0 0 1 3.5 4h17A1.5 1.5 0 0 1 22 5.5v13a1.5 1.5 0 0 1-1.5 1.5h-17A1.5 1.5 0 0 1 2 18.5v-13zm2.2.5 7.8 6.1L19.8 6H4.2zM20 7.6l-7.4 5.8a1 1 0 0 1-1.2 0L4 7.6V18h16V7.6z"/>'),
}
QR_ICON = '<path d="M3 3h8v8H3zm2 2v4h4V5zm8-2h8v8h-8zm2 2v4h4V5zM3 13h8v8H3zm2 2v4h4v-4zm8-2h2v2h-2zm2 2h2v2h-2zm2-2h2v2h-2zm2 2h2v2h-2zm-6 2h2v2h-2zm4 0h2v2h-2zm-2 2h2v2h-2zm4 0h2v2h-2z"/>'

# ---------- color math ----------
# Background presets: (light bg, light card, light line, light muted, dark bg, dark card, dark line, dark muted)
BACKGROUNDS = {
    "cream":      ("#f6f3ee", "#fffdf9", "#e2ddd4", "#6b6760", "#141413", "#1c1b19", "#2c2a27", "#a19c93"),
    "sage":       ("#eef1ec", "#fbfcfa", "#dbe1d8", "#5c645e", "#121614", "#1a201c", "#28302b", "#a2aba4"),
    "eucalyptus": ("#e8ede9", "#f8faf8", "#d3dbd5", "#59615b", "#111513", "#192019", "#27302a", "#a0a9a2"),
    "lichen":     ("#e6eae3", "#f7f9f5", "#d2d8cd", "#585f55", "#131611", "#1b1f18", "#2a3026", "#a1a89d"),
    "cool-grey":  ("#eef0f2", "#fbfcfd", "#dde1e6", "#5b616a", "#121417", "#1a1d21", "#2a2e34", "#a3aab3"),
    "warm-grey":  ("#f0eeeb", "#fcfbf9", "#e1ddd7", "#625e59", "#151413", "#1d1c1a", "#2e2b28", "#a8a39c"),
}
FONT_WEIGHTS = {  # Google Fonts families and the weights the template uses
    "Fraunces": "opsz,wght@9..144,500;9..144,600",
    "Fredericka the Great": None,
    "IBM Plex Serif": "wght@500;600",
    "Instrument Serif": None,
    "Playfair Display": "wght@500;600",
    "Sora": "wght@500;600",
    "Inter": "wght@400;500;600",
    "Londrina Solid": "wght@300",  # the Links wordmark in the footer credit
}
SERIF_FALLBACK = "Georgia,serif"
SANS_FALLBACK = "system-ui,-apple-system,Segoe UI,Roboto,sans-serif"
LIGHT_BG, LIGHT_CARD, DARK_CARD, DARK_BG = "#f6f3ee", "#fffdf9", "#1c1b19", "#141413"

def font_stack(name):
    sans = name in ("Inter", "Sora")
    return f'"{name}",{SANS_FALLBACK if sans else SERIF_FALLBACK}'

def font_link(names):
    fams = []
    for n in dict.fromkeys(names):
        w = FONT_WEIGHTS.get(n, "wght@400;600")
        fams.append("family=" + n.replace(" ", "+") + (f":{w}" if w else ""))
    return "https://fonts.googleapis.com/css2?" + "&".join(fams) + "&display=swap"

def rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]

def to_hex(c):
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in c)

def mix(a, b, t):
    A, B = rgb(a), rgb(b)
    return to_hex([A[i] + (B[i] - A[i]) * t for i in range(3)])

def lum(h):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def contrast(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)

def nudge(color, bg, toward, target=4.5):
    """Mix color toward black or white until it reaches the target contrast on bg."""
    v, t = color, 0.0
    while contrast(v, bg) < target and t < 1:
        t += 0.05
        v = mix(color, toward, t)
    return v

def section_colors(sec):
    accent = sec["accent"]
    # Text in the accent color sits on cards and on the page background, so it must read on both.
    light = nudge(nudge(accent, LIGHT_CARD, "#000000"), LIGHT_BG, "#000000")
    light_soft = sec.get("accentSoft") or mix(light, "#ffffff", 0.88)
    # Text sits on the tint too (tags, notes), so the shade must read on both.
    for _ in range(20):
        if contrast(light, light_soft) >= 4.5:
            break
        light = mix(light, "#000000", 0.05)
        light_soft = sec.get("accentSoft") or mix(light, "#ffffff", 0.88)
    dark = sec.get("accentDark") or nudge(nudge(accent, DARK_CARD, "#ffffff"), DARK_BG, "#ffffff")
    dark_soft = sec.get("accentSoftDark") or mix(dark, DARK_BG, 0.82)
    if not sec.get("accentDark"):
        for _ in range(20):
            if contrast(dark, dark_soft) >= 4.5:
                break
            dark = mix(dark, "#ffffff", 0.05)
            dark_soft = sec.get("accentSoftDark") or mix(dark, DARK_BG, 0.82)
    return {
        "light": light,
        "light_soft": light_soft,
        "dark": dark,
        "dark_soft": dark_soft,
        "adjusted_light": light != accent.lower(),
        "adjusted_dark": dark != accent.lower() and not sec.get("accentDark"),
    }

# ---------- helpers ----------
E = html.escape

def inline(text):
    """Escape text, then allow **bold**."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", E(text))

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "link"

def svg(paths, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" aria-hidden="true" focusable="false">{paths}</svg>'

def validate(cfg):
    errs = []
    if not cfg.get("profile", {}).get("name"):
        errs.append("profile.name is required")
    secs = cfg.get("sections") or []
    if not 1 <= len(secs) <= 4:
        errs.append("sections needs 1 to 4 entries")
    for i, s in enumerate(secs):
        if not s.get("title"):
            errs.append(f"sections[{i}].title is required")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", s.get("accent", "")):
            errs.append(f"sections[{i}].accent must be a 6-digit hex like #cc0000")
    if not cfg.get("site", {}).get("url", "").startswith("https://"):
        errs.append("site.url must be the page's https:// address")
    return errs

# ---------- build ----------
def icons_and_preview(cfg, prof, site, out, base_dir, bio_lines, accent, photo_ok):
    """Tab icon (site.favicon, default the Links logo) and a 1200x627 link preview
    image (site.ogImage, or one made from the photo, name and bio)."""
    from PIL import Image, ImageDraw, ImageFont
    import shutil
    ref = os.path.join(HERE, "..", "references")
    tags = []
    fav = site.get("favicon")
    if fav and os.path.exists(os.path.join(base_dir, fav)):
        src = os.path.join(base_dir, fav)
        if src.lower().endswith(".svg"):
            shutil.copy(src, os.path.join(out, "favicon.svg"))
            shutil.copy(os.path.join(ref, "favicon-180.png"), os.path.join(out, "apple-touch-icon.png"))
        else:
            im = Image.open(src).convert("RGBA")
            s = min(im.size); im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width - s) // 2 + s, (im.height - s) // 2 + s))
            im.resize((180, 180), Image.LANCZOS).save(os.path.join(out, "apple-touch-icon.png"))
            im.resize((64, 64), Image.LANCZOS).save(os.path.join(out, "favicon.png"))
    else:
        shutil.copy(os.path.join(ref, "favicon.svg"), os.path.join(out, "favicon.svg"))
        shutil.copy(os.path.join(ref, "favicon-180.png"), os.path.join(out, "apple-touch-icon.png"))
    if os.path.exists(os.path.join(out, "favicon.svg")):
        tags.append('<link rel="icon" href="favicon.svg" type="image/svg+xml">')
    if os.path.exists(os.path.join(out, "favicon.png")):
        tags.append('<link rel="icon" href="favicon.png" type="image/png">')
    tags.append('<link rel="apple-touch-icon" href="apple-touch-icon.png">')

    W, H = 1200, 627
    og_src = site.get("ogImage")
    if og_src and os.path.exists(os.path.join(base_dir, og_src)):
        im = Image.open(os.path.join(base_dir, og_src)).convert("RGB")
        r = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        im.crop((x, y, x + W, y + H)).save(os.path.join(out, "og.png"), optimize=True)
    else:
        fonts = os.path.join(ref, "vendor", "fonts")
        bold = ImageFont.truetype(os.path.join(fonts, "inter-latin-600-normal.woff2"), 62)
        reg = ImageFont.truetype(os.path.join(fonts, "inter-latin-400-normal.woff2"), 30)
        url_f = ImageFont.truetype(os.path.join(fonts, "inter-latin-600-normal.woff2"), 30)
        img = Image.new("RGB", (W, H), LIGHT_BG)
        d = ImageDraw.Draw(img)
        x0 = 90
        if photo_ok:
            av = Image.open(os.path.join(out, "avatar.jpg")).convert("RGB").resize((360, 360), Image.LANCZOS)
            m = Image.new("L", (1440, 1440), 0); ImageDraw.Draw(m).ellipse((0, 0, 1439, 1439), fill=255); m = m.resize((360, 360), Image.LANCZOS)
            img.paste(av, (90, (H - 360) // 2), m)
            x0 = 510
        maxw = W - x0 - 80
        def wrap(text, font):
            words, out_lines, cur = text.split(), [], ""
            for w in words:
                t = (cur + " " + w).strip()
                if d.textlength(t, font=font) <= maxw: cur = t
                else: out_lines.append(cur); cur = w
            if cur: out_lines.append(cur)
            return out_lines
        name_lines = wrap(prof["name"], bold)
        bio = " · ".join(" · ".join(l) if isinstance(l, list) else l for l in bio_lines)
        bio_lines_w = wrap(bio, reg)[:3]
        host = site["url"].split("//", 1)[-1].rstrip("/")
        h = len(name_lines) * 74 + 18 + len(bio_lines_w) * 42 + 30 + 36
        y = (H - h) // 2
        for t in name_lines: d.text((x0, y), t, font=bold, fill="#1d1d1f"); y += 74
        y += 18
        for t in bio_lines_w: d.text((x0, y), t, font=reg, fill="#4b5159"); y += 42
        y += 30
        d.text((x0, y), host, font=url_f, fill=accent)
        img.save(os.path.join(out, "og.png"), optimize=True)
    og = site["url"].rstrip("/") + "/og.png"
    tags += [f'<meta property="og:image" content="{E(og)}">', '<meta property="og:image:width" content="1200">',
             '<meta property="og:image:height" content="627">', f'<meta property="og:image:alt" content="{E(prof["name"])}">',
             '<meta name="twitter:card" content="summary_large_image">']
    return "\n".join(tags)


def build(cfg, out, preview=False, base_dir="."):
    errs = validate(cfg)
    if errs:
        sys.exit("links.json problems:\n- " + "\n- ".join(errs))

    global LIGHT_BG, LIGHT_CARD, DARK_BG, DARK_CARD
    theme = cfg.get("theme", {})
    bgname = theme.get("background", "cream")
    if bgname not in BACKGROUNDS:
        sys.exit(f"theme.background must be one of: {', '.join(BACKGROUNDS)}")
    BG = BACKGROUNDS[bgname]
    LIGHT_BG, LIGHT_CARD, DARK_BG, DARK_CARD = BG[0], BG[1], BG[4], BG[5]
    name_font = theme.get("nameFont", "Fraunces")
    head_font = theme.get("headingFont", name_font)
    head_style = theme.get("headingStyle", "label")  # label: small caps with a color dot; title: larger serif
    head_color = theme.get("headingColor", "ink")    # ink or accent
    animations = bool(theme.get("animations", False))

    site, prof = cfg["site"], cfg["profile"]
    tracking = cfg.get("tracking", {}).get("mode", "cloudflare") == "cloudflare" and not preview
    utm = cfg.get("tracking", {}).get("utmSource")
    go, used = {}, set()
    report = []

    def href(item, fallback):
        url = item["url"]
        if url.startswith("mailto:") or not tracking:
            return url
        slug = item.get("slug") or slugify(fallback)
        base, n = slug, 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        go[slug] = url
        return f"/go/{slug}"

    def a_attrs(item, fallback):
        h = href(item, fallback)
        ext = not h.startswith("mailto:")
        return h, ext

    NEW_TAB = '<span class="sr-only"> (opens in new tab)</span>'

    # sections
    featured = []
    secs_html, css_vars_l, css_vars_d = [], [], []
    for i, sec in enumerate(cfg["sections"]):
        c = section_colors(sec)
        report.append((sec["title"], sec["accent"], c))
        css_vars_l.append(f"--s{i}:{c['light']};--s{i}-soft:{c['light_soft']};")
        css_vars_d.append(f"--s{i}:{c['dark']};--s{i}-soft:{c['dark_soft']};")
        parts = [f'<section class="sec" style="--accent:var(--s{i});--soft:var(--s{i}-soft)" aria-labelledby="s{i}-h">',
                 f'<h2 id="s{i}-h">{E(sec["title"])}</h2>']
        if sec.get("lede"):
            parts.append(f'<p class="lede">{inline(sec["lede"])}</p>')
        for it in sec.get("items", []):
            kind = it.get("type", "link")
            if kind == "group":
                parts.append(f'<h3 class="group">{E(it["title"])}</h3>')
            elif kind == "link":
                h, ext = a_attrs(it, it["title"])
                tgt = ' target="_blank" rel="noopener"' if ext else ""
                tag = f' <span class="tag">{E(it["tag"])}</span>' if it.get("tag") else ""
                sub = f'<span class="s">{inline(it["subtitle"])}</span>' if it.get("subtitle") else ""
                fv = it.get("feature")
                feat = " feature-card" if fv == "card" else (" feature" if fv else "")
                if fv:
                    featured.append(it["title"])
                blurb = f'<span class="b">{inline(it["blurb"])}</span>' if fv == "card" and it.get("blurb") else ""
                icon = ICONS.get(it.get("icon", "link"), ICONS["link"])
                parts.append(
                    f'<a class="link{feat}" href="{E(h)}"{tgt}><span class="ico" aria-hidden="true">{svg(icon)}</span>'
                    f'<span class="txt"><span class="t">{E(it["title"])}{tag}</span>{sub}{blurb}</span>'
                    f'<span class="arrow" aria-hidden="true">→</span>{NEW_TAB if ext else ""}</a>')
            elif kind == "chips":
                chips = []
                for ch in it["items"]:
                    h, ext = a_attrs(ch, ch["title"])
                    tgt = ' target="_blank" rel="noopener"' if ext else ""
                    chips.append(f'<a href="{E(h)}"{tgt}>{E(ch["title"])}{NEW_TAB if ext else ""}</a>')
                parts.append('<div class="chips">' + "".join(chips) + "</div>")
            elif kind == "note":
                icon = ICONS.get(it.get("icon", "award"), ICONS["award"])
                parts.append(f'<div class="note">{svg(icon)}<span>{inline(it["text"])}</span></div>')
            else:
                sys.exit(f"Unknown item type: {kind}")
        parts.append("</section>")
        secs_html.append("".join(parts))

    n = len(cfg["sections"])
    cols = {1: "1fr", 2: "1fr 1fr", 3: "1fr 1fr 1fr", 4: "1fr 1fr"}[n]
    maxw = {1: 600, 2: 980, 3: 1180, 4: 980}[n]

    # social
    soc = []
    for s in cfg.get("social", []):
        label, path = SOCIAL.get(s["type"], SOCIAL["website"])
        label = s.get("label", label)
        h, ext = a_attrs(s, s["type"])
        tgt = ' target="_blank" rel="noopener"' if ext else ""
        al = f"{label} (opens in new tab)" if ext else label
        soc.append(f'<a href="{E(h)}" aria-label="{E(al)}"{tgt}>{svg(path)}</a>')

    # bio: list of lines; desktop joins with " · ", phones break between lines
    lines = prof.get("bioLines") or ([prof["bio"]] if prof.get("bio") else [])
    bio_parts = []
    for j, line in enumerate(lines):
        txt = " · ".join(E(x) for x in line) if isinstance(line, list) else E(line)
        if j == 0:
            bio_parts.append(f'<span class="b0">{txt}</span>')
        else:
            bio_parts.append(f'<span class="sep"> · </span><span class="bl">{txt}</span>')
    bio_html = f'<p class="bio">{"".join(bio_parts)}</p>' if bio_parts else ""

    # avatar (profile.avatarSize in px, 80 to 160, default 104)
    avatar_px = max(80, min(160, int(prof.get("avatarSize", 104))))
    os.makedirs(out, exist_ok=True)
    photo_html = ""
    if prof.get("photo"):
        src = os.path.join(base_dir, prof["photo"])
        if os.path.exists(src):
            from PIL import Image
            im = Image.open(src).convert("RGB")
            crop = prof.get("photoCrop")
            if crop:
                x, y, size = crop["x"], crop["y"], crop["size"]
                im = im.crop((x, y, x + size, y + size))
            else:
                w, h = im.size
                s = min(w, h)
                im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
            px = max(420, avatar_px * 3)
            im.resize((px, px), Image.LANCZOS).save(os.path.join(out, "avatar.jpg"), quality=90, optimize=True, progressive=True)
            photo_html = '<img src="avatar.jpg" alt="">'
        else:
            print(f"warning: photo {src} not found; using the monogram", file=sys.stderr)
    mono = E(prof.get("monogram") or "".join(w[0] for w in prof["name"].split()[:2]).upper())
    grad = ",".join(section_colors(s)["light"] for s in cfg["sections"][:2]) if n > 1 else f"{section_colors(cfg['sections'][0])['light']},{section_colors(cfg['sections'][0])['light']}"

    # tab icon and link preview image
    head_extra = icons_and_preview(cfg, prof, site, out, base_dir, bio_lines=lines, accent=section_colors(cfg["sections"][0])["light"], photo_ok=bool(photo_html))

    # QR (always black on white so cameras can read it)
    qr_url = site["url"].rstrip("/") + "/" + ("?src=qr" if tracking else "")
    buf = io.BytesIO()
    segno.make(qr_url, error="m").save(buf, kind="svg", border=4, xmldecl=False, svgns=True, nl=False, dark="#000", light="#fff", omitsize=True)
    qr_svg = buf.getvalue().decode().replace("<svg ", f'<svg class="qr" role="img" aria-label="QR code for {E(site["url"])}" shape-rendering="crispEdges" ', 1)

    # footer: optional custom line, then copyright and the plugin credit (on unless "credit": false)
    import datetime
    foot = []
    if cfg.get("footer"):
        foot.append(f'<p>{inline(cfg["footer"])}</p>')
    if cfg.get("credit", True):
        credit = {"title": "Made with the Links plugin", "url": "https://getlinks.kevinsegedi.com/?src=footer", "slug": "made-with-links"}
        h, _ = a_attrs(credit, credit["title"])
        mark = open(os.path.join(HERE, "..", "references", "links-logo.svg"), encoding="utf-8").read().strip()
        mark = mark.replace("<svg ", '<svg class="lk-logo" aria-hidden="true" focusable="false" width="30" height="30" ', 1)
        foot.append(f'<p class="made"><a href="{E(h)}" target="_blank" rel="noopener"><span class="made-t">Made with </span><span class="lk-name">Links</span>{mark}'
                    f'<span class="sr-only"> plugin</span>{NEW_TAB}</a></p>')
    foot.append(f'<p>© {datetime.date.today().year} {E(prof["name"])}</p>')
    footer_html = "<footer>" + "".join(foot) + "</footer>"

    tpl = open(TEMPLATE, encoding="utf-8").read()
    title = site.get("title") or f'{prof["name"]} | Links'
    desc = site.get("description", "")
    page = (tpl
            .replace("{{TITLE}}", E(title))
            .replace("{{DESC}}", E(desc))
            .replace("{{URL}}", E(site["url"]))
            .replace("{{HEAD_EXTRA}}", head_extra)
            .replace("{{VARS_LIGHT}}", "".join(css_vars_l))
            .replace("{{VARS_DARK}}", "".join(css_vars_d))
            .replace("{{COLS}}", cols)
            .replace("{{MAXW}}", str(maxw))
            .replace("{{GRAD}}", grad)
            .replace("{{MONO}}", mono)
            .replace("{{PHOTO}}", photo_html)
            .replace("{{QR}}", qr_svg)
            .replace("{{AVATAR}}", str(avatar_px))
            .replace("{{QR_ICON}}", svg(QR_ICON))
            .replace("{{NAME}}", E(prof["name"]))
            .replace("{{BIO}}", bio_html)
            .replace("{{SOCIAL}}", f'<nav class="social" aria-label="Social profiles">{"".join(soc)}</nav>' if soc else "")
            .replace("{{SECTIONS}}", "".join(secs_html))
            .replace("{{FOOTER}}", footer_html)
            .replace("{{TRACKING}}", "true" if tracking else "false")
            .replace("{{FONT_LINK}}", E(font_link([name_font, head_font, "Inter"] + (["Londrina Solid"] if cfg.get("credit", True) else []))))
            .replace("{{NAME_FONT}}", font_stack(name_font))
            .replace("{{HEAD_FONT}}", font_stack(head_font))
            .replace("{{BG_LIGHT}}", f"--bg:{BG[0]};--card:{BG[1]};--line:{BG[2]};--muted:{BG[3]};")
            .replace("{{BG_DARK}}", f"--bg:{BG[4]};--card:{BG[5]};--line:{BG[6]};--muted:{BG[7]};")
            .replace("{{BODY_CLASS}}", " ".join(c for c in [f"h-{head_style}", "h-accent" if head_color == "accent" else ""] if c))
            .replace("{{HTML_CLASS}}", "anim" if animations else "")
            .replace("{{NAME_WEIGHT}}", "400" if FONT_WEIGHTS.get(name_font, "x") is None else "600")
            .replace("{{GSAP}}", '<script src="js/gsap.min.js" defer></script>' if animations else ""))
    if animations:
        os.makedirs(os.path.join(out, "js"), exist_ok=True)
        shutil.copy(os.path.join(HERE, "..", "references", "vendor", "gsap.min.js"), os.path.join(out, "js", "gsap.min.js"))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    with open(os.path.join(out, "go.json"), "w", encoding="utf-8") as f:
        json.dump({"links": go, "utmSource": utm}, f, indent=2)

    # report for Claude to relay
    print(f"Built {out}/index.html with {n} section(s) and {len(go)} tracked link(s).")
    for title_, accent, c in report:
        notes = []
        if c["adjusted_light"]:
            notes.append(f"light mode uses {c['light']} for readability")
        if c["adjusted_dark"]:
            notes.append(f"dark mode uses {c['dark']}")
        print(f"- {title_}: {accent}" + (f" ({'; '.join(notes)})" if notes else ""))
    if len(featured) > 2:
        print(f"Note: {len(featured)} links are featured ({', '.join(featured)}). One or two stands out best.")
    if not tracking:
        print("Click tracking is off in this build (direct links).")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--out", default="site")
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    build(cfg, a.out, a.preview, os.path.dirname(os.path.abspath(a.config)))

if __name__ == "__main__":
    main()
