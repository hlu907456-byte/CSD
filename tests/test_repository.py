"""Check the published examples and the skill as a portable, linked package."""
import json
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


def links(path):
    for raw in re.findall(r"\]\(([^()\s]+)\)", path.read_text(encoding="utf-8")):
        target = urlsplit(raw)
        if not target.scheme and target.path:
            yield (path.parent / unquote(target.path)).resolve()


def invoke(script, raw=None, cwd=ROOT, args=()):
    return subprocess.run(
        [sys.executable, str(script), *args], cwd=cwd, input=raw,
        capture_output=True, check=True,
    ).stdout.decode("utf-8")


class RepositoryTests(unittest.TestCase):
    def test_all_local_markdown_links_resolve(self):
        docs = list(ROOT.glob("*.md"))
        for directory in ("docs", "examples", "experiments", "skills", "templates", "workflows", "tests"):
            docs.extend((ROOT / directory).rglob("*.md"))
        for path in docs:
            for target in links(path):
                with self.subTest(source=path.relative_to(ROOT), link=target):
                    target.relative_to(ROOT)
                    self.assertTrue(target.exists())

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
