#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中文学术／基金文本“模板腔”自检（启发式工具，不是AI检测器）

它统计宏大开场、空泛意义句、无源断言、夸大用语、对比套话、连接词堆砌等模式的
出现次数和密度，列出问题句，并给出一个 0–100 的“模板腔指数”。
指数只适合用来比较同一篇文本修改前后的变化，不代表任何检测平台的结果。

用法：
  python ai_tells_check.py draft.md                 # 输出 Markdown 报告
  python ai_tells_check.py draft.md --json          # 输出 JSON
  python ai_tells_check.py before.md after.md       # 对比修改前后
  python ai_tells_check.py draft.docx --top 30      # 读取 Word 需 pip install python-docx
  cat draft.txt | python ai_tells_check.py -        # 从标准输入读取

模式编号与 references/patterns.md 一致。仅依赖 Python 3.8+ 标准库。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from pathlib import Path

# (编号, 名称, 权重, 正则列表, 改写建议)
PATTERNS = [
    ("A1", "宏大开场", 3, [
        r"随着[^。！？；\n]{0,30}?的?(?:快速|迅速|不断|飞速|蓬勃|深入|持续)?发展",
        r"在[^。！？；\n]{0,25}?的?(?:背景|形势|浪潮|时代|大环境)下",
        r"近年来[，,]?[^。！？；\n]{0,30}?(?:日益|越来越|不断|愈发|逐渐)",
    ], "删除铺垫，第一句直接给出具体对象、数据或反常现象。"),
    ("A2", "空泛意义句", 3, [
        r"具有(?:十分|非常|极其|极为)?重要的?(?:理论|现实|科学|学术|应用|实践)?(?:意义|价值)",
        r"为[^。！？；\n]{0,30}?提供(?:了)?(?:重要的?|有力的?|坚实的?)?(?:理论|科学|技术|决策)?(?:依据|支撑|指导|参考|基础|借鉴)",
        r"奠定(?:了)?(?:坚实|重要|良好)?的?基础",
        r"具有广阔的?(?:应用)?前景",
    ], "意义只在结尾写一次，并说清对谁、解决什么、改变什么。"),
    ("A3", "无源断言", 3, [
        r"(?:大量研究|已有研究|相关研究|有研究|多项研究|诸多研究|研究)(?:均)?(?:表明|显示|证实|发现|指出)",
        r"(?:有|部分|许多|不少|诸多|众多)学者(?:指出|认为|提出|发现)",
    ], "补上具体文献编号；找不到出处就改为作者判断并标【待核】。"),
    ("A4", "夸大用语", 3, [
        r"首次", r"填补[^。！？；\n]{0,8}?空白", r"国际(?:领先|先进|一流)水平",
        r"颠覆性", r"彻底解决", r"革命性",
    ], "改为可验证的比较：与谁相比、在什么条件下、差异多大。"),
    ("A6", "万能总结", 2, [
        r"综上所述", r"总而言之", r"由此可见", r"总的来说", r"简而言之",
    ], "删除对前文的重复；需要收束时写一句新的推论。"),
    ("B2", "序列词堆叠", 1, [
        r"首先[，,]", r"其次[，,]", r"再次[，,]", r"最后[，,]",
    ], "用因果、递进等逻辑关系组织，或改成有实质差别的条目。"),
    ("C1", "对比套话", 2, [
        r"不是[^。！？；\n]{1,30}?而是", r"不仅[^。！？；\n]{1,30}?(?:更|而且|还|也)",
        r"不再是[^。！？；\n]{1,30}?而是",
    ], "直接陈述结论；确需对比时写清对比的两方。"),
    ("C2", "强行三连", 2, [
        r"[\u4e00-\u9fff]{1,4}性、[\u4e00-\u9fff]{1,4}性(?:和|与|及|、)[\u4e00-\u9fff]{1,4}性",
        r"[\u4e00-\u9fff]{2}化、[\u4e00-\u9fff]{2}化(?:和|与|及|、)[\u4e00-\u9fff]{2}化",
    ], "保留有实质区分的一项，或展开为具体内容。"),
    ("C3", "破折号", 1, [r"——"], "改为逗号、括号或独立句子。"),
    ("C5", "通过／基于套句", 1, [
        r"通过[^。！？；\n]{2,40}?(?:实现|达到|完成)",
        r"基于[^。！？；\n]{2,30}?(?:构建|建立|提出|开发)",
    ], "换成具体动作和对象，避免同一套句反复出现。"),
    ("D1", "连接词堆砌", 1, [
        r"此外", r"与此同时", r"值得注意的是", r"不难发现", r"另一方面",
        r"进一步地", r"更为重要的是",
    ], "数量减半，用逻辑本身衔接。"),
    ("D2", "营销热词", 2, [
        r"赋能", r"助力", r"抓手", r"闭环", r"打通", r"全方位", r"多维度",
        r"深度融合", r"全链条", r"新范式", r"一站式",
    ], "换成具体的技术或管理动作。"),
    ("D3", "空泛副词", 1, [
        r"深入(?:地)?(?:研究|探讨|分析|开展|探索|挖掘)",
        r"系统(?:地)?(?:研究|探讨|分析|开展|梳理)",
        r"全面(?:地)?(?:研究|提升|分析|推进)",
        r"显著(?:地)?(?:提升|提高|改善)",
        r"极大(?:地)?(?:提升|促进|推动|提高)",
    ], "删除副词，或给出量化依据。"),
    ("D5", "书面腔连用", 1, [r"旨在", r"致力于", r"从而", r"进而"],
     "减少到必要处。"),
    ("E1", "创新点写成工作量", 2, [
        r"系统(?:地)?研究了", r"全面(?:地)?分析了", r"深入(?:地)?探讨了",
    ], "按“已有做法—局限—本项目做法—可检验差异”重写。"),
    ("E2", "科学问题写成技术任务", 2, [r"如何(?:构建|实现|设计|开发|研制)"],
     "改为机制、规律、关系或条件层面的问题。"),
    ("E5", "可行性套话", 2, [
        r"(?:扎实|坚实)的?(?:理论|研究)?基础", r"丰富的?(?:研究|实践|工作)?经验", r"结构合理",
    ], "换成与研究内容对应的具体证据（图、数据、平台）。"),
]

EXTRA_ADVICE = {
    "B3": ("段尾口号", "删除，或换成这一段推出的具体结论。"),
    "C4": ("句长均匀", "短句下判断，长句承载机制与条件，让节奏有变化。"),
}

CITATION_RE = re.compile(
    r"\[\s*\d+(?:\s*[,，\-–~]\s*\d+)*\s*\]"      # [1] [1,2] [3-5]
    r"|[（(][^）)]{0,40}?\d{4}[a-z]?[）)]"          # （张三, 2023） (Smith et al., 2021)
    r"|等人?[（(]?\d{4}"                            # 李四等(2020)
)
SENT_SPLIT_RE = re.compile(r"(?<=[。！？；!?;])|\n")
SKIP_PREFIX_FOR_A3 = ("本", "期", "们", "该")  # 本研究发现、前期研究发现、我们研究发现

LEVELS = [(20, "清爽"), (40, "轻度"), (60, "中度"), (101, "明显")]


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
    return p.read_text(encoding="utf-8", errors="ignore")


def clean_markdown(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)          # 代码块
    text = re.sub(r"~~~.*?~~~", "", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)           # 图片
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)       # 链接保留文字
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.M)  # 标题符号
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)            # 引用
    text = re.sub(r"^\s*\|?\s*:?-{3,}.*$", "", text, flags=re.M)  # 表格分隔线
    text = text.replace("|", "，")
    text = re.sub(r"[*_`]+", "", text)
    return text


def count_chars(text: str) -> int:
    return len(re.sub(r"\s", "", text))


def split_sentences(text: str) -> list[str]:
    parts = [s.strip() for s in SENT_SPLIT_RE.split(text)]
    return [s for s in parts if len(re.findall(r"[\u4e00-\u9fffA-Za-z]", s)) >= 4]


def split_paragraphs(text: str) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n", text)]
    return [p for p in paras if count_chars(p) >= 20]


def find_hits(sentence: str) -> list[str]:
    ids = []
    for pid, _name, _w, regexes, _adv in PATTERNS:
        for rx in regexes:
            for m in re.finditer(rx, sentence):
                if pid == "A3":
                    before = sentence[max(0, m.start() - 2):m.start()]
                    if any(ch in before for ch in SKIP_PREFIX_FOR_A3):
                        continue
                    if CITATION_RE.search(sentence):
                        continue
                ids.append(pid)
    return ids


def analyze(raw: str, top: int = 20) -> dict:
    text = clean_markdown(raw)
    chars = max(count_chars(text), 1)
    sentences = split_sentences(text)

    counts = {pid: 0 for pid, *_ in PATTERNS}
    examples: dict[str, str] = {}
    flagged = []
    for s in sentences:
        hits = find_hits(s)
        for h in hits:
            counts[h] += 1
            examples.setdefault(h, s[:60])
        if hits:
            flagged.append({"ids": sorted(set(hits)), "sentence": s})

    # B3：段尾口号
    a2_regexes = next(p for p in PATTERNS if p[0] == "A2")[3]
    b3 = 0
    for para in split_paragraphs(text):
        sents = split_sentences(para)
        if sents and any(re.search(rx, sents[-1]) for rx in a2_regexes):
            b3 += 1
            examples.setdefault("B3", sents[-1][:60])
    counts["B3"] = b3

    # C4：句长均匀
    lengths = [count_chars(s) for s in sentences]
    mean = statistics.mean(lengths) if lengths else 0.0
    stdev = statistics.pstdev(lengths) if len(lengths) > 1 else 0.0
    cv = (stdev / mean) if mean else 0.0
    uniform = len(lengths) >= 8 and cv < 0.35
    counts["C4"] = 1 if uniform else 0

    weights = {pid: w for pid, _n, w, *_ in PATTERNS}
    weights.update({"B3": 2, "C4": 0})
    raw_density = sum(weights[k] * v for k, v in counts.items()) / (chars / 1000)
    score = 100 * (1 - math.exp(-raw_density / 25))
    if uniform:
        score = min(100.0, score + 8)
    level = next(name for bound, name in LEVELS if score < bound)

    flagged.sort(key=lambda x: -len(x["ids"]))
    return {
        "chars": chars,
        "sentences": len(sentences),
        "score": round(score, 1),
        "level": level,
        "sentence_length": {"mean": round(mean, 1), "stdev": round(stdev, 1),
                            "cv": round(cv, 2), "uniform": uniform},
        "counts": counts,
        "per_1000": {k: round(v / (chars / 1000), 2) for k, v in counts.items()},
        "examples": examples,
        "flagged": flagged[:top],
    }


def name_of(pid: str) -> str:
    for p in PATTERNS:
        if p[0] == pid:
            return p[1]
    return EXTRA_ADVICE.get(pid, (pid, ""))[0]


def advice_of(pid: str) -> str:
    for p in PATTERNS:
        if p[0] == pid:
            return p[4]
    return EXTRA_ADVICE.get(pid, ("", ""))[1]


def to_markdown(r: dict, label: str) -> str:
    lines = [
        "# 模板腔自检报告",
        "",
        f"- 文本：{label}　字数：{r['chars']}　句数：{r['sentences']}",
        f"- 模板腔指数：**{r['score']} / 100（{r['level']}）**",
        "- 说明：本指数是启发式统计，只适合比较同一文本修改前后的变化，不代表任何AI检测平台的结果。",
        "",
        "## 各模式命中",
        "",
        "| 编号 | 模式 | 命中 | 每千字 | 示例 |",
        "|---|---|---|---|---|",
    ]
    for pid, cnt in sorted(r["counts"].items(), key=lambda kv: (-kv[1], kv[0])):
        if cnt:
            ex = r["examples"].get(pid, "").replace("|", "｜")
            lines.append(f"| {pid} | {name_of(pid)} | {cnt} | {r['per_1000'][pid]} | {ex} |")
    sl = r["sentence_length"]
    lines += [
        "",
        "## 句长",
        "",
        f"平均 {sl['mean']} 字，标准差 {sl['stdev']}，变异系数 {sl['cv']}"
        + ("（句长过于均匀，建议长短交错）" if sl["uniform"] else ""),
        "",
        f"## 问题句（前 {len(r['flagged'])} 条）",
        "",
    ]
    for i, f in enumerate(r["flagged"], 1):
        lines.append(f"{i}. 〔{','.join(f['ids'])}〕{f['sentence']}")
    hit_ids = [k for k, v in r["counts"].items() if v]
    if hit_ids:
        lines += ["", "## 改写建议", ""]
        for pid in sorted(hit_ids):
            lines.append(f"- **{pid} {name_of(pid)}**：{advice_of(pid)}")
        lines.append("- 完整规则与示例见 references/patterns.md、references/examples.md。")
    return "\n".join(lines)


def compare_markdown(a: dict, b: dict, la: str, lb: str) -> str:
    lines = [
        "# 修改前后对比",
        "",
        "| 指标 | 修改前 | 修改后 |",
        "|---|---|---|",
        f"| 文本 | {la} | {lb} |",
        f"| 字数 | {a['chars']} | {b['chars']} |",
        f"| 模板腔指数 | {a['score']}（{a['level']}） | {b['score']}（{b['level']}） |",
        f"| 句长变异系数 | {a['sentence_length']['cv']} | {b['sentence_length']['cv']} |",
    ]
    for pid in sorted(set(a["counts"]) | set(b["counts"])):
        ca, cb = a["counts"].get(pid, 0), b["counts"].get(pid, 0)
        if ca or cb:
            lines.append(f"| {pid} {name_of(pid)} | {ca} | {cb} |")
    lines.append("")
    lines.append("说明：指数下降说明套话模式减少；请同时人工核对数字、引用和结论强度没有被改动。")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="中文学术/基金文本模板腔自检（非AI检测器）")
    ap.add_argument("files", nargs="+", help="一个文件做自检，两个文件做修改前后对比；'-' 表示标准输入")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--top", type=int, default=20, help="列出的问题句条数")
    args = ap.parse_args()

    if len(args.files) > 2:
        sys.exit("最多两个文件：修改前、修改后。")
    results = [analyze(read_text(f), args.top) for f in args.files]

    if args.json:
        payload = results[0] if len(results) == 1 else {"before": results[0], "after": results[1]}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif len(results) == 1:
        print(to_markdown(results[0], args.files[0]))
    else:
        print(compare_markdown(results[0], results[1], args.files[0], args.files[1]))


if __name__ == "__main__":
    main()
