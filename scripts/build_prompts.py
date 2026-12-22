#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把“单一事实源”组装成可直接粘贴到任意大模型的 Prompt。

数据来源
  skills/cn-grant-writer/references/funds/*.md   各“口”的规则（含 lite 标记）
  scripts/prompt_parts/*.md                      公共模块（角色、红线、流程、工作表等）
  prompts/cards/NN-*.md                          单任务卡片（手写）

生成结果
  prompts/<slug>.md          每个口一份：完整版 + 精简版
  prompts/00-universal.md    通用入口（含全部口的速查）
  prompts/README.md          Prompt 索引
  prompts/cards/README.md    卡片索引
  README.md                  更新 PROMPT_TABLE 标记之间的表格
  templates/                 从 skills/cn-grant-writer/assets/templates/ 同步
  docs/policy-*.md 等         从 skills/cn-grant-compliance/references/ 同步（见 POLICY_FILES）

用法
  python scripts/build_prompts.py           生成全部文件
  python scripts/build_prompts.py --check   只检查生成结果是否最新（CI 使用）
仅依赖 Python 3.8+ 标准库。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FUNDS_DIR = ROOT / "skills" / "cn-grant-writer" / "references" / "funds"
PARTS_DIR = ROOT / "scripts" / "prompt_parts"
TEMPLATES_SRC = ROOT / "skills" / "cn-grant-writer" / "assets" / "templates"
POLICY_DIR = ROOT / "skills" / "cn-grant-compliance" / "references"
POLICY_FILES = ["policy-2027.md", "policy-2026.md", "quota-rules.md"]
PROMPTS = ROOT / "prompts"
CARDS = PROMPTS / "cards"
README = ROOT / "README.md"
LITE_LIMIT = 7500

ORDER = [
    "nsfc-qn-c", "nsfc-mianshang", "nsfc-diqu", "nsfc-qn-ab", "nsfc-zhongdian",
    "nsfc-lianhe", "nsfc-xuesheng", "nssfc", "moe-hss", "provincial-nsf",
    "postdoc", "most-nkrd", "miit-jbgs", "miit-industrial-base",
]
REQUIRED = ("slug", "title", "short", "emoji", "who", "structure", "focus", "version")
LITE_RE = re.compile(r"<!-- lite:start -->(.*?)<!-- lite:end -->", re.S)
TABLE_START, TABLE_END = "<!-- PROMPT_TABLE:START -->", "<!-- PROMPT_TABLE:END -->"
NOTE = "本文件由 scripts/build_prompts.py 自动生成，请修改源文件后重新运行脚本。"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def cell(text: str) -> str:
    return str(text).replace("|", "｜")


def part(name: str) -> str:
    path = PARTS_DIR / f"{name}.md"
    if not path.exists():
        sys.exit(f"缺少公共模块：{path.relative_to(ROOT)}")
    return read(path).strip()


def load_funds() -> list[tuple[dict, str]]:
    funds = []
    for slug in ORDER:
        path = FUNDS_DIR / f"{slug}.md"
        if not path.exists():
            sys.exit(f"缺少口文件：{path.relative_to(ROOT)}")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", read(path), re.S)
        if not m:
            sys.exit(f"{path.name}：缺少 front matter")
        meta: dict[str, str] = {}
        for line in m.group(1).splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                meta[key.strip()] = value.strip()
        missing = [k for k in REQUIRED if not meta.get(k)]
        if missing:
            sys.exit(f"{path.name}：front matter 缺少字段 {missing}")
        if meta["slug"] != slug:
            sys.exit(f"{path.name}：slug 与文件名不一致")
        body = m.group(2).strip()
        if not LITE_RE.search(body):
            sys.exit(f"{path.name}：缺少 <!-- lite:start --> ... <!-- lite:end --> 区块")
        funds.append((meta, body))
    extra = sorted(p.stem for p in FUNDS_DIR.glob("*.md") if p.stem not in ORDER)
    if extra:
        sys.exit(f"这些口文件没有加入 ORDER 列表：{extra}")
    return funds


def lite_of(body: str) -> str:
    return "\n\n".join(s.strip() for s in LITE_RE.findall(body))


def clean(body: str) -> str:
    body = re.sub(r"<!-- lite:(?:start|end) -->\n?", "", body)
    body = re.sub(r"^# .*\n+", "", body, count=1)
    return body.strip()


def demote(md: str, levels: int = 1) -> str:
    out, fenced = [], False
    for line in md.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if not fenced and re.match(r"^#{1,5} ", line):
            line = "#" * levels + line
        out.append(line)
    return "\n".join(out)


def fund_block(meta: dict, md: str) -> str:
    return f"## 本口要点：{meta['title']}（{meta['short']}）\n\n" + demote(md, 1)


def full_prompt(meta: dict, body: str) -> str:
    return "\n\n".join([
        part("role"), part("redlines"), part("year-2027"), fund_block(meta, clean(body)),
        part("workflow"), part("worksheet"), part("frameworks"), part("sections"), part("disciplines"),
        part("humanizer"), part("output"), part("opening"),
    ])


def lite_prompt(meta: dict, body: str) -> str:
    return "\n\n".join([
        part("role-lite"), part("redlines-lite"), fund_block(meta, lite_of(body)),
        part("workflow-lite"), part("output-lite"), part("opening"),
    ])


def universal_prompt(funds: list[tuple[dict, str]]) -> str:
    rows = ["| 类别 | 简称 | 适用对象 | 正文结构 | 评审重心 |", "|---|---|---|---|---|"]
    for meta, _ in funds:
        rows.append("| " + " | ".join(cell(meta[k]) for k in ("title", "short", "who", "structure", "focus")) + " |")
    details = []
    for meta, body in funds:
        lite = re.sub(r"^#{1,6} 速览\s*\n", "", lite_of(body)).strip()
        details.append(f"### {meta['title']}（{meta['short']}）\n\n{lite}")
    return "\n\n".join([
        part("role"), part("redlines"), part("year-2027"), part("router") + "\n\n" + "\n".join(rows),
        "## 各类别要点\n\n" + "\n\n".join(details),
        part("workflow"), part("worksheet"), part("frameworks"), part("sections"), part("disciplines"),
        part("humanizer"), part("output"), part("opening-universal"),
    ])


def fund_page(meta: dict, full: str, lite: str) -> str:
    src = f"skills/cn-grant-writer/references/funds/{meta['slug']}.md"
    return f"""# {meta['emoji']} {meta['title']}

> - **简称**：{meta['short']}
> - **适用对象**：{meta['who']}
> - **正文结构**：{meta['structure']}
> - **评审重心**：{meta['focus']}
> - **规则版本**：{meta['version']}（以当年官方通告、指南和系统内撰写提纲为准）

**用法**：点击代码块右上角的复制按钮，把整段粘贴为对话的第一条消息，再发送你的研究想法或草稿。适用于 DeepSeek、Kimi、豆包、通义千问、智谱清言、腾讯元宝、ChatGPT、Claude、Gemini 等对话模型。

## 完整版（推荐，约 {len(full)} 字）

~~~~text
{full}
~~~~

<details>
<summary><b>精简版</b>（约 {len(lite)} 字，适合 GPTs、扣子等对“人设/指令”有字数上限的平台）</summary>

~~~~text
{lite}
~~~~

</details>

---

{NOTE}规则源文件：[`{src}`](../{src})。返回 [Prompt 索引](README.md)。
"""


def universal_page(funds: list[tuple[dict, str]]) -> str:
    prompt = universal_prompt(funds)
    return f"""# 🧭 通用入口：不确定申请哪一类时用这个

这份 Prompt 包含全部 {len(funds)} 个口的速查，模型会先帮你确认类别，再按对应提纲写作。它比单个口的 Prompt 长；如果平台对长度有限制，请改用对应口的页面（见 [Prompt 索引](README.md)）。

**用法**：复制下方代码块的全部内容，粘贴为对话的第一条消息。

## 通用版（约 {len(prompt)} 字）

~~~~text
{prompt}
~~~~

---

{NOTE}
"""


def prompt_table(funds: list[tuple[dict, str]], prefix: str) -> str:
    lines = [
        "| 资助类别 | 一键复制 | 正文结构 |",
        "|---|---|---|",
        f"| 🧭 不确定选哪个 | [通用入口]({prefix}00-universal.md) | 先帮你确认类别，再按对应提纲写作 |",
    ]
    for meta, _ in funds:
        lines.append(f"| {meta['emoji']} {cell(meta['title'])} | [{cell(meta['short'])}]({prefix}{meta['slug']}.md) | {cell(meta['structure'])} |")
    return "\n".join(lines)


def load_cards() -> list[tuple[str, str, str]]:
    cards = []
    for path in sorted(CARDS.glob("[0-9][0-9]-*.md")):
        text = read(path)
        title = re.search(r"^# (.+)$", text, re.M)
        use = re.search(r"^> 适用：(.+)$", text, re.M)
        cards.append((path.name, title.group(1).strip() if title else path.stem,
                      use.group(1).strip() if use else ""))
    return cards


def cards_table(cards: list[tuple[str, str, str]], prefix: str) -> str:
    lines = ["| 卡片 | 什么时候用 |", "|---|---|"]
    for name, title, use in cards:
        lines.append(f"| [{cell(title)}]({prefix}{name}) | {cell(use)} |")
    return "\n".join(lines)


def prompts_index(funds, cards) -> str:
    return "\n".join([
        "# Prompt 索引", "",
        "复制即用：点开类别 → 复制代码块 → 粘贴为对话的第一条消息。每个页面都有完整版和精简版。", "",
        "## 按口（资助类别）", "", prompt_table(funds, ""), "",
        "## 单任务卡片", "",
        "只想处理申请书的某一部分时，用这些更短的 Prompt。", "",
        cards_table(cards, "cards/"), "",
        "---", "", NOTE,
    ])


def cards_index(cards) -> str:
    return "\n".join([
        "# 单任务卡片", "",
        "每张卡片只做一件事。复制代码块，把【】中的内容换成你的材料，粘贴到任意大模型即可。"
        "需要完整流程时，请使用对应口的 Prompt（见 [Prompt 索引](../README.md)）。", "",
        cards_table(cards, ""), "",
        "---", "", NOTE,
    ])


def templates_index() -> str:
    lines = ["# 申请书骨架模板", "",
             f"> {NOTE}源文件位于 `skills/cn-grant-writer/assets/templates/`。", "",
             "| 文件 | 说明 |", "|---|---|"]
    for src in sorted(TEMPLATES_SRC.glob("*.md")):
        title = re.search(r"^# (.+)$", read(src), re.M)
        lines.append(f"| [{src.name}]({src.name}) | {cell(title.group(1)) if title else ''} |")
    lines += ["", "用法：复制到 Word、WPS 或 LaTeX 中，按【】提示替换内容。系统内的提纲标题和括号说明文字以当年最新版模板为准，不可删改。"]
    return "\n".join(lines)


def build() -> tuple[dict[Path, str], list[tuple[str, int, int]]]:
    funds = load_funds()
    out: dict[Path, str] = {}
    stats = []
    for meta, body in funds:
        full, lite = full_prompt(meta, body), lite_prompt(meta, body)
        if len(lite) > LITE_LIMIT:
            sys.exit(f"{meta['slug']}：精简版 {len(lite)} 字，超过上限 {LITE_LIMIT}")
        out[PROMPTS / f"{meta['slug']}.md"] = fund_page(meta, full, lite)
        stats.append((meta["slug"], len(full), len(lite)))
    out[PROMPTS / "00-universal.md"] = universal_page(funds)
    stats.append(("00-universal", len(universal_prompt(funds)), 0))
    cards = load_cards()
    out[PROMPTS / "README.md"] = prompts_index(funds, cards)
    out[CARDS / "README.md"] = cards_index(cards)
    if README.exists():
        text = read(README)
        if TABLE_START in text and TABLE_END in text:
            pattern = re.compile(re.escape(TABLE_START) + r".*?" + re.escape(TABLE_END), re.S)
            table = prompt_table(funds, "prompts/")
            out[README] = pattern.sub(lambda _m: f"{TABLE_START}\n{table}\n{TABLE_END}", text, count=1)
    for src in sorted(TEMPLATES_SRC.glob("*.md")):
        out[ROOT / "templates" / src.name] = read(src)
    out[ROOT / "templates" / "README.md"] = templates_index()
    for name in POLICY_FILES:
        text = re.sub(r"`python scripts/", "`python skills/cn-grant-compliance/scripts/", read(POLICY_DIR / name))
        out[ROOT / "docs" / name] = f"> {NOTE}源文件：`skills/cn-grant-compliance/references/{name}`。\n\n" + text
    return {p: (c if c.endswith("\n") else c + "\n") for p, c in out.items()}, stats


def main() -> None:
    ap = argparse.ArgumentParser(description="生成可直接粘贴的 Prompt 与同步文件")
    ap.add_argument("--check", action="store_true", help="只检查，不写入")
    args = ap.parse_args()

    outputs, stats = build()
    stale = [p for p, c in outputs.items() if not p.exists() or read(p) != c]
    if args.check:
        if stale:
            print("以下文件不是最新，请运行 python scripts/build_prompts.py：")
            for p in stale:
                print("  -", p.relative_to(ROOT))
            sys.exit(1)
        print(f"✔ {len(outputs)} 个生成文件均为最新")
        return
    for p in stale:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(outputs[p], encoding="utf-8")
    print(f"✔ 更新 {len(stale)} 个文件（共 {len(outputs)} 个生成目标）")
    print("  口 | 完整版字数 | 精简版字数")
    for slug, full_len, lite_len in stats:
        print(f"  {slug} | {full_len} | {lite_len or '-'}")


if __name__ == "__main__":
    main()
