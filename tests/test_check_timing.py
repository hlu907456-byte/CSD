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
        return report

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

    def test_continuity_example_and_report(self):
        doc = (SKILL / "references" / "timing.md").read_text(encoding="utf-8")
        example = json.loads(re.findall(r"\x60{3}json\n(.*?)\x60{3}", doc, re.S)[1])
        report = self.verify(example, units=1)
        self.assertEqual(report["lines"][1]["kind"], "内心独白")
        self.assertIs(report["lines"][1]["lip_sync"], False)

    def test_missing_cue_on_one_line(self):
        lines = [self.a, dict(self.b, kind="画外对白", lip_sync=False, at=[4, 7])]
        result = self.verify(dict(self.clip, speech=lines), False)
        self.assertIn("speech 1", result["errors"][0])
        self.assertIn("kind", result["errors"][0])

    def test_offscreen_voices_cannot_move_visible_lips(self):
        for kind in ["画外对白", "旁白", "内心独白"]:
            with self.subTest(kind=kind):
                line = dict(self.a, kind=kind, lip_sync=True)
                self.verify(dict(self.clip, speech=[line]), False)
                line["lip_sync"] = False
                self.verify(dict(self.clip, speech=[line]))

    def test_cue_types(self):
        for extra in [dict(kind="同期采访"), dict(lip_sync=False),
                      dict(kind="旁白", lip_sync=1), dict(kind="字幕", lip_sync=False)]:
            with self.subTest(extra=extra):
                self.verify(dict(self.clip, speech=[dict(self.a, **extra)]), False)

    def test_interview_over_cutaway(self):
        line = dict(self.a, kind="同期采访", lip_sync=False)
        self.verify(dict(self.clip, speech=[line]))

    def test_change_of_voice_kind_does_not_change_speaker(self):
        a = dict(self.a, kind="画内对白", lip_sync=True, overlap=True)
        b = dict(self.b, who=a["who"], kind="画外对白", lip_sync=False, overlap=True)
        self.verify(dict(self.clip, speech=[a, b]), False)

    def cut(self):
        return dict(duration=10, picture=[[0, 5], [5, 10]], continuity=[
            {"in": {"杯": "桌上", "门": "开"}, "out": {"杯": "左手", "门": "开"}},
            {"in": {"杯": "左手", "门": "开"}, "out": {"杯": "桌上", "门": "开"}},
        ])

    def test_cup_changes_hands_at_cut(self):
        data = self.cut()
        self.verify(data)
        data["continuity"][1]["in"]["杯"] = "右手"
        result = self.verify(data, False)
        self.assertIn("杯", result["errors"][0])
        self.assertIn("右手", result["errors"][0])

    def test_bridge_is_scoped_to_the_named_change(self):
        data = self.cut()
        second = data["continuity"][1]
        second["in"]["门"] = "关"
        second["bridge"] = {"门": "关门声跨切点"}
        self.verify(data)
        second["in"]["杯"] = "右手"
        self.verify(data, False)

    def test_invalid_or_stale_bridge(self):
        for i, bridge in [(1, {"门": " "}), (0, {"门": "切换"}), (1, {"门": "未变"}),
                          (1, {"人物": "时间跳跃"}), (1, True)]:
            with self.subTest(i=i, bridge=bridge):
                data = self.cut()
                data["continuity"][i]["bridge"] = bridge
                self.verify(data, False)

    def test_do_not_silently_drop_tracked_state(self):
        data = self.cut()
        second = data["continuity"][1]
        del second["in"]["杯"]
        self.verify(data, False)
        del second["out"]["杯"]
        self.verify(data, False)

    def test_incomplete_state_track(self):
        for rows in ([], None, [{"in": {}, "out": {}}], [{"in": {"门": "开"}}],
                     [{"in": {"门": "开"}, "out": {"门": ""}}]):
            with self.subTest(rows=rows):
                self.verify(dict(self.clip, continuity=rows), False)

    def test_duplicate_keys_cannot_erase_lines_or_windows(self):
        cases = [
            '{"duration":5,"picture":[[0,5]],"speech":[{}],"speech":[]}',
            '{"duration":5,"picture":[[0,5]],"speech":[{"who":"甲","text":"你好",'
            '"rate":2,"at":[1,1.5],"at":[1,4]}]}',
        ]
        for raw in cases:
            with self.subTest(raw=raw):
                proc = subprocess.run([sys.executable, str(CHECKER)],
                                      input=raw.encode("utf-8"), capture_output=True)
                self.assertEqual(proc.returncode, 1)
                self.assertIn("重复", json.loads(proc.stdout)["errors"][0])

    def test_chinese_year_zero(self):
        line = dict(self.a, text="二〇二六年", rate=2.5)
        report = self.verify(dict(self.clip, speech=[line]))
        self.assertEqual(report["lines"][0]["need_s"], 2)

    def test_empty_track_and_backwards_segments(self):
        self.verify(dict(duration=1e-7, picture=[]), False)
        self.verify(dict(duration=1, picture=[[0, 0.8], [0.7999994, 0.7999995], [0.8, 1]]),
                    False)

    def test_unusual_estimates_call_for_readthrough(self):
        fast = dict(self.a, text="一句非常长的话", rate=70)
        short = dict(self.a, text="一句非常长的话", spoken="一句")
        for row in (fast, short):
            with self.subTest(row=row):
                report = self.verify(dict(self.clip, speech=[row]))
                self.assertIn("试读", report["warnings"][0])

    def test_override_keeps_other_checks(self):
        clip = dict(duration=20, picture=[[0, 8], [8, 20]], units=[[0, 8], [8, 20]])
        self.verify(clip, False)
        custom = dict(clip, unit_limit_s=12)
        self.verify(custom, units=2)
        self.verify(dict(clip, unit_limit_s=0), False)
        self.verify(dict(clip, unit_limit_s=11), False)
        self.verify(dict(custom, speech=[dict(self.a, at=[7, 9])]), False)

    def test_over_limit_requires_explicit_units(self):
        self.verify(dict(duration=30.0000001, picture=[[0, 30.0000001]]), False)
        self.verify(dict(duration=31, picture=[[0, 31]], unit_limit_s=32), units=1)


if __name__ == "__main__":
    unittest.main()
