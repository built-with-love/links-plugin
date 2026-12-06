---
name: links-stats
description: "This skill should be used when the user runs \"/links-stats\" or asks about their links page traffic: \"what got clicked\", \"how many people visited my links page\", \"which links are popular\", \"did anyone use the QR code\", \"clicks from my resume\"."
metadata:
  version: "0.1.0"
---

# Click counts

Read the `links-rules` skill first. Counts exist only when the page runs on Cloudflare with `tracking.mode` set to `cloudflare`.

1. Ask the time window if not given (*Choices*: Last 7 days (Recommended), Last 30 days, Last 90 days). Analytics Engine keeps about 3 months.
2. The script needs the user's Cloudflare **account ID** (dashboard, right side of the account home page) and an **API token** with **Account Analytics: Read** (My Profile → API Tokens → Create token → Custom). Ask for each one at a time. Don't save the token to any file or to memory; use it for this run only.
3. Run: `CF_ACCOUNT_ID=<id> CF_API_TOKEN=<token> python3 ../links-rules/scripts/stats.py --days <n> --json`
   If the call can't reach api.cloudflare.com from here, give the user the command to run on their own computer (without `--json`) and ask them to paste the output.
4. Report in plain words, leading with the answer to what they asked:
   - total page views and clicks, and the click rate (clicks ÷ views);
   - the top 5 links;
   - where visitors came from (`?src=` tags; blank means they came directly or from an untagged link);
   - anything notable, such as a link nobody clicks or a source that sends visitors who click a lot.
   Counts are sampled when traffic is very high, so treat them as close estimates. Show a small chart if it helps.
5. Offer one useful next step, such as moving a popular link up, retiring a dead one, or a tagged link for a source that isn't tagged yet.
