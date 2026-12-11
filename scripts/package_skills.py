#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 skills/ 下的每个技能打包成可上传 Claude（网页版、桌面版）的 zip。
压缩包顶层是技能文件夹（例如 cn-grant-writer/SKILL.md），符合上传要求。

用法：python scripts/package_skills.py [--out dist/claude-ai]
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import validate_skill  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".ipynb_checkpoints", "evals"}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db"}
FIXED_TIME = (2026, 12, 1, 0, 0, 0)  # 固定时间戳，重复打包结果一致


def package(skill: Path, out_dir: Path) -> Path | None:
    errors = validate_skill(skill)
    if errors:
        print("✘", *errors, sep="\n  ")
        return None
    target = out_dir / f"{skill.name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(skill.rglob("*")):
            if f.is_dir():
                continue
            rel = f.relative_to(skill.parent)
            if any(p in EXCLUDE_DIRS for p in rel.parts) or f.name in EXCLUDE_FILES or f.suffix == ".pyc":
                continue
            info = zipfile.ZipInfo(rel.as_posix(), FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if f.suffix == ".py" else 0o644) << 16
            zf.writestr(info, f.read_bytes())
    return target


def main() -> None:
    ap = argparse.ArgumentParser(description="打包技能为 Claude 可上传的 zip")
    ap.add_argument("--out", default=str(ROOT / "dist" / "claude-ai"))
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    ok = True
    for skill in sorted(p for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").exists()):
        target = package(skill, out_dir)
        if target is None:
            ok = False
        else:
            print(f"✔ {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}  ({target.stat().st_size // 1024} KB)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
