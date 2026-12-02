#!/usr/bin/env python3
"""repo-lessons media ingest: one input -> one readable transcript markdown.

Transcribes audio/video locally with whisper.cpp, passes text through, copies
images into the cache for the host agent to see, and fetches URLs via yt-dlp.
No API calls, no telemetry.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

AUDIO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".mp3", ".m4a", ".wav",
             ".aac", ".ogg", ".opus", ".aiff", ".aif", ".flac", ".m4v"}
TEXT_EXT = {".txt", ".md", ".srt", ".vtt"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic"}
DEFAULT_MODEL = "large-v3-turbo"
MODEL_URL = ("https://huggingface.co/ggerganov/whisper.cpp/resolve/main/"
             "ggml-{}.bin")
URL_FAIL = "cannot fetch URL; pass a local file, image or transcript instead"
THREADS = os.environ.get("REPO_LESSONS_THREADS", "8")

NON_SPEECH = re.compile(
    r"\[[^\]]*\]|\((?:music|laughs?|laughter|applause|silence|sighs?|"
    r"noise|inaudible|blank_audio)\)", re.IGNORECASE)

def die(msg):
    print(f"media_ingest: {msg}", file=sys.stderr)
    sys.exit(1)

def cache_root():
    root = os.environ.get("REPO_LESSONS_CACHE")
    if not root:
        xdg = os.environ.get("XDG_CACHE_HOME")
        root = (str(Path(xdg) / "repo-lessons") if xdg
                else str(Path.home() / ".cache" / "repo-lessons"))
    return Path(root).expanduser().resolve()

def model_file(name):
    env = os.environ.get("REPO_LESSONS_MODEL_PATH")
    return Path(env).expanduser() if env else (
        cache_root() / "models" / f"ggml-{name}.bin")

def fmt_dur(seconds, floor=False):
    seconds = max(0, int(seconds) if floor else round(float(seconds or 0)))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"

def ts(ms):
    return fmt_dur(int(ms) // 1000, floor=True)

def sha_key(*chunks):
    return hashlib.sha256(b"".join(chunks)).hexdigest()[:16]

def is_url(text):
    return bool(re.match(r"^https?://", text, re.IGNORECASE))

def last_line(text):
    lines = [l for l in (text or "").splitlines() if l.strip()]
    return lines[-1].strip() if lines else "unknown error"

def probe_duration(path):
    try:
        return float(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)],
            capture_output=True, text=True).stdout.strip())
    except (OSError, ValueError):
        return 0.0

def paths_plan(raw):
    if len(raw) == 1 and Path(raw[0]).expanduser().is_dir():
        folder = Path(raw[0]).expanduser().resolve()
        images = sorted((p for p in folder.iterdir()
                         if p.is_file() and p.suffix.lower() in IMAGE_EXT),
                        key=lambda p: p.name)
        if not images:
            die(f"no images in directory: {folder}")
        return {"kind": "images", "source": "file", "paths": images,
                "display": str(folder)}
    if len(raw) > 1:
        paths = [Path(x).expanduser().resolve() for x in raw]
        if not all(p.is_file() and p.suffix.lower() in IMAGE_EXT
                   for p in paths):
            die("several inputs are only supported for image files")
        return {"kind": "images", "source": "file", "paths": paths,
                "display": ", ".join(str(p) for p in paths)}
    text = raw[0].strip()
    if is_url(text):
        return {"kind": "audio", "source": "url", "url": text}
    path = Path(text).expanduser()
    if not path.is_file():
        die(f"no such file: {text}")
    ext = path.suffix.lower()
    kind = ("images" if ext in IMAGE_EXT else "audio" if ext in AUDIO_EXT
            else "text" if ext in TEXT_EXT else None)
    if kind is None:
        die(f"unsupported input: {text}")
    plan = {"kind": kind, "source": "file", "paths": [path.resolve()]}
    if kind == "text":
        plan["fmt"] = "cues" if ext in (".srt", ".vtt") else "plain"
    if kind == "images":
        plan["display"] = str(path.resolve())
    return plan

def clipboard_plan():
    if sys.platform == "darwin" and shutil.which("pngpaste"):
        media = cache_root() / "media"
        media.mkdir(parents=True, exist_ok=True)
        shot = media / f"clipboard-{os.getpid()}.png"
        shot.unlink(missing_ok=True)
        try:
            proc = subprocess.run(["pngpaste", str(shot)], capture_output=True)
        except OSError:
            proc = None
        if (proc and proc.returncode == 0 and shot.is_file()
                and shot.stat().st_size):
            return {"kind": "images", "source": "clipboard",
                    "paths": [shot], "temp": shot, "display": "clipboard"}
        shot.unlink(missing_ok=True)
    text = (subprocess.run(["pbpaste"], capture_output=True, text=True).stdout
            if shutil.which("pbpaste") else "")
    if not text.strip():
        die("clipboard is empty")
    if is_url(text.strip()):
        return {"kind": "audio", "source": "url", "url": text.strip()}
    return {"kind": "text", "source": "clipboard", "text": text,
            "fmt": "plain"}

def plan_key(plan):
    if plan["source"] == "url":
        return sha_key(plan["url"].encode("utf-8"))
    if plan["kind"] == "text" and "text" in plan:
        return sha_key(plan["text"].encode("utf-8"))
    return sha_key(*(Path(p).read_bytes() for p in plan["paths"]))

CUE_TIME = re.compile(r"(\d{1,2}):(\d{2})(?::(\d{2}))?[.,](\d{1,3})")

def cue_seconds(line):
    m = CUE_TIME.search(line)
    if not m:
        return None
    a, b, c, frac = m.groups()
    millis = int(frac.ljust(3, "0")) / 1000
    if c is None:
        return int(a) * 60 + int(b) + millis
    return int(a) * 3600 + int(b) * 60 + int(c) + millis

def strip_markup(text):
    text = re.sub(r"<[^>]+>", "", text)        # <i>, <v Announcer>, <c.foo>
    text = re.sub(r"\{\\[^}]*\}", "", text)    # {\an8}
    return re.sub(r"\s+", " ", text).strip()

def cue_paragraphs(raw):
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    out = []
    for block in re.split(r"\n\s*\n", raw):
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        arrow = next((i for i, l in enumerate(lines) if "-->" in l), None)
        start = cue_seconds(lines[arrow]) if arrow is not None else None
        if start is None:
            continue
        body = strip_markup(" ".join(lines[arrow + 1:]))
        if body:
            out.append(f"[{ts(start * 1000)}] {body}")
    return out

def transcribe_audio(src, key, model, media):
    mf = model_file(model)
    if not mf.is_file():
        die(f"model missing; run: media_ingest.py --download-model {model}")
    wav = media / f"{key}.wav"
    if not wav.is_file() or not wav.stat().st_size:
        try:
            proc = subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vn",
                 "-ar", "16000", "-ac", "1", str(wav)],
                capture_output=True, text=True)
        except OSError:
            die("ffmpeg not found; run: brew install ffmpeg")
        if proc.returncode or not wav.is_file():
            die(f"ffmpeg failed: {last_line(proc.stderr)}")
    jbase = media / f"{key}.{re.sub(r'[^A-Za-z0-9_.-]', '_', model)}"
    js = Path(str(jbase) + ".json")
    if not js.is_file() or not js.stat().st_size:
        try:
            proc = subprocess.run(
                ["whisper-cli", "-m", str(mf), "-f", str(wav), "-t",
                 str(THREADS), "-l", "auto", "-oj", "-of", str(jbase)],
                capture_output=True, text=True)
        except OSError:
            die("whisper-cli not found; run: brew install whisper-cpp")
        if proc.returncode or not js.is_file():
            die("whisper-cli failed: " + last_line(proc.stderr or proc.stdout))
    try:
        segs = json.loads(js.read_text())["transcription"]
    except (ValueError, KeyError) as exc:
        die(f"could not read whisper JSON: {exc}")
    return paragraphs(segs), probe_duration(wav)

def _units(segs):
    """Sentence-sized units: (start_ms, segment_end_ms, segment_no, text)."""
    units = []
    for number, seg in enumerate(segs):
        start, end = int(seg["offsets"]["from"]), int(seg["offsets"]["to"])
        text = re.sub(r"\s+", " ", NON_SPEECH.sub(" ", seg["text"])).strip()
        if not text:
            continue
        chunks = [c.strip() for c in re.split(
            r"(?<=[.?!])\s+|(?<=[.?!][\"'”’)\]])\s+", text) if c.strip()]
        total = sum(len(c) for c in chunks) or 1
        seen = 0
        for chunk in chunks:
            units.append((start + (end - start) * seen // total,
                          end, number, chunk))
            seen += len(chunk)
    return units

def paragraphs(segs):
    """Group sentence units into timestamped paragraphs (roughly 1-4 sentences)."""
    units = _units(segs)
    blocks, buf, start = [], [], 0
    for i, (offset, _, seg_no, text) in enumerate(units):
        if not buf:
            start = offset
        buf.append(text)
        if not re.search(r"[.?!][\"'”’)\]]*$", text.rstrip()):
            continue
        para = " ".join(buf)
        words = len(para.split())
        if i + 1 < len(units):
            nxt_offset, _, nxt_seg, _ = units[i + 1]
            gap = 0 if nxt_seg == seg_no else max(0, nxt_offset - units[i][1])
        else:
            gap = 10 ** 9
        sentences = len(re.findall(r"[.?!](?=[\"'”’)\]]*(?:\s|$))", para))
        if words >= 90 or (sentences >= 2 and (gap >= 600 or words >= 45)):
            blocks.append(f"[{ts(start)}] {para}")
            buf = []
    if buf:
        blocks.append(f"[{ts(start)}] " + " ".join(buf))
    return blocks

def fetch_url(url, key, media):
    if not shutil.which("yt-dlp"):
        die(URL_FAIL)
    wav = media / f"{key}.source.wav"
    if not wav.is_file() or not wav.stat().st_size:
        try:
            proc = subprocess.run(
                ["yt-dlp", "--ignore-config", "-x", "--audio-format", "wav",
                 "-o", str(media / f"{key}.source.%(ext)s"), url],
                capture_output=True, text=True)
        except OSError:
            die(URL_FAIL)
        if proc.returncode or not wav.is_file():
            die(URL_FAIL)
    return wav

def md_meta(text):
    m = re.match(r"<!--\s*repo-lessons\s+(.*?)\s*-->", text)
    return (dict(p.split("=", 1) for p in m.group(1).split() if "=" in p)
            if m else {})

def cached_body(md_path):
    text = md_path.read_text()
    marker = "## Transcript\n"
    return text.split(marker, 1)[1].strip() if marker in text else text.strip()

def write_md(md_path, *, kind, model, source, title, display, duration, body):
    lines = [f"<!-- repo-lessons kind={kind} model={model} source={source} -->"]
    lines += [f"**Title:** {title}"] if title else []
    lines.append(f"**Source:** {display}")
    if duration is not None:
        lines.append(f"**Duration:** {fmt_dur(duration)}")
    lines += ["", "## Transcript", "", body, ""]
    md_path.write_text("\n".join(lines), encoding="utf-8")

def check(model):
    deps = [
        ("python3", True, True, None),
        ("ffmpeg", True, bool(shutil.which("ffmpeg")), "brew install ffmpeg"),
        ("whisper-cli", True, bool(shutil.which("whisper-cli")), "brew install whisper-cpp"),
        (f"model {model}", True, model_file(model).is_file(), f"media_ingest.py --download-model {model}"),
        ("pngpaste (optional)", False, bool(shutil.which("pngpaste")), "brew install pngpaste"),
        ("yt-dlp (optional)", False, bool(shutil.which("yt-dlp")), "brew install yt-dlp"),
    ]
    healthy = True
    for name, required, present, hint in deps:
        print(f"{name:<26} " + ("ok" if present else f"missing  {hint}"))
        healthy = healthy and (present or not required)
    return 0 if healthy else 1

def download_model(name):
    dest = model_file(name)
    if dest.is_file() and dest.stat().st_size:
        print(f"model already present: {dest}")
        return 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    try:
        with urllib.request.urlopen(MODEL_URL.format(name), timeout=60) as r, \
                part.open("wb") as f:
            total, done = int(r.headers.get("Content-Length") or 0), 0
            while chunk := r.read(1 << 20):
                f.write(chunk)
                done += len(chunk)
                print(f"\rdownloading {name}: {done / 1e6:.1f} MB", end="",
                      file=sys.stderr, flush=True)
        print(file=sys.stderr)
        part.replace(dest)
    except Exception as exc:
        part.unlink(missing_ok=True)
        die(f"download failed: {exc}")
    print(dest.resolve())
    return 0

def ingest(plan, model, title):
    root = cache_root()
    for sub in ("models", "out", "media"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    out_dir, media = root / "out", root / "media"
    kind = plan["kind"]
    field = model if kind == "audio" else "none"
    key = plan_key(plan)
    md_path = out_dir / f"{key}.md"
    temp = plan.get("temp")
    try:
        meta = md_meta(md_path.read_text()) if md_path.is_file() else {}
        if meta.get("model") == field:
            return cached_body(md_path), md_path
        if kind == "audio":
            if plan["source"] == "url":
                src, display = fetch_url(plan["url"], key, media), plan["url"]
            else:
                src, display = plan["paths"][0], str(plan["paths"][0])
            body, duration = transcribe_audio(src, key, model, media)
            body = "\n\n".join(body)
        elif kind == "text":
            raw = (plan["text"] if "text" in plan else
                   plan["paths"][0].read_text(encoding="utf-8",
                                              errors="replace"))
            body = ("\n\n".join(cue_paragraphs(raw))
                    if plan.get("fmt") == "cues" else raw).strip()
            display = (plan["paths"][0] if "text" not in plan else "clipboard")
            duration = None
        else:
            blocks, shown = [], []
            for number, path in enumerate(plan["paths"], 1):
                dest = media / (f"{key}-img{number}"
                                f"{path.suffix.lower() or '.png'}")
                if not dest.is_file() or not dest.stat().st_size:
                    shutil.copyfile(path, dest)
                shown.append(str(dest))
                blocks.append(f"### [img {number}]\nImage: {dest}\n"
                              "Read this image with your own vision.")
            body, duration = "\n\n".join(blocks), None
            display = plan.get("display", ", ".join(shown))
        write_md(md_path, kind=kind, model=field, source=plan["source"],
                 title=title, display=display, duration=duration, body=body)
        return body, md_path
    finally:
        if temp:
            Path(temp).unlink(missing_ok=True)

def main():
    ap = argparse.ArgumentParser(description="Turn a file, URL, image or "
                                             "clipboard into a transcript.")
    ap.add_argument("inputs", nargs="*", metavar="input")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help=f"whisper.cpp model (default {DEFAULT_MODEL})")
    ap.add_argument("--title", help="optional title line")
    ap.add_argument("--clipboard", action="store_true",
                    help="read the macOS clipboard")
    ap.add_argument("--check", action="store_true",
                    help="dependency status")
    ap.add_argument("--download-model", nargs="?", const=DEFAULT_MODEL,
                    metavar="NAME", help="download a ggml model")
    args = ap.parse_args()
    if args.check:
        return check(args.model)
    if args.download_model is not None:
        return download_model(args.download_model)
    if args.clipboard:
        plan = clipboard_plan()
    elif args.inputs:
        plan = paths_plan(args.inputs)
    else:
        die("usage: media_ingest.py <input>... [--model NAME] [--title TEXT]"
            " | --clipboard | --check | --download-model [NAME]")
    body, md_path = ingest(plan, args.model, args.title)
    print(body)
    print(md_path.resolve())
    return 0

if __name__ == "__main__":
    sys.exit(main())
