# repo-lessons

You give it a talk, podcast, video, screenshot or transcript, and it writes the lessons that apply to the repo you're in, each with a timestamp you can check.
By Mike Reining ([@mikereining](https://x.com/mikereining)).

## Why

Saved talks pile up.
General takeaways rarely touch your code.
This reads your repo first, so a lesson names a file you actually have.
It also says what to skip.

## Example

Greg Isenberg's 37-minute talk on building open source ([post](https://x.com/gregisenberg/status/2127583478761836574)), run on this repo.

```markdown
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
```

The same tool on a different talk gave different lessons for two other repos: [the X run](docs/proof/2026-12-02-X.md) and [the LocalFlyers run](docs/proof/2026-12-02-LocalFlyers.md).

## Install

In Claude Code:

```
/plugin marketplace add MikeReining/repo-lessons
/plugin install repo-lessons@mike-reining
```

Install the required dependencies with Homebrew:

```
brew install ffmpeg whisper-cpp
```

Optional, for clipboard screenshots and URLs:

```
brew install pngpaste yt-dlp
```

Download the default whisper model once, about 1.6 GB:

```
python3 ~/.claude/plugins/cache/mike-reining/repo-lessons/0.1.0/scripts/media_ingest.py --download-model large-v3-turbo
```

The version directory changes when the plugin updates. Inside the installed plugin, the same file is `${CLAUDE_PLUGIN_ROOT}/scripts/media_ingest.py`.

Check what is present:

```
python3 ~/.claude/plugins/cache/mike-reining/repo-lessons/0.1.0/scripts/media_ingest.py --check
```

`--check` prints each dependency as `ok` or `missing`, with the command to fix a missing one.

## Use

- `/repo-lessons:repo-lessons talk.mp4`
- `/repo-lessons:repo-lessons screenshots/` for a folder of images, read in name order
- `/repo-lessons:repo-lessons notes.srt` for a transcript
- `/repo-lessons:repo-lessons https://youtube.com/...` for a public page, needs yt-dlp
- `/repo-lessons:repo-lessons` with no argument reads the clipboard
- add `--print` to see the entry without saving it

By default the entry is saved to `docs/lessons/<slug>.md` in the repo you are in. The skill checks for the same `Source:` line first and adds nothing if the source is already there.

## What runs where

Transcription runs on your Mac with whisper.cpp, through [one Python file that uses only the standard library](plugins/repo-lessons/scripts/media_ingest.py). The script uploads nothing.

The lessons are written by your coding agent. That means the transcript and the repo files the skill reads go to whatever model your agent uses, like any other prompt. That context is at most about 6 files: `AGENTS.md`, `CLAUDE.md` or `README.md`, one manifest, `ls` of the top level, and `git log -n 8`.

Images are read by your agent's own vision.

There is no server, no account and no telemetry.

## Measured

A 15:34 talk transcribed in 2:28 with large-v3-turbo on an M4 Mac. A rerun on the same file is instant because the transcript is cached.

A 37:38 talk went from audio file to saved lessons in 10:02 on an M4 Mac, transcription included.

In the proof runs, every file a lesson named existed (24 of 24), and every quoted receipt appeared verbatim in the source (30 of 30). These come from 4 runs, not a benchmark.

## Other agents

The skill is one markdown file plus one Python script that uses only the standard library. It should work in other agents that run shell commands, but it is only tested in Claude Code.

## Tests

```
python3 -m unittest discover -s plugins/repo-lessons/tests -v
```

The audio test generates speech with macOS `say` and checks the transcript contains those words.

## License

MIT. This is a local tool with no hosted version, so there is nothing to protect from forks.
