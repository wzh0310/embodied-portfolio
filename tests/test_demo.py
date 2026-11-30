# -*- coding: utf-8 -*-
"""静态站点入口与配置解析测试（仅依赖标准库）。"""

from pathlib import Path

import demo

ROOT = Path(__file__).resolve().parents[1]


def test_default_config_parsed():
    """默认配置能解析出监听地址、端口与站点目录。"""
    cfg = demo.load("configs/default.yaml")
    section = cfg["demo"]
    assert section["host"] == "127.0.0.1"
    assert section["port"] == 8000
    assert section["site-dir"] == "."


def test_index_html_exists():
    """站点入口页面存在且含标题。"""
    index = ROOT / "index.html"
    assert index.is_file()
    assert "<title>" in index.read_text(encoding="utf-8")
