# -*- coding: utf-8 -*-
"""UI 补丁（shim）：让未加 tr() 的硬编码文案也能显示中文。

原理：在创建任何窗口之前，给 Qt 的"文本 setter / 构造函数"套一层包装：
    原文 --> translate_table.lookup_global() --> 有翻译则替换，没有则原样透传
只改文本、不改行为；查不到翻译时行为与上游完全一致。

注意：
- 只在 main.py 启动最早期调用一次（install）。
- 键码标签、设备名等"不该翻译"的字符串不会出现在翻译表里，因此会被原样透传。
"""

from PyQt5.QtWidgets import (QAbstractButton, QAction, QCheckBox, QComboBox,
                             QGroupBox, QLabel, QLineEdit, QListWidgetItem,
                             QMenu, QMessageBox, QPushButton, QRadioButton,
                             QTableWidget, QTableWidgetItem, QTabWidget,
                             QToolButton, QWidget)

from . import translate_table as tt

_installed = False


def _t(text):
    if not text or not isinstance(text, str):
        return text
    val = tt.lookup_global(text)
    return val if val is not None else text


def _wrap_simple(cls, name):
    """包装"第一个参数是文本"的方法。"""
    original = getattr(cls, name, None)
    if original is None:
        return

    def wrapper(self, *args, **kwargs):
        if args:
            args = (_t(args[0]),) + tuple(args[1:])
        return original(self, *args, **kwargs)

    wrapper.__name__ = name
    setattr(cls, name, wrapper)


def _wrap_init(cls):
    """包装构造函数：处理 QPushButton("Unlock") 这类写法。"""
    original = getattr(cls, "__init__", None)
    if original is None:
        return

    def wrapper(self, *args, **kwargs):
        if args:
            args = (_t(args[0]),) + tuple(args[1:])
        return original(self, *args, **kwargs)

    wrapper.__name__ = "__init__"
    setattr(cls, "__init__", wrapper)


def _wrap_tab_widget():
    original_add = QTabWidget.addTab
    original_set = QTabWidget.setTabText

    def add_tab(self, widget, label, *args):
        return original_add(self, widget, _t(label), *args)

    def set_tab_text(self, index, text):
        return original_set(self, index, _t(text))

    QTabWidget.addTab = add_tab
    QTabWidget.setTabText = set_tab_text


def _wrap_combo():
    original_add = QComboBox.addItem
    original_adds = QComboBox.addItems
    original_set = QComboBox.setItemText

    def add_item(self, *args, **kwargs):
        if args:
            args = (_t(args[0]),) + tuple(args[1:])
        return original_add(self, *args, **kwargs)

    def add_items(self, texts):
        return original_adds(self, [_t(x) for x in texts])

    def set_item_text(self, index, text):
        return original_set(self, index, _t(text))

    QComboBox.addItem = add_item
    QComboBox.addItems = add_items
    QComboBox.setItemText = set_item_text


def _wrap_menu():
    original_action = QMenu.addAction
    original_menu = QMenu.addMenu

    def add_action(self, *args, **kwargs):
        if args:
            args = (_t(args[0]),) + tuple(args[1:])
        return original_action(self, *args, **kwargs)

    def add_menu(self, *args, **kwargs):
        if args:
            args = (_t(args[0]),) + tuple(args[1:])
        return original_menu(self, *args, **kwargs)

    QMenu.addAction = add_action
    QMenu.addMenu = add_menu


def _wrap_message_box():
    for name in ("about", "warning", "information", "critical", "question"):
        original = getattr(QMessageBox, name, None)
        if original is None:
            continue

        def make(orig):
            def wrapper(parent, title, text, *args, **kwargs):
                return orig(parent, _t(title), _t(text), *args, **kwargs)
            return staticmethod(wrapper)

        setattr(QMessageBox, name, make(original))


def _wrap_header_labels():
    original = QTableWidget.setHorizontalHeaderLabels

    def wrapper(self, labels):
        return original(self, [_t(x) for x in labels])

    QTableWidget.setHorizontalHeaderLabels = wrapper


def install():
    """安装所有补丁（幂等）。"""
    global _installed
    if _installed:
        return
    _installed = True

    # 构造函数（QPushButton("Unlock") / QLabel("Enable") 等）
    for cls in (QLabel, QPushButton, QToolButton, QCheckBox, QRadioButton,
                QGroupBox, QLineEdit, QComboBox, QMenu, QAction,
                QListWidgetItem, QTableWidgetItem):
        _wrap_init(cls)

    # setter
    _wrap_simple(QWidget, "setWindowTitle")
    _wrap_simple(QWidget, "setToolTip")
    _wrap_simple(QLabel, "setText")
    _wrap_simple(QAbstractButton, "setText")
    _wrap_simple(QAction, "setText")
    _wrap_simple(QAction, "setToolTip")
    _wrap_simple(QGroupBox, "setTitle")
    _wrap_simple(QMenu, "setTitle")
    _wrap_simple(QLineEdit, "setPlaceholderText")
    _wrap_simple(QMessageBox, "setText")
    _wrap_simple(QMessageBox, "setInformativeText")
    _wrap_simple(QMessageBox, "setWindowTitle")

    _wrap_tab_widget()
    _wrap_combo()
    _wrap_menu()
    _wrap_message_box()
    _wrap_header_labels()
