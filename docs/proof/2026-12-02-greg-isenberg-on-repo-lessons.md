## Can we talk about how there's open source founders making millions of dollars — 2026-12-02
Source: greg-isenberg-open-source.wav (https://x.com/gregisenberg/status/2127583478761836574)

### Applies now
- **Keep the MIT `LICENSE` and say why in `README.md`** — A free local tool with no hosted tier has nothing to protect from forks, and the talk says to pick the license for your end goal. [26:14] [28:48]
- **Keep the `README.md` opening about the outcome, not "open source"** — Papermark and Postiz barely mention open source on their landing pages; users come for the product, and the repo is the same. [14:50]
- **Link `plugins/repo-lessons/scripts/media_ingest.py` from the "What runs where" section of `README.md`** — Transparency is the reason people pick the open version, so let readers check the local-only claim in the code. [11:14]
- **Make `plugins/repo-lessons/tests/test_media_ingest.py` the gate for outside pull requests** — The talk says AI makes contributing easy and projects now run automated checks on every PR; here the test file is the check. [08:11] [30:30]

### Skip / doesn't fit
- Offer a paid hosted version at roughly $15–20 a month — this repo is a local plugin with no server to host, and the speaker's model depends on that. [12:03]
- Split the code into a free part and an `ee/` enterprise folder, or choose AGPL — the repo is one script plus one skill file, with no paid tier to separate. [27:52]
- Clone a hyped product the day after it launches to win stars — this is a niche utility, not a SaaS alternative with a trend to ride. [17:37]

### Receipts
- [26:14] "And you literally can do whatever you want with them."
- [14:50] "They don't say like open source in their hero copy or anything like that."
- [11:14] "It's transparent. You can see what's happening."
- [30:30] "checking it over on every pull request"
- [12:03] "pay $15 a month for the cloud hosted version"
- [27:52] "they have an EE folder, which is like an enterprise folder"
- [17:37] "if you jump on the right trend and like a popular topic"

### Next experiment
Add one line under License in `README.md` saying why MIT, and add a link to `plugins/repo-lessons/scripts/media_ingest.py` in "What runs where". Then run `plugins/repo-lessons/tests/test_media_ingest.py` once and note the command in the README.
