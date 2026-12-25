"""Run from the repository root with python -m unittest discover -s tests."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "csd-director"
CHECKER = SKILL / "scripts" / "check_timing.py"


class TimingTests(unittest.TestCase):
    def verify(self, timeline, ok=True, **expected):
        result = subprocess.run(
            [sys.executable, str(CHECKER)],
            input=json.dumps(timeline, ensure_ascii=False).encode("utf-8"),
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr or result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["ok"], ok, report)
        self.assertEqual(bool(report["errors"]), not ok, report)
        for key, value in expected.items():
            self.assertEqual(report[key], value, key)

    def setUp(self):
        self.clip = dict(duration=30, picture=[[0, 30]])
        self.a = dict(at=[0, 3], who="甲", text="等等。", rate=3)
        self.b = dict(at=[2, 4], who="乙", text="等谁？", rate=3)

    def test_documented_example(self):
        guide = (SKILL / "references" / "timing.md").read_text(encoding="utf-8")
        sample = re.search(r"\x60{3}json\n(.*?)\x60{3}", guide, re.S)
        self.assertIsNotNone(sample)
        self.verify(json.loads(sample[1]), speech_capacity_s=18, unreserved_s=6, units=1)

    def test_no_dialogue(self):
        self.verify(self.clip, unreserved_s=30)

    def test_overlapping_quiet_periods_count_once(self):
        self.verify(dict(self.clip, quiet=[[0, 3], [4, 7], [27, 30], [27, 30]]),
                    speech_capacity_s=21)

    def test_thirty_seconds_is_one_request(self):
        self.verify(dict(self.clip, units=[[0, 15], [15, 30]]), False)

    def test_picture_gap(self):
        self.verify(dict(self.clip, picture=[[0, 10], [11, 30]]), False)

    def test_picture_overlap(self):
        self.verify(dict(self.clip, picture=[[0, 10], [9, 30]]), False)

    def test_long_clip_needs_units(self):
        self.verify(dict(duration=30.1, picture=[[0, 30.1]]), False)

    def test_valid_long_clip(self):
        self.verify(dict(duration=45, picture=[[0, 20], [20, 45]],
                         units=[[0, 20], [20, 45]]), units=2)

    def test_line_exceeds_window(self):
        self.verify(dict(self.clip, speech=[dict(self.a, text="一二三四五六七八九十")]), False)

    def test_unplanned_overlap(self):
        self.verify(dict(self.clip, speech=[self.a, self.b]), False)

    def test_intentional_overlap(self):
        lines = [dict(line, overlap=True) for line in (self.a, self.b)]
        self.verify(dict(self.clip, speech=lines), unreserved_s=26)

    def test_same_speaker_cannot_overlap(self):
        lines = [dict(line, overlap=True, who="甲") for line in (self.a, self.b)]
        self.verify(dict(self.clip, speech=lines), False)

    def test_digits_need_spoken_form(self):
        self.verify(dict(self.clip, speech=[dict(self.a, text="2026年")]), False)

    def test_spoken_form(self):
        self.verify(dict(self.clip, speech=[dict(self.a, text="2026年", spoken="二零二六年")]))

    def test_measured_line(self):
        line = dict(at=[1, 4], who="甲", text="Come in", measured=2)
        self.verify(dict(self.clip, speech=[line]))

    def test_speech_during_quiet(self):
        self.verify(dict(self.clip, quiet=[[0, 1]], speech=[self.a]), False)

    def test_line_split_between_requests(self):
        self.verify(dict(duration=40, picture=[[0, 21], [21, 40]],
                         units=[[0, 21], [21, 40]], speech=[dict(self.a, at=[20, 23])]), False)

    def test_invalid_track(self):
        self.verify(dict(self.clip, quiet=None), False)

    def test_misspelled_field(self):
        self.verify(dict(self.clip, spech=[self.a]), False)

    def test_nonfinite_duration(self):
        self.verify(dict(duration=float("inf"), picture=[[0, 30]]), False)


if __name__ == "__main__":
    unittest.main()
