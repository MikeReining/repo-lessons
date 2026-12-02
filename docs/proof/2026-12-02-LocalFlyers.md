Saved the entry; here's the final version.

## My name is Jake Kopp and I'm one of the co-founders at Scratch AI — 2026-12-02
Source: jake-coppen-talk.wav

### Applies now
- **Make `scripts/staples_share_cards.mjs` (`npm run staples:share-cards`) emit a 7–12 image carousel whose first card is a numbered, specific hook** — The talk says the hook is the first image and numbers/lists/rankings stop the scroll; a ranked "cheapest staples" set fits the staples data. [01:05] [01:22]
- **Make the last card of that carousel a three-part call to action: why, name, where** — Show a real screen of the shopper list, name the app, and say where to go (a URL or app-store badge). This needs one clear action for the viewer. [04:52] [05:19]
- **Have every slide deliver on the hook's promise, using facts from the data in `data/` and the offer rules in `docs/product/SSOT.md`** — The middle must pay off the hook, and stats drive saves and shares; this repo's "truth before surface" rule already keeps those facts honest. [03:00] [08:29]
- **Post at a steady daily rate and track shares, saves and share of slides viewed per carousel** — These are the metrics the speaker names as most important for slideshows; log them in a doc under `docs/` so winners are identifiable. [08:29] [15:00]
- **Reuse a winning carousel as-is, and remake it by keeping the middle and call to action with new hooks** — A repost of a good post still earns views, and swapping hooks is cheap with a generated card script. [13:26] [13:47]

### Skip / doesn't fit
- Use the Volume library over MCP to find viral formats — it is the speaker's own product and this repo has no social-content pipeline to plug it into; copy formats by hand from a few local-deals accounts first. [12:42]
- Run a brand account and a "random" personal account to test mindshare vs conversion — at this stage with a single local market, one account is enough; revisit once there is a baseline of results. [10:49]
- Rage-bait in the middle of slides — it conflicts with this repo's facts-first rule ("Truth before surface") and with local-shopper trust. [04:04]

### Receipts
- [01:05] "In a piece of faceless content, that's the first image."
- [05:19] "A call to action screen for an app needs to have those three things."
- [03:00] "It needs to deliver on the promise that the hook outlined."
- [08:29] "the most important metrics for a slideshow are shares, saves, and percent of the video consumed."
- [13:47] "keep them and make 10 different hooks"
- [12:42] "Volume is a library that shows you the content that's going viral in your niche every single day."
- [10:49] "the trade-off here is between Mindshare and conversions"
- [04:04] "Ragebait also works very well for slideshows"

### Next experiment
Run `npm run staples:share-cards` once, look at the first and last card, and write on a scratch note whether the first card has a number and a clear promise and whether the last card has why, name and where. List the gaps; do not fix them yet.

**Saved to:** `docs/lessons/my-name-is-jake-kopp-and.md`

**Notes:**
- The transcript had no title, so the heading is the first transcript line.
- `docs/lessons/` didn't exist, so the file is new, with no earlier entries.
- I haven't run `staples:share-cards`. I only know the script name from `package.json`, so I'm assuming it makes image cards.
- I didn't run `git add` or `git commit`.
