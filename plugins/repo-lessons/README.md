# repo-lessons plugin

The Claude Code plugin behind [repo-lessons](../../README.md).

## What it does

It takes one source, reads the repo in the current working directory, and writes a short entry of lessons that apply to that repo. Each lesson names a real file, module, directory or stack choice, and each one points to a timestamp or image in the source. It also lists what from the source does not fit this repo.

## Inputs

- An audio or video file.
- A transcript: `.txt`, `.md`, `.srt` or `.vtt`.
- One image, or a folder of images read in name order.
- A public media URL, if `yt-dlp` is installed.
- Pasted text, or the clipboard when there is no argument.

Add `--print` to write nothing and print the entry instead.

## Output shape

By default the entry goes to `docs/lessons/<slug>.md`, appended to earlier entries in the same file. A source already in that file is skipped.

```
## <title> — <YYYY-MM-DD>
Source: <path or URL>

### Applies now
- **<action naming a real file>** — <why> [mm:ss]

### Skip / doesn't fit
- <recommendation from the source> — <why it doesn't fit> [mm:ss]

### Receipts
- [mm:ss] "<exact quote from the source>"

### Next experiment
<one task doable in 30 minutes in this repo>
```

Receipts use `[mm:ss]` for audio, video and transcripts, or `[img N]` for images. Quotes are verbatim.

For install, dependencies and what runs where, see the [root README](../../README.md).
