"""Run from the repository root with python -m unittest discover -s tests."""
import json
from pathlib import Path
import random
import re
import runpy
import subprocess
import sys
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "csd-director"
CHECKER = SKILL / "scripts" / "check_timing.py"


class TimingCommand(unittest.TestCase):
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


class TimingTests(TimingCommand):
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

    def test_quiet_capacity_against_a_discrete_clock(self):
        # Independent oracle in integer tenths, including overlaps and empty lists.
        check = runpy.run_path(str(CHECKER))["check"]
        rng = random.Random(3)
        for _ in range(2000):
            end = rng.randint(1, 300)
            spans = [sorted(rng.sample(range(end + 1), 2)) for _ in range(rng.randrange(8))]
            free = set(range(end))
            for a, b in spans:
                free.difference_update(range(a, b))
            data = dict(duration=end / 10, picture=[[0, end / 10]],
                        quiet=[[a / 10, b / 10] for a, b in spans])
            report = check(data)
            self.assertEqual(report["speech_capacity_s"], len(free) / 10, data)
            self.assertEqual(report["unreserved_s"], len(free) / 10, data)

    def test_adjacent_voice_windows_and_narrow_real_overlaps(self):
        line = dict(self.b, at=[3, 5])
        self.verify(dict(self.clip, speech=[self.a, line], quiet=[[5, 30]]), unreserved_s=0)
        self.verify(dict(self.clip, speech=[self.a, dict(line, at=[2.9999995, 5])]), False)
        self.verify(dict(self.clip, speech=[self.a], quiet=[[2.9999995, 30]]), False)
        self.verify(dict(self.clip, speech=[dict(self.a, overlap=True), self.b]), False)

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


class ProductionTests(TimingCommand):
    def setUp(self):
        super().setUp()
        self.long = dict(duration=42, picture=[[0, 8], [8, 20], [20, 42]],
                         units=[[0, 20], [20, 42]])
        self.first = {"start": {"杯": "桌上"}, "end": {"杯": "左手"}}
        self.second = {"start": {"杯": "左手"}, "end": {"杯": "右手"}}
        self.ref = {"id": "首帧", "locked": ["杯型"], "open": ["光线"]}
        self.scope = {"confirmed": {"杯型": "方", "光线": "冷", "原话": "等等。"},
                      "editable": ["光线"], "references": [self.ref],
                      "proposed": {"杯型": "方", "光线": "暖", "原话": "等等。"}}

    def test_voice_kind_is_distinct_from_speaker_and_measurement(self):
        for kind in ("onscreen", "offscreen", "narration", "inner", "interview"):
            with self.subTest(kind=kind):
                line = self.verify(dict(self.clip, speech=[dict(self.a, kind=kind)]))["lines"][0]
                self.assertEqual((line["who"], line["kind"], line["source"]), ("甲", kind, "估算"))
        legacy = self.verify(dict(self.clip, speech=[self.a]))
        self.assertNotIn("kind", legacy["lines"][0])

    def test_invalid_voice_kind(self):
        for kind in (None, [], "mute", "music"):
            with self.subTest(kind=kind):
                self.verify(dict(self.clip, speech=[dict(self.a, kind=kind)]), False)

    def test_changing_voice_kind_cannot_hide_an_overlap(self):
        rows = [dict(self.a, overlap=True, kind="onscreen"),
                dict(self.b, overlap=True, kind="inner", who="甲")]
        self.assertIn("人声冲突", self.verify(dict(self.clip, speech=rows), False)["errors"][0])

    def test_quoted_refrain_warns_without_blocking(self):
        rows = [self.a, dict(self.a, at=[10, 13], kind="offscreen")]
        self.assertEqual(len(self.verify(dict(self.clip, speech=rows))["warnings"]), 1)
        self.verify(dict(self.clip, speech=[self.a, dict(self.b, at=[3, 5])]), warnings=[])

    def test_continuity_follows_units_not_cuts(self):
        self.verify(dict(self.long, continuity=[self.first, self.second]), units=2)
        self.verify(dict(self.long, continuity=[self.first]), False)
        self.verify(dict(self.clip, continuity=[self.first]), units=1)

    def test_documented_continuity_example_and_mutations(self):
        guide = (SKILL / "references" / "continuity.md").read_text(encoding="utf-8")
        data = json.loads(re.search(r"\x60{3}json\n(.*?)\x60{3}", guide, re.S)[1])
        self.verify(data, units=2)
        data["continuity"][1]["start"]["杯"] = "桌上"
        self.assertIn("杯", self.verify(data, False)["errors"][0])
        data["continuity"][1]["bridge"] = {"杯": "次日切入"}
        self.verify(data, units=2)
        data["scope"]["proposed"]["结尾"] = "放下杯子"
        self.assertIn("结尾", self.verify(data, False)["errors"][0])

    def test_survey_example_matches_the_prompt(self):
        sample = SKILL.parents[1] / "examples" / "survey.json"
        data = json.loads(sample.read_text(encoding="utf-8"))
        text = (SKILL / "references" / "examples.md").read_text(encoding="utf-8")
        prompt = re.search(r"\x60{3}text\n(.*?)\x60{3}", text, re.S)[1]
        self.assertEqual([row["text"] for row in data["speech"]], re.findall("「(.*?)」", prompt))
        result = self.verify(data, speech_capacity_s=16, unreserved_s=6.5, units=1)
        self.assertEqual(len(result["warnings"]), 1)

    def test_only_explained_state_changes_may_cross_boundaries(self):
        change = dict(self.second, start={"杯": "桌上"})
        self.verify(dict(self.long, continuity=[self.first, change]), False)
        self.verify(dict(self.long, continuity=[self.first, dict(change, bridge={"杯": "次日切入"})]))
        for bridge in ({"杯": ""}, {"手": "跳切"}, {"杯": "跳切", "手": "多余"}):
            with self.subTest(bridge=bridge):
                self.verify(dict(self.long, continuity=[self.first, dict(change, bridge=bridge)]), False)

    def test_missing_state_and_untracked_changes(self):
        for broken in ({"start": {}}, {"end": {"手": ""}}, {"start": {"门": "开"}},
                       {"start": {"杯": "左手", "门": "开"}}, {"unknown": 1}):
            with self.subTest(broken=broken):
                self.verify(dict(self.long, continuity=[self.first, dict(self.second, **broken)]), False)
        self.verify(dict(self.clip, continuity=[dict(self.first, bridge={"杯": "跳切"})]), False)

    def test_local_edit_and_reference_lock(self):
        self.verify(dict(self.clip, scope=self.scope))
        bad = dict(self.scope, editable=["光线", "杯型"])
        self.verify(dict(self.clip, scope=bad), False)
        self.verify(dict(self.clip, scope=dict(self.scope, editable=[])), False)

    def test_unapproved_additions_deletions_and_changes(self):
        for new in ({"杯型": "方", "光线": "暖"},
                    dict(self.scope["proposed"], 原话="快走。"),
                    dict(self.scope["proposed"], 结局="醒来")):
            with self.subTest(new=new):
                self.verify(dict(self.clip, scope=dict(self.scope, proposed=new)), False)
        self.verify(dict(self.clip, scope={"confirmed": {"结尾": "暗场"},
                                          "editable": ["结尾", "开头"],
                                          "proposed": {"开头": "亮场"}}))

    def test_contradictory_and_malformed_references(self):
        for refs in ([self.ref, self.ref], [dict(self.ref, open=["杯型"])],
                     [dict(self.ref, locked=["未记录"])], [dict(self.ref, locked=["杯型", "杯型"])],
                     [dict(self.ref, open="光线")], [dict(self.ref, open=[" 光线"])],
                     [dict(self.ref, lock=["光线"])], [None]):
            with self.subTest(refs=refs):
                self.verify(dict(self.clip, scope=dict(self.scope, references=refs)), False)

    def test_optional_structures_cannot_be_empty_placeholders(self):
        for extra in ({"scope": None}, {"scope": {}}, {"continuity": None},
                      {"continuity": []}, {"scope": dict(self.scope, confirmed={"": "方"})},
                      {"scope": dict(self.scope, editable=["光线", "光线"])},
                      {"scope": dict(self.scope, suggested="越权")}):
            with self.subTest(extra=extra):
                self.verify(dict(self.clip, **extra), False)

    def test_picture_continuity_inside_one_request(self):
        guide = (SKILL / "references" / "continuity.md").read_text(encoding="utf-8")
        sample = json.loads(re.findall(r"\x60{3}json\n(.*?)\x60{3}", guide, re.S)[1])
        result = self.verify(sample, units=1, warnings=[])
        self.assertIs(result["lines"][1]["lip_sync"], False)
        sample["continuity"][1]["start"]["信"] = "右手"
        result = self.verify(sample, False)
        self.assertIn("信", result["errors"][0])
        sample["continuity"][1]["bridge"] = {"信": "左手被碰，切点听见信封换手的纸响"}
        self.verify(sample, units=1)

    def test_continuity_mode_needs_the_right_track(self):
        self.verify(dict(self.clip, continuity_by="picture"), False)
        for mode in ("picutre", [], None):
            with self.subTest(mode=mode):
                self.verify(dict(self.clip, continuity_by=mode, continuity=[self.first]), False)
        self.verify(dict(self.long, continuity_by="units", continuity=[self.first, self.second]))
        self.verify(dict(self.long, continuity_by="picture", continuity=[self.first, self.second]), False)

    def test_only_visible_speakers_can_drive_mouth_motion(self):
        for kind in ("offscreen", "narration", "inner"):
            with self.subTest(kind=kind):
                row = dict(self.a, kind=kind, lip_sync=True)
                self.assertIn("口型", self.verify(dict(self.clip, speech=[row]), False)["errors"][0])
                self.verify(dict(self.clip, speech=[dict(row, lip_sync=False)]))
        for kind in ("onscreen", "interview"):
            for sync in (True, False):
                self.verify(dict(self.clip, speech=[dict(self.a, kind=kind, lip_sync=sync)]))
        for row in (dict(self.a, lip_sync=False), dict(self.a, kind="inner", lip_sync=0)):
            self.verify(dict(self.clip, speech=[row]), False)

    def test_spoken_year_with_ideographic_zero(self):
        row = dict(self.a, text="2026年", spoken="二〇二六年", rate=2.5)
        result = self.verify(dict(self.clip, speech=[row]), warnings=[])
        self.assertEqual(result["lines"][0]["need_s"], 2)

    def test_estimate_warnings_do_not_change_timing_verdict(self):
        fast = dict(self.a, text="一句非常长的话", rate=70)
        short = dict(self.a, text="一句非常长的话", spoken="一句")
        for row in (fast, short):
            with self.subTest(row=row):
                report = self.verify(dict(self.clip, speech=[row]))
                self.assertIn("试读", report["warnings"][0])
        self.verify(dict(self.clip, speech=[dict(self.a, rate=5)]), warnings=[])
        self.verify(dict(self.clip, speech=[dict(fast, at=[0, 0.05])]), False)

    def test_explicit_limit_preserves_other_checks(self):
        clip = dict(duration=20, picture=[[0, 8], [8, 20]], units=[[0, 8], [8, 20]])
        self.verify(clip, False)
        custom = dict(clip, unit_limit_s=12)
        self.verify(custom, units=2)
        for limit in (0, True, "12", 11, float("nan")):
            with self.subTest(limit=limit):
                self.verify(dict(clip, unit_limit_s=limit), False)
        self.verify(dict(custom, speech=[dict(self.a, at=[7, 9])]), False)
        self.verify(dict(duration=31, picture=[[0, 31]], unit_limit_s=32), units=1)


if __name__ == "__main__":
    unittest.main()
