# -*- coding: utf-8 -*-
"""FXT 品牌层（与上游 Vial 代码隔离，新增文件不修改上游逻辑）。

模块：
    i18n            中文翻译引擎（QTranslator + JSON 翻译表）
    ui_shim         未加 tr() 的硬编码文案补丁
    translate_table 纯 Python 翻译表加载/查询（可离线测试）
"""
