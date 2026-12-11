#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把研究内容结构转换为 Mermaid 技术路线图

用法：
  python roadmap_to_mermaid.py roadmap.json -o roadmap.md     # Markdown（含 mermaid 代码块，GitHub 可直接预览）
  python roadmap_to_mermaid.py roadmap.json -o roadmap.mmd    # 纯 Mermaid 代码
  python roadmap_to_mermaid.py roadmap.json --raw             # 打印到屏幕
  python roadmap_to_mermaid.py roadmap.json --direction LR --palette okabe-ito --raw

输入格式（JSON，示例见 examples/roadmap.json）：
  {
    "title": "技术路线图",
    "question": "关键科学问题……",
    "contents": [
      {"name": "研究内容一：……", "steps": ["步骤1", "步骤2"], "output": "产出……"}
    ],
    "links": [[0, 2]],      # 研究内容一的产出 → 研究内容三（可选，下标从 0 开始）
    "feedback": [[2, 0]],   # 研究内容三 → 研究内容一 的反馈虚线（可选）
    "goal": "研究目标……"
  }
仅依赖 Python 标准库；安装了 PyYAML 时也可读取 .yaml。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def wrap(text: str, width: int = 14) -> str:
    """按字数插入 <br/>，避免节点过宽；不拆开连续的英文和数字。"""
    text = str(text).replace('"', "#quot;").strip()
    out, line, count = [], "", 0
    token = ""
    for ch in text:
        if ch.isascii() and (ch.isalnum() or ch in "-_.%+"):
            token += ch
            continue
        if token:
            line += token
            count += max(1, len(token) // 2)
            token = ""
        line += ch
        count += 1
        if count >= width and ch not in "，。；：、）)":
            out.append(line)
            line, count = "", 0
    line += token
    if line:
        out.append(line)
    return "<br/>".join(out)


def load(path: Path) -> dict:
    if path.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ImportError:
            sys.exit("读取 YAML 需要 PyYAML：pip install pyyaml；或改用 JSON。")
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    return json.loads(path.read_text(encoding="utf-8"))


THEMES = {
    "default": ("fill:#dbeafe,stroke:#1d4ed8,color:#0f172a",
                "fill:#fef9c3,stroke:#a16207,color:#0f172a",
                "fill:#dcfce7,stroke:#15803d,color:#0f172a"),
    "okabe-ito": ("fill:#ffffff,stroke:#0072B2,stroke-width:2px,color:#0f172a",
                  "fill:#ffffff,stroke:#E69F00,stroke-width:2px,color:#0f172a",
                  "fill:#ffffff,stroke:#009E73,stroke-width:2px,color:#0f172a"),
}


def to_mermaid(spec: dict, width: int, direction: str = "TB", palette: str = "default") -> str:
    contents = spec.get("contents") or []
    if not contents:
        sys.exit("contents 不能为空")
    links = [tuple(x) for x in spec.get("links", [])]
    feedback = [tuple(x) for x in spec.get("feedback", [])]
    targets = {j for _, j in links}
    sources = {i for i, _ in links}

    lines = [f"flowchart {direction}"]
    if spec.get("question"):
        lines.append(f'    Q["关键科学问题<br/>{wrap(spec["question"], width)}"]:::q')

    for i, c in enumerate(contents, 1):
        cid = f"C{i}"
        lines.append(f'    subgraph {cid}["{wrap(c.get("name", f"研究内容{i}"), width + 6)}"]')
        lines.append("        direction TB")
        nodes = [f'{cid}S{k}["{wrap(s, width)}"]' for k, s in enumerate(c.get("steps", []), 1)]
        if c.get("output"):
            nodes.append(f'{cid}O["{wrap(c["output"], width)}"]:::o')
        if not nodes:
            nodes = [f'{cid}S1["{wrap(c.get("name", ""), width)}"]']
        lines.append("        " + " --> ".join(nodes))
        lines.append("    end")

    def first(i: int) -> str:
        c = contents[i - 1]
        return f"C{i}S1" if c.get("steps") else f"C{i}O"

    def last(i: int) -> str:
        c = contents[i - 1]
        if c.get("output"):
            return f"C{i}O"
        return f"C{i}S{len(c.get('steps', [])) or 1}"

    if spec.get("question"):
        for i in range(1, len(contents) + 1):
            if (i - 1) not in targets:
                lines.append(f"    Q --> {first(i)}")
    for a, b in links:
        lines.append(f"    {last(a + 1)} --> {first(b + 1)}")
    for a, b in feedback:
        lines.append(f"    {last(a + 1)} -.反馈修正.-> {first(b + 1)}")
    if spec.get("goal"):
        lines.append(f'    G["研究目标<br/>{wrap(spec["goal"], width)}"]:::g')
        for i in range(1, len(contents) + 1):
            if (i - 1) not in sources:
                lines.append(f"    {last(i)} --> G")

    q_style, o_style, g_style = THEMES[palette]
    lines += [f"    classDef q {q_style}", f"    classDef o {o_style}", f"    classDef g {g_style}"]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="研究内容 JSON → Mermaid 技术路线图")
    ap.add_argument("input", help="roadmap.json（或 .yaml）")
    ap.add_argument("-o", "--output", help="输出文件：.md（含代码块）或 .mmd（纯代码）")
    ap.add_argument("--raw", action="store_true", help="只打印 Mermaid 代码")
    ap.add_argument("--width", type=int, default=14, help="节点每行字数，默认 14")
    ap.add_argument("--direction", choices=["TB", "LR"], default="TB", help="TB 自上而下，LR 自左向右")
    ap.add_argument("--palette", choices=["default", "okabe-ito"], default="default", help="节点配色")
    args = ap.parse_args()

    spec = load(Path(args.input))
    code = to_mermaid(spec, args.width, args.direction, args.palette)
    if args.raw or not args.output:
        print(code)
        return
    out = Path(args.output)
    if out.suffix.lower() == ".md":
        title = spec.get("title", "技术路线图")
        out.write_text(f"# {title}\n\n```mermaid\n{code}\n```\n", encoding="utf-8")
    else:
        out.write_text(code + "\n", encoding="utf-8")
    print(f"已生成：{out}")


if __name__ == "__main__":
    main()
