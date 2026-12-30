import json
from pathlib import Path
import re
import subprocess
import sys
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "csd-director"


class ViewingTests(unittest.TestCase):
    def render(self, data, ok=True, through=None):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        args = [] if through is None else ["--through", str(through)]
        proc = subprocess.run([sys.executable, "scripts/prepare_viewing.py", *args],
                              cwd=SKILL, input=raw, capture_output=True)
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stderr or proc.stdout)
        if ok:
            self.assertEqual(proc.stderr, b"")
            return proc.stdout.decode("utf-8")
        self.assertEqual(proc.stdout, b"")
        self.assertNotIn(b"Traceback", proc.stderr)
        return proc.stderr.decode("utf-8")

    def test_only_chronological_picture_and_sound_are_visible(self):
        material = {"withhold": ["试验组", "模型乙", "导演的想法"],
                    "events": [{"sound": "门响。"}, {"sound": "请进。", "picture": "他站起来。"},
                               {"picture": "门外没人。"}]}
        self.assertEqual(self.render(material),
                         "声音　门响。\n\n画面　他站起来。\n声音　请进。\n\n画面　门外没人。\n")

    def test_no_partial_output_on_late_leak(self):
        for text in ("v2", "Ｖ２", "V 2", "我希望观众看懂赌局"):
            with self.subTest(text=text):
                material = {"withhold": ["V2", "赌局"], "events": [{"picture": "开门。"}, {"sound": text}]}
                error = self.render(material, False)
                self.assertNotIn(text, error)

    def test_block_metadata_bad_values_and_duplicate_keys(self):
        for material in ({"events": []}, {"events": [{"picture": "门", "intent": "暗示"}]},
                         {"events": [{"sound": "声响"}], "model": "甲"},
                         {"events": [{}]}, {"events": [{"sound": "  "}]},
                         {"events": [{"picture": 1}]}, {"events": [{"sound": "好"}], "withhold": "x"},
                         br'{"events":[{"sound":"a","sound":"b"}]}',
                         br'{"events":[{"sound":"\ud800"}]}', b"\xff", b"{"):
            with self.subTest(material=material):
                self.render(material, False)

    def test_guide_example(self):
        guide = (SKILL / "references" / "review.md").read_text(encoding="utf-8")
        sample = json.loads(re.search(r"\x60{3}json\n(.*?)\x60{3}", guide, re.S)[1])
        packet = self.render(sample)
        for term in sample["withhold"]:
            self.assertNotIn(term, packet)
        for event in sample["events"]:
            for value in event.values():
                self.assertIn(value, packet)

    def test_prefix_reveals_only_the_requested_events(self):
        beats = {"events": [{"picture": "地面有水。"}, {"sound": "楼上传来水声。"}]}
        self.assertEqual(self.render(beats, through=1), "画面　地面有水。\n")
        self.assertEqual(self.render(beats, through=2), self.render(beats))
        for count in (-1, 0, 3):
            self.render(beats, False, through=count)

    def test_prefix_does_not_bypass_packet_validation(self):
        beats = {"events": [{"picture": "开门。"}, {"sound": "样稿乙"}], "withhold": ["样稿乙"]}
        self.render(beats, False, through=1)
        beats["events"][1]["sound"] = "\ud800"
        self.render(beats, False, through=1)
