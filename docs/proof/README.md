# Live proof, 2026-12-02 (Sprint 2 + 3)

`claude -p "/repo-lessons:repo-lessons <source>" --plugin-dir plugins/repo-lessons --model sonnet`, run in throwaway clones of two of Mike's repos.

| Run | Source | Repo | Result |
| --- | --- | --- | --- |
| `2026-12-02-X.md` | Jake Coppen talk, 15 min wav | X (content factory) | 4 applies / 3 skip, saved to docs/lessons/ |
| `2026-12-02-LocalFlyers.md` | same talk | LocalFlyers (grocery deals) | 5 applies / 3 skip, saved; lessons differ per repo |
| `2026-12-02-X-images.md` | Ben Chan 5-image post | X | 5 applies / 3 skip, `--print`, nothing written |
| `2026-12-02-greg-isenberg-on-repo-lessons.md` | Greg Isenberg open-source talk, 37:38 wav | this repo, installed fresh from GitHub with `/plugin marketplace add` | 4 applies / 3 skip, 5 of 5 paths, 7 of 7 quotes at their timestamps, 10:02 end to end |

Checked by a script, not by the agent's own report:
- Every path the entries name exists in that clone: 24 of 24.
- Every quoted Receipt appears in the source: 15 of 15 against the whisper transcript, 8 of 8 against an independent Claude Haiku reading of the same images, and 7 of 7 against the transcript at their timestamps.

Transcription took 2:28 for the 15 min talk (large-v3-turbo, M4). The runs reused that cached transcript.
