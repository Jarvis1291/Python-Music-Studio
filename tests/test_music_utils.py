import tempfile
import unittest
from pathlib import Path
from music_utils import active_lyric_index, fmt_time, parse_lrc

class MusicUtilsTests(unittest.TestCase):
    def test_multiple_timestamps_and_sorting(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.lrc"
            path.write_text(
                "[00:02.50][00:01.5]Second line\n[00:03:250]Third line\n",
                encoding="utf-8"
            )
            self.assertEqual(parse_lrc(path), [
                (1.5, "Second line"),
                (2.5, "Second line"),
                (3.25, "Third line")
            ])

    def test_metadata_and_invalid_seconds(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.lrc"
            path.write_text("[ar:Artist]\n[00:75.00]Bad cue\n[00:04]Good cue\n")
            self.assertEqual(parse_lrc(path), [(4.0, "Good cue")])

    def test_missing_file(self):
        self.assertEqual(parse_lrc("missing-test-file-12345.lrc"), [])

    def test_active_lyric(self):
        cues = [(1.0, "one"), (2.5, "two"), (4.0, "three")]
        self.assertEqual(active_lyric_index(cues, 0.5), -1)
        self.assertEqual(active_lyric_index(cues, 2.5), 1)
        self.assertEqual(active_lyric_index(cues, 9.0), 2)

    def test_time_format(self):
        self.assertEqual(fmt_time(0), "00:00")
        self.assertEqual(fmt_time(65000), "01:05")
        self.assertEqual(fmt_time(-1000), "00:00")

if __name__ == "__main__":
    unittest.main()