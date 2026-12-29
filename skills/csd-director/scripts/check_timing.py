"""Validate an editorial timeline from UTF-8 JSON on stdin or a file. No third-party packages."""
import argparse
import json
import math
from pathlib import Path
import re
import sys
import unicodedata

HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U000323af]")


def require(ok, text):
    if not ok:
        raise ValueError(text)


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"JSON 字段重复 {key!r}")
        obj[key] = value
    return obj


def nonempty(value, label):
    require(isinstance(value, str) and value.strip(), f"{label} 需要非空文本")
    value.encode("utf-8")  # JSON escapes can introduce unpaired surrogates.
    return value


def same_time(a, b):
    # Allow floating-point roundoff, never a fixed gap near zero.
    return math.isclose(a, b, rel_tol=1e-14)


def before(a, b):
    return a < b and not same_time(a, b)


def seconds(value):
    # Don't turn a small but real timing shortfall into "0.000s".
    return round(value, 3) or float(f"{value:.6g}")


def number(x, label, positive=False):
    require(type(x) in (int, float) and math.isfinite(x), f"{label} 必须是有限数字")
    require(x > 0 if positive else x >= 0, f"{label} 超出范围")
    return x


def span(pair, total, label):
    require(isinstance(pair, list) and len(pair) == 2, f"{label} 需要 [起秒,止秒]")
    a, b = [number(x, label) for x in pair]
    require(before(a, b) and not before(total, b), f"{label} 时间范围有误 {pair}")
    return a, b


def track(data, key, total, continuous=False):
    rows = data.get(key, [])
    require(isinstance(rows, list), f"{key} 需要区间列表")
    result, last = [], 0
    for i, row in enumerate(rows, 1):
        a, b = span(row, total, f"{key} {i}")
        if continuous:
            require(same_time(a, last), f"{key} {i} 与前一段有空档或重叠，预期从 {last:g}s 开始")
        result.append((a, b))
        last = b
    if continuous:
        require(result and same_time(last, total), f"{key} 应覆盖 0 到 {total:g}s")
    return result


def available(total, rows):
    end = occupied = 0
    for a, b in sorted(rows):
        occupied += max(0, b - max(end, a))
        end = max(end, b)
    return seconds(total - occupied) if before(occupied, total) else 0


def estimate(s, label):
    if "measured" in s:
        require(not any(k in s for k in ("rate", "pause", "spoken")), f"{label} 实测时长已含停顿，请去掉估算字段")
        return number(s["measured"], label, True), "实测"
    line = nonempty(s.get("spoken", s["text"]), f"{label} spoken")
    chars = "".join(c for c in line if not c.isspace() and not unicodedata.category(c).startswith("P"))
    require(chars and all(HAN.fullmatch(c) for c in chars),
            f"{label} 含数字、字母或非汉语，给 spoken 中文读法或用 measured")
    return len(chars) / number(s.get("rate"), f"{label} rate", True) + number(s.get("pause", 0), label), "估算"


def check(data):
    require(isinstance(data, dict), "最外层需要 JSON 对象")
    allowed = {"duration", "picture", "quiet", "speech", "units"}
    require(not (data.keys() - allowed), f"未知字段 {sorted(data.keys() - allowed)}")
    total = number(data.get("duration"), "duration", True)
    track(data, "picture", total, True)
    units = track(data, "units", total, True) if "units" in data else [(0, total)]
    if total <= 30:
        require(len(units) == 1, "30 秒以内默认合为一次生成，允许内部切镜")
    else:
        require(len(units) >= 2 and all(not before(30, b - a) for a, b in units),
                "超过 30 秒请给出按剧情切分的 units，每段不超过 30 秒")
    quiet = track(data, "quiet", total)
    lines = data.get("speech", [])
    require(isinstance(lines, list), "speech 需要列表")
    voices, report, errors = [], [], []
    for i, row in enumerate(lines, 1):
        label = f"speech {i}"
        require(isinstance(row, dict), f"{label} 需要对象")
        fields = {"who", "at", "text", "spoken", "measured", "rate", "pause", "overlap"}
        require(not (row.keys() - fields), f"{label} 有未知字段 {sorted(row.keys() - fields)}")
        for field in ("who", "text"):
            nonempty(row.get(field), f"{label} {field}")
        who = row["who"].strip()
        a, b = span(row.get("at"), total, label)
        allow = row.get("overlap", False)
        require(type(allow) is bool, f"{label} overlap 需要布尔值")
        length, source = estimate(row, label)
        require(math.isfinite(length), f"{label} 语速不合理")
        slack = 0 if same_time(a + length, b) else b - a - length
        report.append({"line": i, "who": who, "source": source,
                       "need_s": seconds(length), "slack_s": seconds(slack)})
        if slack < 0:
            errors.append(f"{label} {who} 还需 {seconds(-slack):g}s")
        if any(before(a, y) and before(x, b) for x, y in quiet):
            errors.append(f"{label} 占用了无人声时段")
        if any(before(a, end) and before(end, b) for _, end in units[:-1]):
            errors.append(f"{label} 被生成边界截断")
        for x, y, other, permitted, j in voices:
            if before(a, y) and before(x, b) and (who == other or not (allow and permitted)):
                errors.append(f"speech {j} 和 {i} 人声冲突")
        voices.append((a, b, who, allow, i))
    reserved = quiet + [(a, b) for a, b, *_ in voices]
    return {"ok": not errors, "units": len(units), "duration_s": total,
            "speech_capacity_s": available(total, quiet),
            "unreserved_s": available(total, reserved), "lines": report, "errors": errors}


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("path", nargs="?", help="UTF-8 JSON file (defaults to stdin)")
    path = arg.parse_args().path
    try:
        raw = Path(path).read_bytes() if path else sys.stdin.buffer.read()
        result = check(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object))
    except (OSError, ValueError, OverflowError, RecursionError) as exc:
        result = {"ok": False, "errors": [str(exc)]}
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
