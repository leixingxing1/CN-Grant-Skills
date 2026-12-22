#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
申请书全文一致性检查（启发式工具）

检查内容
  1. 三处复述：研究目标、研究内容、科学问题之间高度相似的句子；
  2. 术语漂移：同一概念的多种叫法（需提供术语表）；
  3. 题目与关键词：是否在摘要和研究内容中得到落实；
  4. 各部分字数与总字数，可设上限（如国社科论证7000字，含表格文字，图片中的文字需另计）。

用法
  python consistency_check.py draft.md
  python consistency_check.py draft.md --terms terms.txt --title "项目题目" --keywords "关键词1,关键词2"
  python consistency_check.py 活页.md --limit 7000
  python consistency_check.py draft.docx --json          # 读取 Word 需 pip install python-docx
术语表格式（每行一个概念）：标准术语=变体1,变体2
仅依赖 Python 3.8+ 标准库。结果只提示可能的问题，需要人工判断。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HEAD_RE = re.compile(
    r"^\s*(?:#{1,6}\s+(?P<a>.+?)|\*\*(?P<b>[^*\n]{2,40})\*\*|"
    r"(?P<c>(?:（[一二三四五六七八九十]+）|[一二三四五六七八九十]+、|\d+(?:\.\d+)*[.、．]\s*)[^\n。！？]{2,40}))\s*$")
ROLES = {"目标": "目标", "研究内容": "内容", "科学问题": "问题"}
SENT_RE = re.compile(r"[^。！？!?；;\n]+[。！？!?；;]?")


def read_text(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    p = Path(path)
    if p.suffix.lower() == ".docx":
        try:
            import docx  # type: ignore
        except ImportError:
            sys.exit("读取 .docx 需要先安装：pip install python-docx")
        return "\n".join(par.text for par in docx.Document(str(p)).paragraphs)
    return p.read_text(encoding="utf-8")


def cjk_len(t: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]|[A-Za-z]+|\d+", t))


def split_sections(text: str) -> list[dict]:
    sections = [{"title": "（开头）", "role": None, "lines": []}]
    for line in text.replace("\r\n", "\n").split("\n"):
        m = HEAD_RE.match(line)
        if m:
            title = next(v for v in m.groupdict().values() if v)
            hits = {r for k, r in ROLES.items() if k in title}
            sections.append({"title": title.strip(), "role": hits.pop() if len(hits) == 1 else None, "lines": []})
        else:
            sections[-1]["lines"].append(line)
    for s in sections:
        s["text"] = "\n".join(s["lines"]).strip()
    return [s for s in sections if s["text"] or s["title"] != "（开头）"]


def bigrams(s: str) -> set:
    s = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def overlaps(sections: list[dict], threshold: float) -> list[dict]:
    pool = []
    for s in sections:
        if s["role"]:
            for m in SENT_RE.finditer(s["text"]):
                t = m.group().strip()
                if len(t) >= 14:
                    pool.append((s["role"], s["title"], t, bigrams(t)))
    out = []
    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            a, b = pool[i], pool[j]
            if a[0] == b[0] or not a[3] or not b[3]:
                continue
            sim = len(a[3] & b[3]) / min(len(a[3]), len(b[3]))
            if sim >= threshold:
                out.append({"similarity": round(sim, 2), "a": f"[{a[1]}] {a[2]}", "b": f"[{b[1]}] {b[2]}"})
    return sorted(out, key=lambda x: -x["similarity"])


def load_terms(path: str) -> dict[str, list[str]]:
    terms = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        std, rest = line.split("=", 1)
        terms[std.strip()] = [v.strip() for v in re.split(r"[,，]", rest) if v.strip()]
    return terms


def check(text: str, terms: dict, title: str, keywords: list[str], limit: int, threshold: float) -> dict:
    sections = split_sections(text)
    body = "\n".join(s["text"] for s in sections)
    total = cjk_len(body)
    drift = []
    for std, variants in terms.items():
        found = {v: body.count(v) for v in variants if v in body}
        if found:
            drift.append({"term": std, "standard_count": body.count(std), "variants": found})
    abstract = next((s["text"] for s in sections if "摘要" in s["title"]), "")
    content = "\n".join(s["text"] for s in sections if s["role"] == "内容")
    keys = [k.strip() for k in keywords if k.strip()]
    coverage = []
    for k in keys:
        coverage.append({"keyword": k, "in_abstract": (k in abstract) if abstract else None,
                         "in_content": (k in content) if content else None, "count": body.count(k)})
    return {
        "total": total, "limit": limit, "over_limit": bool(limit and total > limit),
        "sections": [{"title": s["title"], "role": s["role"], "chars": cjk_len(s["text"])} for s in sections],
        "overlaps": overlaps(sections, threshold), "drift": drift,
        "title": title, "coverage": coverage,
    }


def to_markdown(r: dict, label: str) -> str:
    yn = {True: "是", False: "**否**", None: "未找到对应部分"}
    lines = ["# 全文一致性检查", "", f"- 文本：{label}　总字数（汉字、英文词、数字各计1）：{r['total']}"
             + (f"　上限：{r['limit']}　{'**超出 ' + str(r['total'] - r['limit']) + ' 字**' if r['over_limit'] else '未超'}" if r["limit"] else ""),
             "- 说明：启发式检查，只提示可能的问题；表格文字已计入，图片中的文字需自行计算。", "",
             "## 各部分字数", "", "| 部分 | 识别为 | 字数 |", "|---|---|---|"]
    for s in r["sections"]:
        lines.append(f"| {s['title']} | {s['role'] or '—'} | {s['chars']} |")
    lines += ["", "## 三处复述（目标、内容、问题之间的相似句）", ""]
    if r["overlaps"]:
        lines += ["| 相似度 | 句子一 | 句子二 |", "|---|---|---|"]
        for o in r["overlaps"][:15]:
            lines.append(f"| {o['similarity']} | {o['a'].replace('|', '｜')} | {o['b'].replace('|', '｜')} |")
        lines += ["", "处理：目标写“要达成什么认识或产出”，内容写“做什么”，问题写“不知道什么”，删去重复的表述。"]
    else:
        lines.append("未发现高度相似的句子（或未识别到这几个部分）。")
    if r["drift"]:
        lines += ["", "## 术语漂移", "", "| 标准术语 | 标准用法次数 | 需要统一的变体 |", "|---|---|---|"]
        for d in r["drift"]:
            lines.append(f"| {d['term']} | {d['standard_count']} | {'、'.join(f'{k}（{v}次）' for k, v in d['variants'].items())} |")
    if r["coverage"]:
        lines += ["", "## 关键词落实", "", "| 关键词 | 出现在摘要 | 出现在研究内容 | 全文次数 |", "|---|---|---|---|"]
        for c in r["coverage"]:
            lines.append(f"| {c['keyword']} | {yn[c['in_abstract']]} | {yn[c['in_content']]} | {c['count']} |")
        lines += ["", "题目和关键词中的概念，应在摘要和研究内容中都得到落实。"]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="申请书全文一致性检查")
    ap.add_argument("file", help="文本或 docx 文件；- 表示标准输入")
    ap.add_argument("--terms", help="术语表文件，每行：标准术语=变体1,变体2")
    ap.add_argument("--title", default="", help="项目题目")
    ap.add_argument("--keywords", default="", help="关键词，用逗号分隔")
    ap.add_argument("--limit", type=int, default=0, help="总字数上限，如国社科 7000")
    ap.add_argument("--threshold", type=float, default=0.6, help="复述相似度阈值，默认0.6")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    terms = load_terms(args.terms) if args.terms else {}
    keywords = re.split(r"[,，;；]", args.keywords) if args.keywords else []
    if args.title and not keywords:
        keywords = [args.title]
    r = check(read_text(args.file), terms, args.title, keywords, args.limit, args.threshold)
    print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else to_markdown(r, args.file))


if __name__ == "__main__":
    main()
