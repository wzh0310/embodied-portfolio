#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""静态作品集本地预览入口（仅用 Python 标准库）。

默认读取 configs/default.yaml 的 demo 段：
    python demo.py --dry-run          # 打印预览地址，不启动服务
    python demo.py                    # 按默认配置启动
    python demo.py --port 8080        # 命令行覆盖端口
    python demo.py --config configs/my.yaml

退出：Ctrl+C。
"""
from __future__ import annotations

import argparse
import functools
import http.server
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _coerce(text: str):
    text = text.strip().strip('"').strip("'")
    low = text.lower()
    if low in ("true", "yes"):
        return True
    if low in ("false", "no"):
        return False
    try:
        return int(text)
    except ValueError:
        return text


def _load_simple_yaml(text: str) -> dict:
    """只解析本仓配置用到的两层结构（section -> key: value），不引入第三方依赖。"""
    cfg: dict = {}
    section = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not line.startswith((" ", "\t")):
            if stripped.endswith(":"):
                section = stripped[:-1]
                cfg[section] = {}
            continue
        if ":" not in stripped or section is None:
            continue
        key, value = stripped.split(":", 1)
        value = value.split(" #", 1)[0].strip()
        cfg[section][key.strip()] = _coerce(value) if value else None
    return cfg


def load(path: str) -> dict:
    target = Path(path)
    if not target.is_absolute():
        target = ROOT / target
    if not target.is_file():
        raise SystemExit(f"[config] 配置文件不存在: {target}")
    with target.open(encoding="utf-8") as fh:
        cfg = _load_simple_yaml(fh.read())
    if not isinstance(cfg, dict):
        raise SystemExit(f"[config] 配置文件顶层必须是字典: {target}")
    return cfg


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/default.yaml",
                    help="YAML 配置路径（相对仓库根或绝对路径）")
    ap.add_argument("--host", default=None, help="覆盖 demo.host")
    ap.add_argument("--port", type=int, default=None, help="覆盖 demo.port")
    ap.add_argument("--dry-run", action="store_true", help="只打印预览地址，不启动服务")
    args = ap.parse_args()

    cfg = load(args.config)
    demo = cfg.get("demo") or {}
    if not isinstance(demo, dict):
        raise SystemExit("[config] demo 段必须是字典")

    host = args.host or demo.get("host", "127.0.0.1")
    port = args.port if args.port is not None else int(demo.get("port", 8000))
    site_dir = Path(demo.get("site-dir", "."))
    if not site_dir.is_absolute():
        site_dir = ROOT / site_dir
    if not site_dir.is_dir():
        raise SystemExit(f"[config] 站点目录不存在: {site_dir}")

    url = f"http://{host}:{port}/"
    print(f"[portfolio] 预览地址: {url}", flush=True)
    print(f"[portfolio] 站点目录: {site_dir}", flush=True)
    if args.dry_run:
        return 0

    os.chdir(str(site_dir))
    handler = functools.partial(http.server.SimpleHTTPRequestHandler,
                                directory=str(site_dir))
    with http.server.ThreadingHTTPServer((host, port), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[portfolio] 预览已停止", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
