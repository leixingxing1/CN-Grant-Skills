#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校验技能、规则文件和卡片的格式（仅依赖标准库）。

用法：python scripts/validate.py
检查：SKILL.md 的 front matter（name、description 等）、技能内引用的文件是否存在、
      每个口文件的字段与 lite 标记、主技能路由表是否覆盖所有口、精简版 Prompt 长度、卡片格式。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

ALLOWED = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
RESERVED = ("anthropic", "claude")
REF_RE = re.compile(r"(?<![\w/.-])((?:references|scripts|assets)/[\w\-./]+?\.(?:md|py|json|csv|mmd))")


def frontmatter(text: str) -> dict | None:
    m = re.match(r"^---\n(.*?)\n---\n", text.replace("\r\n", "\n"), re.S)
    if not m:
        return None
    data: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.startswith((" ", "\t")):
            continue
        if ":" not in line:
            return None
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def validate_skill(path: Path) -> list[str]:
    errors: list[str] = []
    md = path / "SKILL.md"
    if not md.exists():
        return [f"{path.name}：缺少 SKILL.md"]
    text = md.read_text(encoding="utf-8")
    fm = frontmatter(text)
    if fm is None:
        return [f"{path.name}：front matter 缺失或格式错误"]
    extra = set(fm) - ALLOWED
    if extra:
        errors.append(f"{path.name}：front matter 含不允许的字段 {sorted(extra)}")
    name, desc = fm.get("name", ""), fm.get("description", "")
    if name != path.name:
        errors.append(f"{path.name}：name（{name}）必须与文件夹名一致")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        errors.append(f"{path.name}：name 只能用小写字母、数字和连字符，且不超过64个字符")
    if any(word in name for word in RESERVED):
        errors.append(f"{path.name}：name 不能包含保留词 {RESERVED}")
    if not desc:
        errors.append(f"{path.name}：缺少 description")
    if len(desc) > 1024:
        errors.append(f"{path.name}：description 超过1024个字符（{len(desc)}）")
    if "<" in desc or ">" in desc:
        errors.append(f"{path.name}：description 不能包含尖括号")
    nested = [p for p in path.rglob("SKILL.md") if p != md]
    if nested:
        errors.append(f"{path.name}：技能内只能有一个 SKILL.md，发现 {nested}")
    for ref in sorted(set(REF_RE.findall(text))):
        if not (path / ref).exists():
            errors.append(f"{path.name}：SKILL.md 引用的文件不存在：{ref}")
    if text.count("\n") > 500:
        errors.append(f"{path.name}：SKILL.md 超过500行，建议把细节移到 references/")
    return errors


def validate_funds_and_cards() -> list[str]:
    errors: list[str] = []
    try:
        import build_prompts as bp
        funds = bp.load_funds()
    except SystemExit as exc:
        return [f"口文件：{exc}"]
    writer = (ROOT / "skills" / "cn-grant-writer" / "SKILL.md").read_text(encoding="utf-8")
    for meta, body in funds:
        route = f"references/funds/{meta['slug']}.md"
        if route not in writer:
            errors.append(f"cn-grant-writer/SKILL.md 的路由表缺少 {route}")
        if len(bp.LITE_RE.findall(body)) != 1:
            errors.append(f"{meta['slug']}：lite 区块应恰好一个")
        lite_len = len(bp.lite_prompt(meta, body))
        if lite_len > bp.LITE_LIMIT:
            errors.append(f"{meta['slug']}：精简版 {lite_len} 字，超过 {bp.LITE_LIMIT}")
    cards = sorted(bp.CARDS.glob("[0-9][0-9]-*.md"))
    if not cards:
        errors.append("prompts/cards 中没有卡片")
    for card in cards:
        text = card.read_text(encoding="utf-8")
        if not re.search(r"^# .+$", text, re.M) or "> 适用：" not in text or "~~~~text" not in text:
            errors.append(f"{card.name}：卡片需要标题、“> 适用：”一行和 ~~~~text 代码块")
    for name in ("role", "role-lite", "redlines", "redlines-lite", "workflow", "workflow-lite",
                 "worksheet", "frameworks", "year-2027", "sections", "disciplines", "humanizer", "output", "output-lite",
                 "opening", "opening-universal", "router"):
        if not (bp.PARTS_DIR / f"{name}.md").exists():
            errors.append(f"缺少公共模块 scripts/prompt_parts/{name}.md")
    return errors


def main() -> None:
    errors: list[str] = []
    skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    for skill in skills:
        errors += validate_skill(skill)
    errors += validate_funds_and_cards()
    if errors:
        print("✘ 发现问题：")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"✔ 校验通过：{len(skills)} 个技能，规则文件与卡片格式正确")


if __name__ == "__main__":
    main()
