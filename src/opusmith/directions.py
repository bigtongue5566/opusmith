"""Use cases are independent of style. Only bundled text is inserted into a direction."""
import json
from functools import lru_cache
from pathlib import Path


def references():
    base = Path(__file__).resolve().parent/"guides"
    return base if base.is_dir() else Path(__file__).resolve().parents[2]/"skills/opusmith/references"


@lru_cache(maxsize=1)
def _library():
    return json.loads((references()/"directions.json").read_text(encoding="utf-8"))


def _key(group, name):
    options = _library()[group]

    def normalize(value):
        return value.strip().lower().replace("-", "").replace("_", "").replace(" ", "")

    for key, item in options.items():
        if normalize(name) in (normalize(key), normalize(item["label"])):
            return key
    raise ValueError(f"Unknown {group} option. Choose from " + ", ".join(options))


def purpose_id(value):
    return _key("purposes", value)


def catalog():
    library = _library()
    return "\n".join(
        [f"use/{k} {v['label']} → {', '.join(v['suggest'])}" for k, v in library["purposes"].items()]
        + [f"style/{k} {v['label']}" for k, v in library["styles"].items()]
        + ["用途和曲風可交叉。建議僅作起點，也可在 Arrangement.style 自訂其他風格。"])


def direction(purpose, style="auto"):
    """Return a brief, never notes or mandatory tempo, key, form or instrumentation."""
    library = _library()
    use = purpose_id(purpose)
    entry = library["purposes"][use]
    auto = style.strip().lower() in ("auto", "自動")
    keys = entry["suggest"] if auto else list(dict.fromkeys(
        _key("styles", part) for part in style.replace("＋", "+").split("+")))
    if not auto and len(keys) > 3:
        raise ValueError("Choose up to three style layers")
    instruction = ("依情境自選或另創曲風，以下是可選方向，勿全部疊加。" if auto else
                   "各版須保有指定曲風。若有多種，分配律動、音色或段落角色。")
    lines = [f"用途 {entry['label']} ({use})。{entry['brief']}", instruction]
    for key in keys:
        item = library["styles"][key]
        lines.append(f"{item['label']} ({key})。{item['brief']}")
    return {"purpose": use, "style": "auto" if auto else "+".join(keys), "brief": "\n".join(lines)}


def lookup(topic):
    if topic == "directions":
        return catalog()
    if topic.startswith("use/"):
        return direction(topic[4:])["brief"]
    if topic.startswith("style/"):
        item = _library()["styles"][_key("styles", topic[6:])]
        return item["label"] + "。" + item["brief"]
    return None
