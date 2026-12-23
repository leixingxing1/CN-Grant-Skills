#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上传 GitHub 之前运行一次：把仓库中的占位符替换成你的信息。

用法：
  python scripts/init_repo.py --user 你的GitHub用户名 --name "你的署名"
  python scripts/init_repo.py --user alice --name "Alice" --repo my-grant-skills
  python scripts/init_repo.py --user alice --name "Alice" --dry-run   # 只预览

替换规则：
  GitHub 用户名占位符/cn-grant-skills  → 用户名/仓库名
  GitHub 用户名占位符                 → 用户名
  署名占位符                          → 署名
"""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID_TOKEN = "YOUR_" + "GITHUB_ID"   # 拆开书写，避免替换脚本自身
NAME_TOKEN = "YOUR_" + "NAME"
TEXT_SUFFIXES = {".md", ".html", ".json", ".yml", ".yaml", ".py", ".txt", ".svg", ".toml", ""}
SKIP_DIRS = {".git", "dist", "__pycache__", "node_modules"}
SKIP_FILES = {"scripts/init_repo.py"}


def main() -> None:
    ap = argparse.ArgumentParser(description="替换仓库中的占位符")
    ap.add_argument("--user", required=True, help="你的 GitHub 用户名")
    ap.add_argument("--name", required=True, help="署名（写入 LICENSE 和插件信息）")
    ap.add_argument("--repo", default="cn-grant-skills", help="仓库名，默认 cn-grant-skills")
    ap.add_argument("--dry-run", action="store_true", help="只显示会修改的文件")
    args = ap.parse_args()

    changed = []
    for f in sorted(ROOT.rglob("*")):
        rel = f.relative_to(ROOT).as_posix()
        if not f.is_file() or rel in SKIP_FILES or any(part in SKIP_DIRS for part in f.relative_to(ROOT).parts):
            continue
        if f.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        new = (text.replace(f"{ID_TOKEN}.github.io/cn-grant-skills", f"{args.user.lower()}.github.io/{args.repo}")
                   .replace(f"{ID_TOKEN}/cn-grant-skills", f"{args.user}/{args.repo}")
                   .replace(ID_TOKEN, args.user)
                   .replace(NAME_TOKEN, args.name))
        if new != text:
            changed.append(rel)
            if not args.dry_run:
                f.write_text(new, encoding="utf-8")
    verb = "将修改" if args.dry_run else "已修改"
    print(f"{verb} {len(changed)} 个文件：")
    for rel in changed:
        print("  -", rel)
    if not args.dry_run:
        print("完成。下一步：按 docs/maintainer-guide.md 推送到 GitHub。")


if __name__ == "__main__":
    main()
