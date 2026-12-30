"""Print only the ordered picture and sound notes of a viewing packet."""
import argparse
import json
from pathlib import Path
import sys
from unicodedata import normalize


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("字段名重复")
    return obj


def folded(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("需要非空文本")
    text.encode("utf-8")  # Validate even the events hidden by --through.
    return "".join(normalize("NFKC", text).casefold().split())


def packet(data, through=None):
    if not isinstance(data, dict) or data.keys() - {"events", "withhold"}:
        raise ValueError("只接受 events 与可选的 withhold")
    events, terms = data.get("events"), data.get("withhold", [])
    if not isinstance(events, list) or not events or not isinstance(terms, list):
        raise ValueError("events 须为非空列表，withhold 须为列表")
    if through is not None and not 1 <= through <= len(events):
        raise ValueError("--through 必须在 1 和事件总数之间")
    withheld = [folded(term) for term in terms]
    labels = {"picture": "画面", "sound": "声音"}
    parts = []
    for index, event in enumerate(events, 1):
        if not isinstance(event, dict) or not event or event.keys() - labels.keys():
            raise ValueError(f"第 {index} 段只能记录画面或声音")
        lines = []
        for key, label in labels.items():
            if key in event:
                value = event[key]
                text = folded(value)
                if any(term in text for term in withheld):
                    raise ValueError(f"第 {index} 段含待遮蔽词，请复核是否实际可见或可闻")
                lines.append(f"{label}　{value.strip()}")
        parts.append("\n".join(lines))
    return "\n\n".join(parts[:through]) + "\n"


def main():
    # Keep captured diagnostics readable with the same UTF-8 decoder as stdout.
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", help="UTF-8 JSON file (defaults to stdin)")
    parser.add_argument("--through", type=int, help="Last event to include, starting at 1")
    args = parser.parse_args()
    path = args.path
    try:
        raw = Path(path).read_bytes() if path else sys.stdin.buffer.read()
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
        # Build and encode the entire packet before exposing even its first line.
        output = packet(data, args.through).encode("utf-8")
    except (OSError, ValueError, OverflowError, RecursionError) as exc:
        print(f"无法准备观看材料。{exc}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
