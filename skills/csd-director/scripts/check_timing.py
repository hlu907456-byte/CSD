"""Validate timing, optional voice cues and cut continuity from UTF-8 JSON on stdin or a file. No third-party packages."""
import argparse
import json
import math
from pathlib import Path
import re
import sys
import unicodedata

from _inputs import load_json

EPS = 1e-6
HAN = re.compile(r"[\u3007\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U000323af]")


def require(ok, text):
    if not ok:
        raise ValueError(text)


def number(x, label, positive=False):
    require(type(x) in (int, float) and math.isfinite(x), f"{label} 必须是有限数字")
    require(x > 0 if positive else x >= 0, f"{label} 超出范围")
    return x


def span(pair, total, label):
    require(isinstance(pair, list) and len(pair) == 2, f"{label} 需要 [起秒,止秒]")
    a, b = [number(x, label) for x in pair]
    require(a < b and b <= total + EPS, f"{label} 时间范围有误 {pair}")
    return a, b


def track(data, key, total, continuous=False):
    rows = data.get(key, [])
    require(isinstance(rows, list), f"{key} 需要区间列表")
    result, last = [], 0
    for i, row in enumerate(rows, 1):
        a, b = span(row, total, f"{key} {i}")
        if continuous:
            require(b > last and abs(a - last) <= EPS, f"{key} {i} 与前一段有空档或重叠，预期从 {last:g}s 开始")
        result.append((a, b))
        last = b
    if continuous:
        require(rows and abs(last - total) <= EPS, f"{key} 应覆盖 0 到 {total:g}s")
    return result


def union_seconds(rows):
    end = seconds = 0
    for a, b in sorted(rows):
        seconds += max(0, b - max(end, a))
        end = max(end, b)
    return seconds


def estimate(s, label, warnings):
    if "measured" in s:
        require(not any(k in s for k in ("rate", "pause", "spoken")), f"{label} 实测时长已含停顿，请去掉估算字段")
        return number(s["measured"], label, True), "实测"
    line = s.get("spoken", s["text"])
    require(isinstance(line, str), f"{label} spoken 需要口语文本")
    chars = "".join(c for c in line if not c.isspace() and not unicodedata.category(c).startswith("P"))
    require(chars and all(HAN.fullmatch(c) for c in chars),
            f"{label} 含数字、字母或非汉语，给 spoken 中文读法或用 measured")
    rate = number(s.get("rate"), f"{label} rate", True)
    if rate > 5:
        warnings.append(f"{label} 估计语速每秒 {rate:g} 字，超出常用参考范围，请试读或提供实测时长")
    if "spoken" in s and len(chars) < len(HAN.findall(s["text"])):
        warnings.append(f"{label} spoken 比原文的汉字少，请试读并核对有无漏字")
    return len(chars) / rate + number(s.get("pause", 0), label), "估算"


def check_continuity(rows, count):
    """Check only explicitly tracked states at adjacent picture boundaries."""
    require(isinstance(rows, list) and len(rows) == count, "continuity 需要与 picture 逐段对应")
    previous = None
    for i, row in enumerate(rows, 1):
        label = f"continuity {i}"
        require(isinstance(row, dict) and not (row.keys() - {"in", "out", "bridge"}),
                f"{label} 只接受 in、out 和 bridge")
        start, end, bridge = row.get("in"), row.get("out"), row.get("bridge", {})
        for field, values in (("in", start), ("out", end), ("bridge", bridge)):
            require(isinstance(values, dict) and all(
                isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip()
                for k, v in values.items()), f"{label} {field} 需要有名称和内容的文本字段")
        require(start and start.keys() == end.keys(), f"{label} 出入状态应跟踪同一组非空字段")
        if previous is None:
            require(not bridge, f"{label} 首段没有前一切点")
        else:
            require(start.keys() == previous.keys(), f"{label} 与前段跟踪的字段不同")
            changes = {k for k in start if start[k] != previous[k]}
            for key in sorted(changes):
                require(key in bridge, f"{label} {key} 从「{previous[key]}」跳到「{start[key]}」，"
                        "请修正衔接或在 bridge 注明依据")
            require(not (bridge.keys() - changes), f"{label} bridge 只能说明实际改变的字段")
        previous = end


VOICE_KINDS = {"画内对白", "画外对白", "旁白", "内心独白", "同期采访"}


def voice_cue(row, label):
    kind, sync = row.get("kind"), row.get("lip_sync")
    require(isinstance(kind, str) and kind in VOICE_KINDS, f"{label} 需要有效的声源 kind")
    require(type(sync) is bool, f"{label} 需要布尔值 lip_sync")
    if kind in {"画外对白", "旁白", "内心独白"}:
        require(not sync, f"{label} {kind} 不应驱动画内人物口型")
    return {"kind": kind, "lip_sync": sync}


def check(data):
    require(isinstance(data, dict), "最外层需要 JSON 对象")
    allowed = {"duration", "picture", "quiet", "speech", "units", "continuity", "unit_limit_s"}
    require(not (data.keys() - allowed), f"未知字段 {sorted(data.keys() - allowed)}")
    total = number(data.get("duration"), "duration", True)
    picture = track(data, "picture", total, True)
    if "continuity" in data:
        check_continuity(data["continuity"], len(picture))
    units = track(data, "units", total, True) if "units" in data else [(0, total)]
    limit = number(data.get("unit_limit_s", 30), "unit_limit_s", True)
    if total <= limit and "unit_limit_s" not in data:
        require(len(units) == 1, "30 秒以内默认合为一次生成，允许内部切镜")
    if total > limit:
        require(len(units) > 1, f"超过 {limit:g} 秒请给出按剧情切分的 units")
    require(all(b - a <= limit + EPS for a, b in units), f"每段生成时长不能超过 {limit:g} 秒")
    quiet = track(data, "quiet", total)
    lines = data.get("speech", [])
    require(isinstance(lines, list), "speech 需要列表")
    check_cues = any(isinstance(s, dict) and ("kind" in s or "lip_sync" in s) for s in lines)
    voices, report, errors, warnings = [], [], [], []
    for i, row in enumerate(lines, 1):
        label = f"speech {i}"
        require(isinstance(row, dict), f"{label} 需要对象")
        fields = {"who", "at", "text", "spoken", "measured", "rate", "pause", "overlap", "kind", "lip_sync"}
        require(not (row.keys() - fields), f"{label} 有未知字段 {sorted(row.keys() - fields)}")
        for field in ("who", "text"):
            require(isinstance(row.get(field), str) and row[field].strip(), f"{label} 缺少 {field}")
        who = row["who"].strip()
        a, b = span(row.get("at"), total, label)
        allow = row.get("overlap", False)
        require(type(allow) is bool, f"{label} overlap 需要布尔值")
        length, source = estimate(row, label, warnings)
        require(math.isfinite(length), f"{label} 语速不合理")
        report.append({"line": i, "who": who, "source": source,
                       "need_s": round(length, 3), "slack_s": round(b - a - length, 3)})
        if check_cues:
            report[-1].update(voice_cue(row, label))
        if length > b - a + EPS:
            errors.append(f"{label} {who} 还需 {length - b + a:.3f}s")
        if any(a + EPS < y and x + EPS < b for x, y in quiet):
            errors.append(f"{label} 占用了无人声时段")
        if any(a + EPS < end < b - EPS for _, end in units[:-1]):
            errors.append(f"{label} 被生成边界截断")
        for x, y, other, permitted, j in voices:
            if a + EPS < y and x + EPS < b and (who == other or not (allow and permitted)):
                errors.append(f"speech {j} 和 {i} 人声冲突")
        voices.append((a, b, who, allow, i))
    occupied = union_seconds(quiet + [(a, b) for a, b, *_ in voices])
    return {"ok": not errors, "units": len(units), "duration_s": total,
            "speech_capacity_s": round(total - union_seconds(quiet), 3),
            "unreserved_s": round(total - occupied, 3), "lines": report,
            "errors": errors, "warnings": warnings}


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("path", nargs="?", help="UTF-8 JSON file (defaults to stdin)")
    path = arg.parse_args().path
    try:
        raw = Path(path).read_bytes() if path else sys.stdin.buffer.read()
        result = check(load_json(raw))
    except (OSError, ValueError, OverflowError) as exc:
        result = {"ok": False, "errors": [str(exc)]}
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
