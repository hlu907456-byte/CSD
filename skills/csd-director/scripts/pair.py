"""Make two order-balanced text comparisons. The host keeps the key private."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import sys

ROLES = ("baseline", "candidate")
CHOICES = ("A", "B", "tie", "skip")


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("匿名映射有重复字段")
    return obj


def fingerprints(folder):
    return {name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
            for name in ("one.txt", "two.txt")}


def prepare(old, new, folder):
    texts = {role: path.read_text(encoding="utf-8-sig").strip()
             for role, path in zip(ROLES, (old, new))}
    if not all(texts.values()):
        raise ValueError("两份稿件均需有内容")
    if texts["baseline"] == texts["candidate"]:
        raise ValueError("两份稿件相同，记为平手即可")
    first = random.choice(ROLES)
    second = next(role for role in ROLES if role != first)
    folder.mkdir(mode=0o700)
    for name, a, b in (("one", first, second), ("two", second, first)):
        view = f"【A】\n{texts[a]}\n\n【B】\n{texts[b]}\n"
        (folder / f"{name}.txt").write_text(view, encoding="utf-8")
    key = {"first_A": first, "views": fingerprints(folder),
           "characters": {k: len(v) for k, v in texts.items()}}
    (folder / "key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")


def decide(folder, one, two):
    key = json.loads((folder / "key.json").read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(key, dict) or key.get("first_A") not in ROLES:
        raise ValueError("匿名映射无效")
    if key.get("views") != fingerprints(folder):
        raise ValueError("匿名稿与配对时不一致，请重新配对并评审")
    if "skip" in (one, two):
        return "inconclusive"
    if "tie" in (one, two) or one == two:
        return "tie"
    if one == "A":
        return key["first_A"]
    return next(role for role in ROLES if role != key["first_A"])


def main():
    # Keep captured diagnostics readable with the same UTF-8 decoder as stdout.
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    pack = actions.add_parser("prepare", help="Use a new folder. Do not share key.json.")
    pack.add_argument("baseline", type=Path)
    pack.add_argument("candidate", type=Path)
    pack.add_argument("folder", type=Path)
    resolve = actions.add_parser("decide", help="Map the votes from one.txt and two.txt")
    resolve.add_argument("folder", type=Path)
    resolve.add_argument("one", choices=CHOICES)
    resolve.add_argument("two", choices=CHOICES)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.baseline, args.candidate, args.folder)
        else:
            print(decide(args.folder, args.one, args.two))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
