#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
同类已立项项目分析（只处理你提供的数据，不联网）

输入 CSV，表头至少有 title，可选 year、code、keywords、org。数据由你从公开平台检索后整理，
例如 kd.nsfc.cn（国家自然科学基金）或 skygb.people.com.cn（国家社科基金）。

用法
  python landscape.py funded.csv --title "我的题目"
  python landscape.py funded.csv --title "我的题目" --top 15 --json
输出：按年份、代码的数量，标题高频词，与你的题目最相似的项目。
相似度按标题的二字组加权计算（少见的字组权重更高），只用来提示“先看哪几项”，不能代替阅读原文。
仅依赖 Python 3.8+ 标准库。
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

STOP = set("研究 机制 机理 及其 基于 影响 作用 调控 分析 应用 方法 模型 理论 关键 技术 问题 系统 特征 规律 过程 构建 中的 下的 与其 对其 以及".split())
ALIAS = {"title": ("title", "项目名称", "题目", "名称"), "year": ("year", "年份", "立项年度", "批准年份"),
         "code": ("code", "申请代码", "学科", "代码"), "keywords": ("keywords", "关键词"), "org": ("org", "依托单位", "单位")}


def load(path: str) -> list[dict]:
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "gb18030"):
        try:
            text = raw.decode(enc); break
        except UnicodeDecodeError:
            continue
    else:
        sys.exit("无法识别文件编码，请另存为 UTF-8 的 CSV")
    rows = list(csv.DictReader(text.splitlines()))
    if not rows:
        sys.exit("CSV 没有数据行")
    head = {h.strip().lower(): h for h in rows[0]}
    col = {k: next((head[a.lower()] for a in names if a.lower() in head), None) for k, names in ALIAS.items()}
    if not col["title"]:
        sys.exit("CSV 需要 title（或“项目名称”）一列")
    return [{k: (r.get(c) or "").strip() if c else "" for k, c in col.items()} for r in rows if (r.get(col["title"]) or "").strip()]


def grams(s: str) -> set:
    s = re.sub(r"[（(][^）)]*[）)]", "", s)
    s = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def terms(titles: list[str], n: int) -> list[tuple[str, int]]:
    c = Counter()
    for t in titles:
        t = re.sub(r"[（(][^）)]*[）)]", "", t)
        seen = set()
        for seg in re.findall(r"[\u4e00-\u9fff]+", t):
            for size in range(8, 1, -1):
                for i in range(len(seg) - size + 1):
                    w = seg[i:i + size]
                    if w not in STOP and not any(x in w for x in ("的", "与", "及", "和", "对", "中", "基于")):
                        seen.add(w)
        c.update(seen)
    out = []
    for w, k in sorted(c.items(), key=lambda x: (-x[1], -len(x[0]))):
        if k < 2 or any(w in o and k <= ko for o, ko in out):
            continue
        out.append((w, k))
        if len(out) >= n:
            break
    return out


def analyze(rows: list[dict], title: str, top: int) -> dict:
    # 越少见的字组权重越高：两个题目都含“弛豫电压”，比都含“锂离子电池”更说明问题
    mine, all_g = grams(title), [grams(r["title"]) for r in rows]
    df = Counter(x for g in all_g for x in g)
    w = {x: math.log((len(rows) + 1) / (df[x] + 1)) + 0.2 for x in mine}
    base = sum(w[x] for x in mine if df[x]) or 1.0
    near = [(round(sum(w[x] for x in mine & g) / base, 2), r) for g, r in zip(all_g, rows) if mine and g]
    near.sort(key=lambda x: -x[0])
    years = Counter(r["year"][:4] for r in rows if re.match(r"\d{4}", r["year"]))
    codes = Counter(r["code"] for r in rows if r["code"])
    ys = sorted(years)
    trend = ""
    if len(ys) >= 6:
        a, b = sum(years[y] for y in ys[-6:-3]), sum(years[y] for y in ys[-3:])
        trend = f"最近三年 {b} 项，前三年 {a} 项"
    return {"total": len(rows), "years": sorted(years.items()), "codes": codes.most_common(8), "trend": trend,
            "terms": terms([r["title"] for r in rows], 15),
            "nearest": [{"similarity": s, **r} for s, r in near[:top]]}


def to_md(r: dict, title: str) -> str:
    L = ["# 同类已立项项目分析", "", f"- 我的题目：{title or '（未提供）'}", f"- 数据：{r['total']} 项（由申请人检索提供）"]
    if r["trend"]:
        L.append(f"- 走势：{r['trend']}")
    if r["years"]:
        L += ["", "## 按年份", "", "| 年份 | 数量 |", "|---|---|"] + [f"| {y} | {n} |" for y, n in r["years"]]
    if r["codes"]:
        L += ["", "## 按申请代码", "", "| 代码 | 数量 |", "|---|---|"] + [f"| {c} | {n} |" for c, n in r["codes"]]
    if r["terms"]:
        L += ["", "## 标题高频词", "", "、".join(f"{w}（{n}）" for w, n in r["terms"])]
    if r["nearest"] and title:
        L += ["", "## 与我的题目最相似", "", "| 相似度 | 年份 | 代码 | 题目 |", "|---|---|---|---|"]
        L += [f"| {x['similarity']} | {x['year'] or '—'} | {x['code'] or '—'} | {x['title'].replace('|', '｜')} |" for x in r["nearest"]]
        s = r["nearest"][0]["similarity"]
        L += ["", "先读相似度最高的几项的摘要和结题报告，再填“最接近工作对照表”。" + ("最高相似度较高，要优先确认对方是否已经回答了你的问题。" if s >= 0.5 else "")]
    L += ["", "说明：相似度是在这批数据内的相对值，只比较标题用字，用来决定先看哪几项；是否真的重复，以原文内容为准。"]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser(description="同类已立项项目分析")
    ap.add_argument("csv"); ap.add_argument("--title", default="")
    ap.add_argument("--top", type=int, default=10); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = analyze(load(a.csv), a.title, a.top)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else to_md(r, a.title))


if __name__ == "__main__":
    main()
