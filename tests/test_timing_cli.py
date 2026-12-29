"""Exercise the public timing command including malformed and file input."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "csd-director"
CLI = [sys.executable, "scripts/check_timing.py"]


class TimingCliTests(unittest.TestCase):
    def run_cli(self, raw=b"", *args, ok=False):
        proc = subprocess.run(CLI + list(args), cwd=SKILL, input=raw, capture_output=True)
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stdout or proc.stderr)
        self.assertEqual(proc.stderr, b"")
        report = json.loads(proc.stdout.decode("utf-8"))
        self.assertEqual(report["ok"], ok, report)
        self.assertEqual(bool(report["errors"]), not ok, report)
        return report

    def test_file_bom_and_stdin_are_equivalent(self):
        raw = '{"duration":1,"picture":[[0,1]]}'.encode("utf-8-sig")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "一秒 片段.json"
            path.write_bytes(raw)
            self.assertEqual(self.run_cli(raw, ok=True), self.run_cli(b"", str(path), ok=True))
            self.run_cli(b"", str(path.with_suffix(".missing")))

    def test_duplicate_keys_never_overwrite_data(self):
        for raw in [
            '{"duration":1,"duration":2,"picture":[[0,2]]}',
            '{"duration":1,"picture":[[0,1]],"speech":['
            '{"at":[0,1],"who":"甲","who":"乙","text":"好","rate":2}]}',
        ]:
            with self.subTest(raw=raw):
                self.assertIn("重复", self.run_cli(raw.encode())["errors"][0])

    def test_invalid_input_always_returns_a_json_error(self):
        for raw in (b"\xff", b"{", b"[1]", b"[" * 5000 + b"]" * 5000,
                    b'{"duration":' + b"9" * 400 + b"}",
                    br'{"duration":1,"picture":[[0,1]],"speech":['
                    br'{"who":"\ud800","text":"a","measured":1,"at":[0,1]}]}',
                    br'{"duration":1,"picture":[[0,1]],"speech":['
                    br'{"who":"a","text":"\ud800","measured":1,"at":[0,1]}]}'):
            with self.subTest(raw=raw[:60]):
                self.run_cli(raw)

    def test_no_missing_picture_even_below_old_tolerance(self):
        for key in ("", ',"picture":[]'):
            self.run_cli(('{"duration":0.0000001' + key + '}').encode())

    def test_just_over_thirty_requires_two_units(self):
        self.run_cli(b'{"duration":30.0000005,"picture":[[0,30.0000005]]}')
        self.run_cli(b'{"duration":60.0000005,"picture":[[0,60.0000005]],'
                     b'"units":[[0,30],[30,60.0000005]]}')

    def test_decimal_boundaries_and_exact_fit(self):
        self.run_cli(b'{"duration":34.2,"picture":[[0,4.2],[4.2,34.2]],'
                     b'"units":[[0,4.2],[4.2,34.2]],'
                     b'"speech":[{"who":"A","text":"go","at":[0.1,0.3],"measured":0.2}]}',
                     ok=True)

    def test_roundoff_cannot_create_negative_capacity_or_false_overlap(self):
        result = self.run_cli(b'{"duration":0.5,"picture":[[0,0.5]],'
                              b'"quiet":[[0,0.30000000000000004]],"speech":['
                              b'{"who":"A","text":"go","at":[0.3,0.5],"measured":0.2}]}',
                              ok=True)
        self.assertEqual(result["unreserved_s"], 0)
        result = self.run_cli(b'{"duration":0.3,"picture":[[0,0.3]],'
                              b'"quiet":[[0,0.30000000000000004]]}', ok=True)
        self.assertEqual(result["speech_capacity_s"], 0)
        self.assertEqual(result["unreserved_s"], 0)

    def test_small_overrun_is_not_reported_as_zero(self):
        result = self.run_cli(b'{"duration":1,"picture":[[0,1]],"speech":['
                              b'{"who":"A","at":[0,1],"text":"go","measured":1.0004}]}')
        self.assertNotIn(" 0.000s", result["errors"][0])
        self.assertLess(result["lines"][0]["slack_s"], 0)

    def test_malformed_speech_options(self):
        for extra in ({"rate": True}, {"rate": 0}, {"measured": 0}, {"rate": 3, "pause": -1},
                      {"measured": 1, "pause": 0}, {"measured": 1, "overlap": 1},
                      {"measured": 1, "who": " "}, {"measured": 1, "text": ""}):
            with self.subTest(extra=extra):
                line = {"at": [0, 1], "who": "A", "text": "走", **extra}
                self.run_cli(json.dumps({"duration": 1, "picture": [[0, 1]],
                                         "speech": [line]}).encode())
