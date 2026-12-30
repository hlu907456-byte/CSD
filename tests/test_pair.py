"""Check the two anonymized orders and the private mapping without any model calls."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "csd-director"


class PairTests(unittest.TestCase):
    def command(self, *args, ok=True):
        proc = subprocess.run(
            [sys.executable, str(SKILL / "scripts" / "pair.py"), *args],
            capture_output=True,
        )
        if ok:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn(b"Traceback", proc.stderr)
            self.assertFalse(proc.stdout)
        return proc.stdout.decode("utf-8").strip()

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
        self.command("prepare", old, new, folder)
        one = (folder / "one.txt").read_text(encoding="utf-8")
        two = (folder / "two.txt").read_text(encoding="utf-8")
        texts = {"baseline": "他转身。", "candidate": "他伸出手。"}
        first = "baseline" if one.startswith("【A】\n他转身。") else "candidate"
        other = next(r for r in texts if r != first)
        self.assertEqual(one, f"【A】\n{texts[first]}\n\n【B】\n{texts[other]}\n")
        self.assertEqual(two, f"【A】\n{texts[other]}\n\n【B】\n{texts[first]}\n")
        self.assertEqual(self.command("decide", folder, "A", "B"), first)
        self.assertEqual(self.command("decide", folder, "B", "A"), other)

    def test_position_effect_tie_and_missing_vote(self):
        old, new, folder = self.inputs()
        self.command("prepare", old, new, folder)
        for a, b, expected in [("A", "A", "tie"), ("B", "B", "tie"), ("tie", "B", "tie"),
                               ("A", "skip", "inconclusive"), ("skip", "tie", "inconclusive")]:
            with self.subTest(votes=(a, b)):
                self.assertEqual(self.command("decide", folder, a, b), expected)
        self.command("decide", folder, "A", "C", ok=False)

    def test_reject_empty_identical_or_reused_pair(self):
        old, new, folder = self.inputs()
        self.command("prepare", old, old, folder, ok=False)
        self.assertFalse(folder.exists())
        self.command("prepare", old, new, folder)
        mapping = (folder / "key.json").read_bytes()
        self.command("prepare", new, old, folder, ok=False)
        self.assertEqual((folder / "key.json").read_bytes(), mapping)
        new.write_text(" ", encoding="utf-8")
        self.command("prepare", old, new, folder.parent / "blank", ok=False)

    def test_invalid_mapping(self):
        _, _, folder = self.inputs()
        folder.mkdir()
        (folder / "key.json").write_text("{}", encoding="utf-8")
        self.command("decide", folder, "A", "B", ok=False)

    def test_replaced_draft_invalidates_result(self):
        old, new, folder = self.inputs()
        self.command("prepare", old, new, folder)
        (folder / "two.txt").write_text("不同内容", encoding="utf-8")
        self.command("decide", folder, "A", "B", ok=False)
