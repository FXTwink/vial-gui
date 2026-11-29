# -*- coding: utf-8 -*-
"""翻译表：纯 Python 实现，不依赖 PyQt，便于单独测试。

数据结构（zh_CN.json）：
    contexts:  { context: { source: translated } }   # 用于 tr(context, source)
    global:    { source: translated }                # 用于硬编码文案（shim）
    templates: [ { pattern: regex, replace: "..." } ] # 用于动态拼接（shim）
"""

import json
import re

CONTEXTS = {}
GLOBAL = {}
TEMPLATES = []
_LOADED = []


def reset():
    global CONTEXTS, GLOBAL, TEMPLATES, _LOADED
    CONTEXTS = {}
    GLOBAL = {}
    TEMPLATES = []
    _LOADED = []


def load_json(path, merge_global=True):
    """加载一个翻译 JSON，返回加载的条目数。"""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    count = 0
    for ctx, mapping in (data.get("contexts") or {}).items():
        bucket = CONTEXTS.setdefault(ctx, {})
        for src, dst in mapping.items():
            bucket[src] = dst
            count += 1
    if merge_global:
        for src, dst in (data.get("global") or {}).items():
            GLOBAL[src] = dst
            count += 1
    for item in (data.get("templates") or []):
        try:
            TEMPLATES.append((re.compile(item["pattern"]), item["replace"]))
            count += 1
        except Exception:
            pass
    _LOADED.append(path)
    return count


def loaded_paths():
    return list(_LOADED)


def lookup(context, text):
    """tr() 路径：先按 context，再走全局表。找不到返回空字符串（Qt 会回退原文）。"""
    if not text:
        return ""
    mapping = CONTEXTS.get(context)
    if mapping and text in mapping:
        return mapping[text]
    return GLOBAL.get(text, "")


def lookup_global(text):
    """硬编码文案路径：全局表 + 模板。找不到返回 None。"""
    if not text:
        return None
    if text in GLOBAL:
        return GLOBAL[text]
    return apply_templates(text)


def apply_templates(text):
    for regex, repl in TEMPLATES:
        if regex.match(text):
            try:
                return regex.sub(repl, text)
            except Exception:
                continue
    return None


def stats():
    ctx_count = sum(len(v) for v in CONTEXTS.values())
    return {
        "contexts": len(CONTEXTS),
        "context_entries": ctx_count,
        "global_entries": len(GLOBAL),
        "templates": len(TEMPLATES),
    }
