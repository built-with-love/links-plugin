// Links page Worker: serves the static page and counts clicks.
// /go/<slug>   -> counts the click, then redirects to the real link
// /            -> counts a page view, then serves the page
// Counts go to Workers Analytics Engine (binding CLICKS). No cookies, no IP addresses:
// each data point is the link, the ?src= tag and the visitor's country only.

let MAP = null;

async function links(env, request) {
  if (MAP) return MAP;
  const res = await env.ASSETS.fetch(new URL("/go.json", request.url));
  MAP = res.ok ? await res.json() : { links: {} };
  return MAP;
}

function cleanSrc(v) {
  return (v || "").toLowerCase().replace(/[^a-z0-9_-]/g, "").slice(0, 40);
}

function count(env, kind, slug, src, request) {
  try {
    env.CLICKS?.writeDataPoint({
      blobs: [kind, slug, src, request.cf?.country || ""],
      indexes: [slug || kind],
    });
  } catch (_) {
    // Counting must never break the page.
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const src = cleanSrc(url.searchParams.get("src"));

    if (url.pathname.startsWith("/go/")) {
      const slug = decodeURIComponent(url.pathname.slice(4)).replace(/\/$/, "");
      const map = await links(env, request);
      const dest = map.links?.[slug];
      if (!dest) return Response.redirect(new URL("/", url).toString(), 302);
      count(env, "click", slug, src, request);
      let target = dest;
      if (map.utmSource) {
        try {
          const t = new URL(dest);
          if (!t.searchParams.has("utm_source")) {
            t.searchParams.set("utm_source", map.utmSource);
            t.searchParams.set("utm_medium", "links");
            if (src) t.searchParams.set("utm_campaign", src);
          }
          target = t.toString();
        } catch (_) {}
      }
      return new Response(null, { status: 302, headers: { Location: target, "Cache-Control": "no-store" } });
    }

    if (url.pathname === "/go.json") return new Response("Not found", { status: 404 });

    if (url.pathname === "/" || url.pathname === "/index.html") {
      count(env, "view", "", src, request);
    }
    return env.ASSETS.fetch(request);
  },
};
