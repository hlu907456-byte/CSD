"""Export only the sights and sounds available up to a chosen story beat."""
import argparse
import json
from pathlib import Path
import sys


def render(data, through=None):
    beats = data.get("beats") if isinstance(data, dict) else None
    if not isinstance(beats, list) or not beats:
        raise ValueError("需要非空的 beats 数组")
    if through is not None and not 1 <= through <= len(beats):
        raise ValueError("--through 应在 1 到总段数之间")
    parts = []
    for i, beat in enumerate(beats[:through], 1):
        if not isinstance(beat, dict):
            raise ValueError(f"第 {i} 段需要对象")
        lines = []
        for key, label in (("see", "画面"), ("hear", "声音")):
            value = beat.get(key, "")
            if not isinstance(value, str):
                raise ValueError(f"第 {i} 段的 {key} 需要文本")
            if value.strip():
                lines.append(f"{label}｜{value.strip()}")
        if not lines:
            raise ValueError(f"第 {i} 段缺少可见或可听内容")
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", help="UTF-8 JSON file (defaults to stdin)")
    parser.add_argument("--through", type=int, help="Last beat to include, starting at 1")
    args = parser.parse_args()
    try:
        raw = Path(args.path).read_bytes() if args.path else sys.stdin.buffer.read()
        text = render(json.loads(raw.decode("utf-8-sig")), args.through)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    sys.stdout.buffer.write((text + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
