import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "media_ingest.py"
BASE_EN = Path.home() / ".cache" / "whisper" / "ggml-base.en.bin"

SPEECH = ("The quick brown fox jumps over the lazy dog. "
          "Repo lessons turns talks into action items.")


def audio_ready():
    return bool(shutil.which("say") and shutil.which("whisper-cli")
                and BASE_EN.is_file())


class MediaIngestTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cache = self.tmp / "cache"
        self.cache.mkdir()
        self.env = dict(os.environ, REPO_LESSONS_CACHE=str(self.cache))
        self.empty_path = self.tmp / "empty-bin"
        self.empty_path.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_script(self, *args, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True, text=True, env=env or self.env,
        )

    def body(self, result):
        lines = result.stdout.rstrip("\n").splitlines()
        return "\n".join(lines[:-1]).strip()

    def make_speech(self):
        speech = self.tmp / "s.aiff"
        subprocess.run(["say", "-o", str(speech), SPEECH], check=True)
        return speech

    # 1. the real proof: whisper.cpp actually transcribes speech
    @unittest.skipUnless(audio_ready(), "say, whisper-cli or ggml-base.en.bin missing")
    def test_audio_transcription(self):
        speech = self.make_speech()
        env = dict(self.env, REPO_LESSONS_MODEL_PATH=str(BASE_EN))
        result = self.run_script(speech, "--model", "base.en", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout.lower()
        self.assertIn("quick brown fox", out)
        self.assertIn("lazy dog", out)
        self.assertIn("action items", out)
        self.assertRegex(result.stdout, r"\[\d{2}:\d{2}\]")
        self.assertIn("[00:0", result.stdout)

    # 2. second run is a cache hit, fast, same output path
    @unittest.skipUnless(audio_ready(), "say, whisper-cli or ggml-base.en.bin missing")
    def test_audio_second_run_is_cache_hit(self):
        speech = self.make_speech()
        env = dict(self.env, REPO_LESSONS_MODEL_PATH=str(BASE_EN))
        first = self.run_script(speech, "--model", "base.en", env=env)
        self.assertEqual(first.returncode, 0, first.stderr)

        started = time.monotonic()
        second = self.run_script(speech, "--model", "base.en", env=env)
        elapsed = time.monotonic() - started

        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(first.stdout.strip().splitlines()[-1],
                         second.stdout.strip().splitlines()[-1])
        self.assertEqual(first.stdout, second.stdout)
        self.assertLess(elapsed, 1.0)

    # 3. srt -> timestamped paragraphs, no arrow, no cue numbers
    def test_srt_passthrough(self):
        srt = self.tmp / "clip.srt"
        srt.write_text(
            "1\n"
            "00:00:01,000 --> 00:00:03,000\n"
            "Hello from the first cue.\n"
            "\n"
            "2\n"
            "00:01:05,500 --> 00:01:08,000\n"
            "<b>Second</b> cue here.\n"
        )
        result = self.run_script(srt)
        self.assertEqual(result.returncode, 0, result.stderr)
        body = self.body(result)
        paragraphs = [l for l in body.splitlines() if l.strip()]
        self.assertEqual(len(paragraphs), 2)
        self.assertIn("[00:01] Hello from the first cue.", paragraphs)
        self.assertIn("[01:05] Second cue here.", paragraphs)
        self.assertNotIn("-->", body)
        self.assertNotIn("00:00:01,000", body)
        self.assertNotIn("<b>", body)

    # 4. two images -> [img 1], [img 2] in given order with cached paths,
    #    while the Source line keeps the original absolute paths
    def test_two_images(self):
        first = self.tmp / "a.png"
        second = self.tmp / "b.png"
        first.write_bytes(b"\x89PNG\r\n\x1a\nfirst")
        second.write_bytes(b"\x89PNG\r\n\x1a\nsecond")

        result = self.run_script(first, second)
        self.assertEqual(result.returncode, 0, result.stderr)
        body = self.body(result)
        self.assertLess(body.index("[img 1]"), body.index("[img 2]"))

        paths = re.findall(r"(?m)^Image: (.+)$", body)
        self.assertEqual(len(paths), 2)
        self.assertTrue(paths[0].endswith("-img1.png"))
        self.assertTrue(paths[1].endswith("-img2.png"))
        for path in paths:
            self.assertTrue(Path(path).is_file(), path)

        md_path = Path(result.stdout.strip().splitlines()[-1])
        source = re.search(r"(?m)^\*\*Source:\*\* (.+)$",
                           md_path.read_text())
        self.assertIsNotNone(source)
        self.assertEqual(
            source.group(1),
            f"{first.resolve()}, {second.resolve()}",
        )

    # 5. URL with no yt-dlp on PATH -> one clean error line
    def test_url_without_ytdlp(self):
        env = dict(self.env, PATH=str(self.empty_path))
        result = self.run_script("https://example.com/talk", env=env)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.strip(),
            "media_ingest: cannot fetch URL; pass a local file, image or "
            "transcript instead",
        )

    # 6. --check with empty PATH -> ffmpeg missing, exit 1
    def test_check_with_empty_path(self):
        env = dict(self.env, PATH=str(self.empty_path))
        result = self.run_script("--check", env=env)
        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stdout, r"(?m)^ffmpeg\s+missing")


if __name__ == "__main__":
    unittest.main()
