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
    return "".join(normalize("NFKC", text).casefold().split())


def packet(data):
    if not isinstance(data, dict) or data.keys() - {"events", "withhold"}:
        raise ValueError("只接受 events 与可选的 withhold")
    events, terms = data.get("events"), data.get("withhold", [])
    if not isinstance(events, list) or not events or not isinstance(terms, list):
        raise ValueError("events 须为非空列表，withhold 须为列表")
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
    return "\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", help="UTF-8 JSON file (defaults to stdin)")
    path = parser.parse_args().path
    try:
        raw = Path(path).read_bytes() if path else sys.stdin.buffer.read()
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
        # Build and encode the entire packet before exposing even its first line.
        output = packet(data).encode("utf-8")
    except (OSError, ValueError, OverflowError, RecursionError) as exc:
        print(f"无法准备观看材料。{exc}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
