"""Check the published examples and the skill as a portable, linked package."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "csd-director"


GUIDE_DIRS = ("docs", "examples", "experiments", "prompt", "skills", "templates", "workflows", "tests")


def markdown_files():
    yield from ROOT.glob("*.md")
    for directory in GUIDE_DIRS:
        yield from (ROOT / directory).rglob("*.md")


def destinations(path):
    for raw in re.findall(r"\]\(([^()\s]+)\)", path.read_text(encoding="utf-8")):
        target = urlsplit(raw)
        if not target.scheme and not target.netloc:
            file = (path.parent / unquote(target.path)).resolve() if target.path else path
            yield file, unquote(target.fragment)


def links(path):
    for file, _ in destinations(path):
        yield file


def invoke(script, raw=None, cwd=ROOT, args=()):
    return subprocess.run(
        [sys.executable, str(script), *args], cwd=cwd, input=raw,
        capture_output=True, check=True,
    ).stdout.decode("utf-8")


class RepositoryTests(unittest.TestCase):
    def test_all_local_markdown_links_resolve(self):
        for path in markdown_files():
            for target, fragment in destinations(path):
                with self.subTest(source=path.relative_to(ROOT), link=target, heading=fragment):
                    target.relative_to(ROOT)
                    self.assertTrue(target.exists())
                    if fragment and target.suffix == ".md":
                        # Our anchors point to simple, unique, plain-text headings.
                        headings = re.findall(r"^#{1,6} (.+)$", target.read_text(encoding="utf-8"), re.M)
                        slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                        self.assertIn(fragment, slugs)

    def test_published_guides_are_reachable_from_readme(self):
        pending = [ROOT / "README.md"]
        seen = set()
        while pending:
            path = pending.pop()
            if path in seen or path.suffix != ".md":
                continue
            path.relative_to(ROOT)
            seen.add(path)
            pending.extend(links(path))
        expected = {path for path in markdown_files() if path.parent != ROOT}
        self.assertFalse(expected - seen, expected - seen)

    def test_paired_pilot_wording_lengths_and_timeline(self):
        record = (ROOT / "experiments/dumplings.md").read_text(encoding="utf-8")
        drafts = re.findall(r"^## 《[^\n]+\n\n(.*?)\n\n(?=## )", record, re.M | re.S)
        lengths = re.search(r"^\| 匿名正文字数[^|]+\| (\d+) \| (\d+) \|", record, re.M)
        self.assertEqual(len(drafts), 2)
        self.assertEqual([len(draft) for draft in drafts], list(map(int, lengths.groups())))
        for draft in drafts:
            spans = re.findall(r"^(\d+)–(\d+) 秒", draft, re.M)
            data = dict(duration=25, picture=[[int(a), int(b)] for a, b in spans])
            output = invoke(SKILL / "scripts/check_timing.py", json.dumps(data).encode())
            self.assertTrue(json.loads(output)["ok"])

    def test_quick_start_reveals_only_first_event(self):
        script = SKILL / "scripts/prepare_viewing.py"
        path = ROOT / "examples/viewing.json"
        full = invoke(script, args=[str(path)])
        opening = invoke(script, args=[str(path), "--through", "1"])
        self.assertEqual(opening, full.split("\n\n")[0] + "\n")
        self.assertNotEqual(opening, full)

    def test_review_errors_are_utf8_even_with_legacy_pipe_encoding(self):
        with tempfile.TemporaryDirectory() as folder:
            draft = Path(folder) / "draft.txt"
            draft.write_text("同一份稿", encoding="utf-8")
            cases = [
                (["prepare_viewing.py"], "无法准备观看材料"),
                (["pair.py", "prepare", str(draft), str(draft), str(Path(folder) / "round")],
                 "两份稿件相同"),
            ]
            for args, diagnostic in cases:
                with self.subTest(script=args[0]):
                    proc = subprocess.run(
                        [sys.executable, *args], cwd=SKILL / "scripts", input=b"{}",
                        capture_output=True, env=dict(os.environ, PYTHONIOENCODING="gbk"),
                    )
                    self.assertNotEqual(proc.returncode, 0)
                    self.assertEqual(proc.stdout, b"")
                    self.assertIn(diagnostic, proc.stderr.decode("utf-8"))

    def test_every_skill_guide_and_script_is_reachable_without_the_repo(self):
        pending = [SKILL / "SKILL.md"]
        seen = set()
        while pending:
            path = pending.pop()
            if path in seen:
                continue
            path.relative_to(SKILL)
            self.assertTrue(path.is_file(), path)
            seen.add(path)
            if path.suffix == ".md":
                pending.extend(links(path))
        expected = set((SKILL / "references").rglob("*.md")) | set((SKILL / "scripts").rglob("*.py"))
        self.assertFalse(expected - seen, expected - seen)

    def test_skill_name_and_invocation_agree(self):
        header = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
        fields = dict(row.split(": ", 1) for row in header.splitlines() if row.strip())
        self.assertEqual(fields["name"], SKILL.name)
        self.assertTrue(fields["description"].strip())
        interface = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        default = next(line for line in interface.splitlines() if "default_prompt:" in line)
        self.assertIn("$" + fields["name"], default)

    def test_current_version_has_a_changelog_entry(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        history = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        version = re.search(r"\[(v[0-9][^\]]*)\]\(CHANGELOG\.md\)", readme)[1]
        self.assertEqual(re.search(r"^## (v\S+)", history, re.M)[1], version)

    def test_readme_files_and_isolated_skill_stdin_agree(self):
        cases = {"check_timing.py": "survey.json", "prepare_viewing.py": "viewing.json"}
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / SKILL.name
            shutil.copytree(SKILL, copy, ignore=shutil.ignore_patterns("__pycache__"))
            for script, sample in cases.items():
                with self.subTest(script=script):
                    path = Path("examples") / sample
                    entry = Path("scripts") / script
                    output = invoke(SKILL.relative_to(ROOT) / entry, args=[str(path)])
                    raw = (ROOT / path).read_bytes()
                    self.assertEqual(output, invoke(entry, raw, copy))
                    if script == "check_timing.py":
                        self.assertTrue(json.loads(output)["ok"])
                    else:
                        for term in json.loads(raw)["withhold"]:
                            self.assertNotIn(term, output)

    def test_replay_archived_timelines_and_viewing_packets(self):
        record = (ROOT / "experiments" / "first-pass.md").read_text(encoding="utf-8")
        prompts = re.findall(r"\x60{3}text\n(.*?)\n\x60{3}", record, re.S)
        packets = re.findall(r"\x60{3}json\n(.*?)\n\x60{3}", record, re.S)
        lengths = re.findall(r"^\| [^|]+ \| (\d+) \|", record, re.M)
        self.assertEqual(len(prompts), 3)
        self.assertEqual(len(packets), len(prompts))
        self.assertEqual([len(prompt) for prompt in prompts], list(map(int, lengths)))
        for prompt, raw in zip(prompts, packets):
            spans = re.findall(r"^(\d+)[—–](\d+)秒", prompt, re.M)
            self.assertEqual(len(spans), 6)
            picture = [[int(a), int(b)] for a, b in spans]
            data = dict(duration=30, picture=picture, quiet=[[0, 30]])
            result = invoke(SKILL / "scripts/check_timing.py", json.dumps(data).encode())
            self.assertEqual(json.loads(result)["units"], 1)
            visible = invoke(SKILL / "scripts/prepare_viewing.py", raw.encode())
            packet = json.loads(raw)
            for event in packet["events"]:
                for observation in event.values():
                    self.assertIn(observation, visible)
            for term in packet["withhold"]:
                self.assertNotIn(term, visible)
