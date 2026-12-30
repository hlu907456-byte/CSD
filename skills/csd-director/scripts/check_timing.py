"""Validate an editorial timeline from UTF-8 JSON on stdin or a file. No third-party packages."""
import argparse
import json
import math
from pathlib import Path
import re
import sys
import unicodedata

HAN = re.compile(r"[\u3007\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U000323af]")
VOICE_KINDS = ("onscreen", "offscreen", "narration", "inner", "interview")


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


def estimate(s, label, warnings):
    if "measured" in s:
        require(not any(k in s for k in ("rate", "pause", "spoken")), f"{label} 实测时长已含停顿，请去掉估算字段")
        return number(s["measured"], label, True), "实测"
    line = nonempty(s.get("spoken", s["text"]), f"{label} spoken")
    chars = "".join(c for c in line if not c.isspace() and not unicodedata.category(c).startswith("P"))
    require(chars and all(HAN.fullmatch(c) for c in chars),
            f"{label} 含数字、字母或非汉语，给 spoken 中文读法或用 measured")
    rate = number(s.get("rate"), f"{label} rate", True)
    if rate > 5:
        warnings.append(f"{label} 估计语速每秒 {rate:g} 字，请试读或提供实测时长")
    if "spoken" in s and len(chars) < len(HAN.findall(s["text"])):
        warnings.append(f"{label} spoken 比原文的汉字少，请试读并核对有无漏字")
    return len(chars) / rate + number(s.get("pause", 0), label), "估算"


def fields(obj, allowed, label):
    require(isinstance(obj, dict), f"{label} 需要对象")
    unknown = obj.keys() - allowed
    require(not unknown, f"{label} 有未知字段 {sorted(unknown)}")


def name(value, label):
    nonempty(value, label)
    require(value == value.strip(), f"{label} 标识不能有首尾空白")
    return value


def names(items, label):
    require(isinstance(items, list), f"{label} 需要标识列表")
    result = {name(item, label) for item in items}
    require(len(result) == len(items), f"{label} 标识重复")
    return result


def state(obj, label):
    require(isinstance(obj, dict) and obj, f"{label} 需要非空属性表")
    for key, value in obj.items():
        name(key, label)
        nonempty(value, f"{label}.{key}")
    return obj


def changed(old, new):
    return {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}


def check_continuity(rows, count, by):
    track_name = "画面段" if by == "picture" else "生成单元"
    require(isinstance(rows, list) and len(rows) == count, f"continuity 须与{track_name}一一对应")
    previous = None
    for i, row in enumerate(rows, 1):
        label = f"continuity {i}"
        fields(row, {"start", "end", "bridge"}, label)
        start = state(row.get("start"), f"{label}.start")
        bridge = state(row["bridge"], f"{label}.bridge") if "bridge" in row else {}
        delta = changed(previous, start) if previous is not None else set()
        missing = delta - bridge.keys()
        extra = bridge.keys() - delta
        require(not missing, f"{label} 与上段末态不符，请衔接或交代变化 {sorted(missing)}")
        require(not extra, f"{label} 无对应变化的 bridge {sorted(extra)}")
        previous = state(row.get("end"), f"{label}.end")


def check_scope(scope):
    fields(scope, {"confirmed", "editable", "proposed", "references"}, "scope")
    confirmed = state(scope.get("confirmed"), "scope.confirmed")
    proposed = state(scope.get("proposed"), "scope.proposed")
    editable = names(scope.get("editable"), "scope.editable")
    refs = scope.get("references", [])
    require(isinstance(refs, list), "scope.references 需要列表")
    seen = set()
    for i, ref in enumerate(refs, 1):
        label = f"scope.references {i}"
        fields(ref, {"id", "locked", "open"}, label)
        key = name(ref.get("id"), f"{label}.id")
        require(key not in seen, f"{label} 参考标识重复")
        seen.add(key)
        locked = names(ref.get("locked"), f"{label}.locked")
        opened = names(ref.get("open"), f"{label}.open")
        require(locked or opened, f"{label} 未指定参考属性")
        require(not locked & opened, f"{label} 同一属性不能同时锁定与开放")
        require(locked <= confirmed.keys(), f"{label} 锁定属性缺少确认值 {sorted(locked - confirmed.keys())}")
        require(not locked & editable, f"{label} 修改范围包含参考锁定项 {sorted(locked & editable)}")
    outside = changed(confirmed, proposed) - editable
    require(not outside, f"scope 超出允许修改范围 {sorted(outside)}")


def check(data):
    fields(data, {"duration", "picture", "quiet", "speech", "units", "unit_limit_s",
                  "continuity", "continuity_by", "scope"}, "最外层")
    total = number(data.get("duration"), "duration", True)
    picture = track(data, "picture", total, True)
    units = track(data, "units", total, True) if "units" in data else [(0, total)]
    limit = number(data.get("unit_limit_s", 30), "unit_limit_s", True)
    if "unit_limit_s" not in data and total <= limit:
        require(len(units) == 1, "30 秒以内默认合为一次生成，允许内部切镜")
    if total > limit:
        require(len(units) >= 2, f"超过 {limit:g} 秒请给出按剧情切分的 units")
    require(all(not before(limit, b - a) for a, b in units), f"每个生成单元不超过 {limit:g} 秒")
    if "continuity_by" in data:
        require("continuity" in data, "已指定 continuity_by，请补充 continuity")
    if "continuity" in data:
        by = data.get("continuity_by", "units")
        require(by in ("picture", "units"), "continuity_by 需为 picture 或 units")
        check_continuity(data["continuity"], len(picture if by == "picture" else units), by)
    if "scope" in data:
        check_scope(data["scope"])
    quiet = track(data, "quiet", total)
    lines = data.get("speech", [])
    require(isinstance(lines, list), "speech 需要列表")
    voices, report, errors = [], [], []
    seen, warnings = {}, []
    for i, row in enumerate(lines, 1):
        label = f"speech {i}"
        fields(row, {"who", "kind", "lip_sync", "at", "text", "spoken", "measured",
                     "rate", "pause", "overlap"}, label)
        for field in ("who", "text"):
            nonempty(row.get(field), f"{label} {field}")
        who = row["who"].strip()
        a, b = span(row.get("at"), total, label)
        allow = row.get("overlap", False)
        require(type(allow) is bool, f"{label} overlap 需要布尔值")
        length, source = estimate(row, label, warnings)
        require(math.isfinite(length), f"{label} 语速不合理")
        slack = 0 if same_time(a + length, b) else b - a - length
        report.append({"line": i, "who": who, "source": source,
                       "need_s": seconds(length), "slack_s": seconds(slack)})
        if "kind" in row:
            require(row["kind"] in VOICE_KINDS, f"{label} kind 需为 {', '.join(VOICE_KINDS)}")
            report[-1]["kind"] = row["kind"]
        if "lip_sync" in row:
            require("kind" in row, f"{label} 校验口型前需标明声源 kind")
            require(type(row["lip_sync"]) is bool, f"{label} lip_sync 需要布尔值")
            if row["kind"] in ("offscreen", "narration", "inner"):
                require(not row["lip_sync"], f"{label} {row['kind']} 不应驱动画内人物口型")
            report[-1]["lip_sync"] = row["lip_sync"]
        key = (who, row["text"].strip())
        if key in seen:
            warnings.append(f"speech {seen[key]} 和 {i} 同人同词，请确认是有意重复还是切镜后重念")
        else:
            seen[key] = i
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
            "unreserved_s": available(total, reserved), "lines": report,
            "errors": errors, "warnings": warnings}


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
