# repo-lessons

You give it a talk, podcast, video, screenshot or transcript, and it writes the lessons that apply to the repo you're in, each with a timestamp you can check.
By Mike Reining ([@mikereining](https://x.com/mikereining)).

## Why

Saved talks pile up.
General takeaways rarely touch your code.
This reads your repo first, so a lesson names a file you actually have.
It also says what to skip.

## Example

The same 15-minute talk run against two different repos gave different lessons: [the X run](docs/proof/2026-12-02-X.md) and [the LocalFlyers run](docs/proof/2026-12-02-LocalFlyers.md).

```markdown
## My name is Jake Kopp and I'm one of the co-founders at Scratch AI — 2026-12-02

### Applies now
- **Make `scripts/staples_share_cards.mjs` (`npm run staples:share-cards`) emit a 7–12 image carousel whose first card is a numbered, specific hook** — The talk says the hook is the first image and numbers/lists/rankings stop the scroll; a ranked "cheapest staples" set fits the staples data. [01:05] [01:22]
- **Make the last card of that carousel a three-part call to action: why, name, where** — Show a real screen of the shopper list, name the app, and say where to go (a URL or app-store badge). This needs one clear action for the viewer. [04:52] [05:19]

### Skip / doesn't fit
- Use the Volume library over MCP to find viral formats — it is the speaker's own product and this repo has no social-content pipeline to plug it into; copy formats by hand from a few local-deals accounts first. [12:42]

### Receipts
- [01:05] "In a piece of faceless content, that's the first image."
- [05:19] "A call to action screen for an app needs to have those three things."
- [12:42] "Volume is a library that shows you the content that's going viral in your niche every single day."
```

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

Transcription runs on your Mac with whisper.cpp. The script uploads nothing.

The lessons are written by your coding agent. That means the transcript and the repo files the skill reads go to whatever model your agent uses, like any other prompt. That context is at most about 6 files: `AGENTS.md`, `CLAUDE.md` or `README.md`, one manifest, `ls` of the top level, and `git log -n 8`.

Images are read by your agent's own vision.

There is no server, no account and no telemetry.

## Measured

A 15:34 talk transcribed in 2:28 with large-v3-turbo on an M4 Mac. A rerun on the same file is instant because the transcript is cached.

In the proof runs, every file a lesson named existed (19 of 19), and every quoted receipt appeared verbatim in the source (23 of 23). These come from 3 runs, not a benchmark.

## Other agents

The skill is one markdown file plus one Python script that uses only the standard library. It should work in other agents that run shell commands, but it is only tested in Claude Code.

## License

MIT.
