#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校验技能、规则文件和卡片的格式（仅依赖标准库）。

用法：python scripts/validate.py
检查：SKILL.md 的 front matter（name、description 等）、技能内引用的文件是否存在、
      每个口文件的字段与 lite 标记、主技能路由表是否覆盖所有口、卡片格式、学科档案的七节结构、
      口与学科的搭配是否口径一致、网页写作台与 Markdown 的 Prompt 是否一致。
"""
from __future__ import annotations

import json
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
    cards = sorted(bp.CARDS.glob("[0-9][0-9]-*.md"))
    if not cards:
        errors.append("prompts/cards 中没有卡片")
    for card in cards:
        text = card.read_text(encoding="utf-8")
        if not re.search(r"^# .+$", text, re.M) or "> 适用：" not in text or "~~~~text" not in text:
            errors.append(f"{card.name}：卡片需要标题、“> 适用：”一行和 ~~~~text 代码块")
    for name in bp.PART_NAMES:
        if not (bp.PARTS_DIR / f"{name}.md").exists():
            errors.append(f"缺少公共模块 scripts/prompt_parts/{name}.md")
    return errors + validate_disciplines(bp) + validate_web(bp, funds)


def validate_disciplines(bp) -> list[str]:
    """学科档案必须是七节结构；国社科、任务型项目不得混入国自然档案。"""
    errors: list[str] = []
    for slug in bp.DISCIPLINES:
        path = bp.DISC_DIR / f"{slug}.md"
        if not path.exists():
            errors.append(f"缺少学科档案 {slug}.md"); continue
        heads = re.findall(r"^## ([一二三四五六七])、(.+)$", path.read_text(encoding="utf-8"), re.M)
        if "".join(h[0] for h in heads) != "一二三四五六七":
            errors.append(f"{slug}.md：应有一到七共七节，实际为 {''.join(h[0] for h in heads)}")
        elif "硬规则" not in heads[0][1] or "防御性写作" not in heads[5][1]:
            errors.append(f"{slug}.md：第一节应为硬规则，第六节应包含防御性写作")
    for fund, discs in bp.FUND_DISC.items():
        allowed = bp.SOCIAL if fund in ("nssfc", "moe-hss") else bp.TECH if fund.startswith(("most", "miit")) else {**bp.NSFC, **bp.CROSS, **(bp.SOCIAL if fund == "postdoc" else {})}
        wrong = [d for d in discs if d not in allowed]
        if wrong:
            errors.append(f"{fund}：搭配了口径不符的学科档案 {wrong}")
    return errors


def validate_web(bp, funds) -> list[str]:
    """网页写作台组装出的 Prompt 应与 prompts/ 中的 Markdown 完全一致。"""
    page = ROOT / "index.html"
    if not page.exists():
        return ["缺少 index.html，请运行 python scripts/build_prompts.py"]
    m = re.search(r"^const D = (\{.*\});$", page.read_text(encoding="utf-8"), re.M)
    if not m:
        return ["index.html：没有找到数据"]
    data, errors = json.loads(m.group(1)), []
    for meta, _ in funds:
        for d in [None, *bp.FUND_DISC[meta["slug"]]]:
            swap = {"@FUND": f"fund:{meta['slug']}", "@DISC": bp.disc_id(meta["slug"], d) if d else "generic-disc"}
            text = "\n\n".join(data["blocks"][swap.get(x, x)] for x in data["full"])
            md = bp.PROMPTS / (f"{meta['slug']}/{d}.md" if d else f"{meta['slug']}.md")
            if not md.exists() or text not in md.read_text(encoding="utf-8"):
                errors.append(f"index.html 与 {md.relative_to(ROOT)} 不一致，请重新运行 build_prompts.py")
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
    print(f"✔ 校验通过：{len(skills)} 个技能；规则文件、学科档案、卡片和网页写作台均正确")


if __name__ == "__main__":
    main()
