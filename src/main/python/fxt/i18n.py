# -*- coding: utf-8 -*-
"""FXT 品牌层：i18n 引擎。

用法（main.py 启动时）：
    from fxt import i18n
    i18n.install(appctxt)

它会：
  1. 加载翻译表（fbs 资源 i18n/zh_CN.json，开发期回退到源码目录）
  2. 安装自定义 QTranslator（覆盖上游 tr() 调用）
  3. 安装 UI shim（覆盖未加 tr() 的硬编码文案）
"""

import os

from PyQt5.QtCore import QTranslator

from . import translate_table as tt
from . import ui_shim

_translator = None
_installed = False


class JsonTranslator(QTranslator):
    """从 JSON 翻译表查词。

    重要：查不到时必须返回原文（不能返回空字符串），
    否则 Qt 会把"翻译结果为空"当成有效翻译，导致菜单项显示空白。
    """

    def translate(self, context, sourceText, disambiguation=None, n=-1):  # noqa: N802
        try:
            val = tt.lookup(context, sourceText)
            return val if val else sourceText
        except Exception:
            return sourceText


def _find_resource(appctxt, rel):
    """先找 fbs 资源目录，再回退到开发期源码路径。"""
    if appctxt is not None:
        try:
            path = appctxt.get_resource(rel)
            if path and os.path.exists(path):
                return path
        except Exception:
            pass
    here = os.path.dirname(os.path.abspath(__file__))
    dev = os.path.normpath(os.path.join(here, "..", "..", "resources", "base", rel.replace("/", os.sep)))
    if os.path.exists(dev):
        return dev
    return None


def install(appctxt=None):
    """安装翻译（幂等）。返回是否成功加载了翻译表。"""
    global _translator, _installed
    if _installed:
        return _translator is not None

    # 主翻译表 + QMK 设置翻译表（后者覆盖全局文案，如设置项标题）
    files = ["i18n/zh_CN.json", "i18n/qmk_settings_zh_CN.json"]
    tt.reset()
    count = 0
    loaded_any = False
    for rel in files:
        path = _find_resource(appctxt, rel)
        if not path:
            continue
        loaded_any = True
        try:
            count += tt.load_json(path)
        except Exception:
            continue
    if not loaded_any or count <= 0:
        return False

    try:
        from PyQt5.QtWidgets import QApplication
        app = appctxt.app if appctxt is not None else QApplication.instance()
        if app is None:
            return False
        _translator = JsonTranslator(app)
        app.installTranslator(_translator)
        ui_shim.install()
        _installed = True
        return True
    except Exception:
        return False


def stats():
    return tt.stats()
