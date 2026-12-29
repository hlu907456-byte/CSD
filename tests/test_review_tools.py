"""Exercise the reader handoff and paired review CLIs without a model or network."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "csd-director"


class ReviewTools(unittest.TestCase):
    def command(self, script, *args, data=None, ok=True):
        proc = subprocess.run(
            [sys.executable, str(SKILL / "scripts" / script), *args],
            input=json.dumps(data, ensure_ascii=False).encode("utf-8"),
            capture_output=True,
        )
        if ok:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn(b"Traceback", proc.stderr)
            self.assertFalse(proc.stdout)
        return proc.stdout.decode("utf-8").strip()

    def test_reader_does_not_get_labels_or_intent(self):
        data = {"goal": "答案", "title": "主题", "beats": [
            {"see": "盒子合上。", "note": "误导", "hear": "咔嗒。"},
            {"hear": "「再见。」", "version": "新版"},
        ]}
        view = self.command("reader_view.py", data=data)
        self.assertEqual(view, "画面｜盒子合上。\n声音｜咔嗒。\n\n声音｜「再见。」")

    def test_timed_reveal(self):
        doc = (SKILL / "references" / "review.md").read_text(encoding="utf-8")
        sample = json.loads(re.search(r"\x60{3}json\n(.*?)\x60{3}", doc, re.S)[1])
        early = self.command("reader_view.py", "--through", "1", data=sample)
        full = self.command("reader_view.py", data=sample)
        self.assertTrue(full.startswith(early))
        self.assertNotIn("婴儿车", early)
        self.assertIn("婴儿车", full)
        self.assertNotIn("作者", full)
        self.assertNotIn(sample["goal"], full)

    def test_reject_nonpublic_or_malformed_beats(self):
        for beats in [[], [{"note": "剧透"}], [{"hear": "  "}], [{"see": {"goal": "答案"}}],
                      [{"see": "画面"}, None]]:
            with self.subTest(beats=beats):
                self.command("reader_view.py", data={"beats": beats}, ok=False)

    def test_reject_invalid_prefix(self):
        for n in ("0", "-1", "2"):
            with self.subTest(n=n):
                self.command("reader_view.py", "--through", n,
                             data={"beats": [{"see": "纸"}]}, ok=False)

    def inputs(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        old, new, folder = base / "作者甲.txt", base / "作者乙.txt", base / "run"
        old.write_text("他转身。", encoding="utf-8-sig")
        new.write_text("他伸出手。", encoding="utf-8")
        return old, new, folder

    def test_anonymous_balanced_views_and_decoding(self):
        old, new, folder = self.inputs()
        self.command("pair.py", "prepare", old, new, folder)
        one = (folder / "one.txt").read_text(encoding="utf-8")
        two = (folder / "two.txt").read_text(encoding="utf-8")
        texts = {"baseline": "他转身。", "candidate": "他伸出手。"}
        first = "baseline" if one.startswith("【A】\n他转身。") else "candidate"
        other = next(r for r in texts if r != first)
        self.assertEqual(one, f"【A】\n{texts[first]}\n\n【B】\n{texts[other]}\n")
        self.assertEqual(two, f"【A】\n{texts[other]}\n\n【B】\n{texts[first]}\n")
        self.assertEqual(self.command("pair.py", "decide", folder, "A", "B"), first)
        self.assertEqual(self.command("pair.py", "decide", folder, "B", "A"), other)

    def test_position_effect_tie_and_missing_vote(self):
        old, new, folder = self.inputs()
        self.command("pair.py", "prepare", old, new, folder)
        for a, b, expected in [("A", "A", "tie"), ("B", "B", "tie"), ("tie", "B", "tie"),
                               ("A", "skip", "inconclusive"), ("skip", "tie", "inconclusive")]:
            with self.subTest(votes=(a, b)):
                self.assertEqual(self.command("pair.py", "decide", folder, a, b), expected)
        self.command("pair.py", "decide", folder, "A", "C", ok=False)

    def test_reject_empty_identical_or_reused_pair(self):
        old, new, folder = self.inputs()
        self.command("pair.py", "prepare", old, old, folder, ok=False)
        self.assertFalse(folder.exists())
        self.command("pair.py", "prepare", old, new, folder)
        mapping = (folder / "key.json").read_bytes()
        self.command("pair.py", "prepare", new, old, folder, ok=False)
        self.assertEqual((folder / "key.json").read_bytes(), mapping)
        new.write_text(" ", encoding="utf-8")
        self.command("pair.py", "prepare", old, new, folder.parent / "blank", ok=False)

    def test_invalid_mapping(self):
        _, _, folder = self.inputs()
        folder.mkdir()
        (folder / "key.json").write_text("{}", encoding="utf-8")
        self.command("pair.py", "decide", folder, "A", "B", ok=False)

    def test_replaced_or_missing_draft_invalidates_result(self):
        old, new, folder = self.inputs()
        self.command("pair.py", "prepare", old, new, folder)
        (folder / "two.txt").write_text("不同内容", encoding="utf-8")
        self.command("pair.py", "decide", folder, "A", "B", ok=False)

    def test_ambiguous_reader_input_does_not_leak(self):
        proc = subprocess.run([sys.executable, str(SKILL / "scripts" / "reader_view.py")],
                              input=b'{"beats":[{"see":"shot","see":"spoiler"}]}',
                              capture_output=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertFalse(proc.stdout)


if __name__ == "__main__":
    unittest.main()
