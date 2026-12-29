"""Read UTF-8 JSON without silently overwriting a repeated field."""
import json


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"JSON 字段重复，无法确定该用哪一项 {key!r}")
        result[key] = value
    return result


def load_json(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique)
