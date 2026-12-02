---
name: repo-lessons
description: Turn a talk, video, podcast, screenshot or pasted transcript into lessons for the current repo, with timestamped receipts. Trigger on "/repo-lessons", "lessons from this talk for this repo", or a media path or URL plus words like lessons.
argument-hint: "[path | directory | url] [--print]"
---

# /repo-lessons — lessons from a talk, video, screenshot or transcript

Turn one source into a short entry of lessons that apply to the repo in the current
working directory, then save it under `docs/lessons/`.

## Hard rules

- Every lesson cites `[mm:ss]` or `[img N]` copied exactly from the transcript.
- Never invent a quote, number, statistic, timecode or claim. If the transcript does
  not support it, leave it out.
- Quotes inside Receipts are verbatim. Do not paraphrase inside quotation marks.
- Name only files, modules, directories or stack choices that appeared in step 3. If
  you are unsure a path exists, do not name it.
- Write files with the Read/Write/Edit tools only. No shell redirection (`>`, `>>`,
  `tee`), no `sed -i`, no `mkdir`.
- Get the source only through the bundled script. Do not install tools, download a
  model, or fetch media another way without asking first.
- Do not run `git add` or `git commit`.

## Step 1 — resolve the input

The argument is everything after `/repo-lessons`.

- **Path**: an audio or video file, a `.txt` / `.md` / `.srt` / `.vtt` transcript, or
  one image.
- **Directory**: a folder of images; the script reads them in name order.
- **URL**: a public media page. Needs `yt-dlp` on PATH.
- **Nothing** and no pasted text: pass `--clipboard`.
- **Pasted text** in the message with no path: save it with the Write tool to a new
  `.txt` under the system temp dir (`$TMPDIR`), pass that path, and tell the user the
  temp path.
- Strip a trailing `--print`, or the words "don't save", and remember it for step 5.

## Step 2 — get the transcript

Run with Bash and a 600000 ms timeout:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/media_ingest.py" <input>
```

Use `--clipboard` in place of `<input>` for the clipboard case.

- If `CLAUDE_PLUGIN_ROOT` is empty the skill was copied by hand: stop and tell the
  user to run the same `media_ingest.py` from wherever they put it.
- Non-zero exit: show the single `media_ingest:` line from stderr and stop. Do not
  retry by another route and do not change the input.
- If stderr says the model is missing: give the user the exact
  `media_ingest.py --download-model <name>` command and stop. Do not start a 1.5 GB
  download unasked.
- Success: the **last stdout line** is the path to a `.md` file. Read it.

The `.md` holds `**Title:**` (optional), `**Source:**`, `**Duration:**` (audio only),
then `## Transcript`. Then:

- Audio and video: paragraphs prefixed `[mm:ss]`.
- Text, SRT, VTT: passed through; cue timestamps are already `[mm:ss]`.
- Images: one `### [img N]` block per image, each with an `Image:` path. Read every
  such path with your own vision. What you see is the transcript for `[img N]`; cite
  it as `[img N]` and quote the on-screen words exactly.

## Step 3 — repo context

In the current working directory, read only:

1. The first ~150 lines of the first found of `AGENTS.md`, `CLAUDE.md`, `README.md`.
2. One manifest if present: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`,
   `Gemfile`, `Package.swift`, `composer.json`.
3. `ls` of the top level.
4. `git log -n 8 --oneline`. Skip if this is not a git repo.

That is at most ~6 files. Read no source files, no other docs, no TODOs, no lockfiles.

If `ls` shows no manifest and no source tree, you are outside a repo: say so in your
reply, and keep Applies now general or empty.

## Step 4 — write the entry

Entry shape, exactly:

````markdown
## <talk title or first line of source> — <YYYY-MM-DD>
Source: <path or URL from the .md **Source:** line>

### Applies now
- **<imperative action naming a real file, module, dir or stack choice from step 3>** — <1–2 sentences why> [mm:ss]

### Skip / doesn't fit
- <recommendation from the source> — <one-line reason tied to this repo's stack, scale or stage> [mm:ss]

### Receipts
- [mm:ss] "<short exact quote from the transcript>"

### Next experiment
<one task doable in ≤30 minutes in this repo>
````

Rules:

- **Title**: the `.md` `**Title:**` value; else the first non-empty transcript line,
  cut to ~80 characters; else the source file name.
- **Date**: today, `YYYY-MM-DD`.
- **Source**: the `.md` `**Source:**` value, unchanged.
- **Applies now**: 3–6 items, fewer if fewer truly apply. Zero is allowed and honest:
  then write `- None apply.` and one line saying why.
- **Skip / doesn't fit**: 1–3 items the source recommends that this repo should not do,
  each with a reason tied to its stack, scale or stage.
- **Receipts**: one line per item above, in the same order, timestamp plus a short exact
  quote. No quote you cannot read in the transcript.
- **Next experiment**: one task doable in ≤30 minutes in this repo.

## Step 5 — save

- Default target: `docs/lessons/<slug>.md` at the repo root. The slug is the title in
  kebab-case, at most 6 words.
- `--print` or "don't save": print the entry and stop. Create no file and no directory.
- Duplicate check first: `grep -rnF "Source: <source>" docs/lessons/`. On a match, say
  where and add nothing.
- Missing file: Write the entry as the whole file. The Write tool creates the parent
  directories.
- Existing file: read it first, keep every earlier entry byte-for-byte, and add the new
  entry after one blank line with Edit at the end. Never overwrite or reorder.
- Run `git status --porcelain`. If `docs/lessons/` already has uncommitted changes,
  still write, since this only adds files, and mention it.
- Then print the entry and the saved path.

Reply with the entry, the path, and any note above. Nothing else.
