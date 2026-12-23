#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新旧两版申请书对比：改动落在哪里，是不是换皮重投

用法
  python diff_proposals.py 旧版.md 新版.md
  python diff_proposals.py 旧版.docx 新版.docx --json      # 读取 Word 需 pip install python-docx
输出：各部分沿用旧句的比例、新增的数字与引用、题目相似度、答复腔残留。
沿用比例按句子的二字组相似度计算（默认0.8以上算沿用）。只是提示，实质改动要由人判断。
仅依赖 Python 3.8+ 标准库。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HEAD = re.compile(r"^\s*(?:#{1,6}\s+(.+?)|\*\*([^*\n]{2,40})\*\*|((?:（[一二三四五六七八九十]+）|[一二三四五六七八九十]+、|\d+(?:\.\d+)*[.、．]\s*)[^\n。！？]{2,40}))\s*$")
SENT = re.compile(r"[^。！？!?；;\n]+[。！？!?；;]?")
KEY = (("题目", ("题目", "项目名称")), ("摘要", ("摘要",)), ("立项依据", ("立项依据", "选题依据", "研究现状")),
       ("科学问题与目标", ("科学问题", "研究目标")), ("研究内容", ("研究内容",)), ("研究方案", ("方案", "技术路线", "研究方法", "可行性")),
       ("创新", ("创新",)), ("研究基础", ("研究基础", "工作基础", "工作条件")))
REPLY = re.compile(r"(?:针对|根据|按照)(?:上一轮|上次|去年|评审|专家|审稿)[^。！？\n]{0,12}(?:意见|建议|问题|要求)|需要(?:特别)?说明的是|(?:本版|本次修改|此次修改)(?:已|新增|补充|删除|调整)")


def read(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".docx":
        try:
            import docx  # type: ignore
        except ImportError:
            sys.exit("读取 .docx 需要先安装：pip install python-docx")
        return "\n".join(x.text for x in docx.Document(str(p)).paragraphs)
    return p.read_text(encoding="utf-8")


def bucket(title: str) -> str:
    for name, keys in KEY:
        if any(k in title for k in keys):
            return name
    return "其他"


def sections(text: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}; cur = "其他"
    for line in text.replace("\r\n", "\n").split("\n"):
        m = HEAD.match(line)
        if m:
            b = bucket(next(x for x in m.groups() if x))
            cur = b if b != "其他" or line.lstrip().startswith("#") else cur
            continue
        out.setdefault(cur, []).extend(s.strip() for s in SENT.findall(line) if len(s.strip()) >= 10 or cur == "题目")
    return out


def grams(s: str) -> set:
    s = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def sim(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def compare(old: str, new: str, th: float) -> dict:
    so, sn = sections(old), sections(new)
    pool = [grams(s) for v in so.values() for s in v]
    rows, kept_all, n_all = [], 0, 0
    for name in [k for k, _ in KEY] + ["其他"]:
        sents = sn.get(name, [])
        if not sents or name == "题目":
            continue
        kept = sum(1 for s in sents if any(sim(grams(s), g) >= th for g in pool))
        rows.append({"section": name, "sentences": len(sents), "kept": kept, "ratio": round(kept / len(sents), 2)})
        kept_all += kept; n_all += len(sents)
    num = lambda t: set(re.findall(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?%?", re.sub(r"\[[\d,，\-–\s]+\]", "", t)))
    cite = lambda t: set(re.findall(r"\[[\d,，\-–\s]+\]", t))
    ot, nt = " ".join(so.get("题目", [])), " ".join(sn.get("题目", []))
    return {"rows": rows, "overall": round(kept_all / n_all, 2) if n_all else 0.0,
            "new_numbers": sorted(num(new) - num(old))[:30], "new_citations": len(cite(new) - cite(old)),
            "title_old": ot, "title_new": nt, "title_similarity": round(sim(grams(ot), grams(nt)), 2) if ot and nt else None,
            "reply_tone": [m.group() for m in REPLY.finditer(new)][:10]}


def to_md(r: dict) -> str:
    core = [x["ratio"] for x in r["rows"] if x["section"] in ("科学问题与目标", "研究内容", "研究方案")]
    L = ["# 新旧两版对比", "", f"- 新版沿用旧句的比例：**{r['overall']:.0%}**"]
    if r["title_similarity"] is not None:
        L.append(f"- 题目相似度：{r['title_similarity']}（旧：{r['title_old']}；新：{r['title_new']}）")
    L += [f"- 新出现的数字：{'、'.join(r['new_numbers']) or '无'}", f"- 新增引用标记：{r['new_citations']} 处", "",
          "| 部分 | 句数 | 沿用旧句 | 比例 |", "|---|---|---|---|"]
    L += [f"| {x['section']} | {x['sentences']} | {x['kept']} | {x['ratio']:.0%} |" for x in r["rows"]]
    L.append("")
    if core and min(core) >= 0.7 and not r["new_numbers"]:
        L.append("**提示：很像换皮重投。** 问题、内容和方案大多沿用旧句，也没有新数据。先回到 rewrite-plan.md，落实至少一项实质改动。")
    elif core and sum(core) / len(core) >= 0.6:
        L.append("提示：核心部分沿用较多。确认题目、问题或证据中至少有一项发生了实质变化。")
    else:
        L.append("核心部分改动较大。再确认每条共识意见都能在新版中找到对应内容。")
    if r["reply_tone"]:
        L += ["", f"发现答复腔 {len(r['reply_tone'])} 处：{'；'.join(r['reply_tone'])}。改成内容本身，不要写给上一轮评审看。"]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser(description="新旧两版申请书对比")
    ap.add_argument("old"); ap.add_argument("new")
    ap.add_argument("--threshold", type=float, default=0.8); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = compare(read(a.old), read(a.new), a.threshold)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else to_md(r))


if __name__ == "__main__":
    main()
