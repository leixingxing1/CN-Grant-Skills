#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中文学术／基金文本“模板腔”自检与保真核对（启发式工具，不是AI检测器）

功能
  1. 统计可自动识别的模式（A–H组，编号与 references/patterns.md 一致）的次数与密度，列出问题句；
  2. 统计限定语、强化语和自我提及，辅助“措辞校准”；
  3. 统计句长分布，提示句长过于均匀；
  4. 对比修改前后：模板腔指数变化，以及数字、引用标记、【待核】标记的保真核对。
指数只适合比较同一文本修改前后的变化，不代表任何检测平台的结果。
需要语义判断的模式（如 E3 三处复述、F6 长定语、H8 范围放大）不做自动识别。

用法
  python ai_tells_check.py draft.md                 # Markdown 报告
  python ai_tells_check.py draft.md --json          # JSON
  python ai_tells_check.py before.md after.md       # 修改前后对比（含保真核对）
  python ai_tells_check.py draft.docx --top 30      # 读取 Word 需 pip install python-docx
  cat draft.txt | python ai_tells_check.py -        # 从标准输入读取
仅依赖 Python 3.8+ 标准库。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from collections import Counter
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
    ("F1", "万能动词“进行”", 1, [
        r"进行(?:了)?[^。！？；\n]{0,12}?(?:研究|分析|探讨|表征|测试|评价|优化|处理|调查|验证)",
    ], "改用实义动词，如“分析了”“表征了”。"),
    ("F2", "“的”字叠用", 1, [
        r"的[^。！？；，、\n的]{1,8}的[^。！？；，、\n的]{1,8}的",
    ], "拆句，或删去可以省略的“的”。"),
    ("F3", "“对于……而言”", 1, [r"对于?[^。！？；\n]{1,20}?(?:来说|而言)"],
     "把对象直接作主语。"),
    ("F4", "“被”字滥用", 1, [r"被(?:广泛地?)?(?:应用|认为|证明|证实|用于|视为|称为|报道)"],
     "改为主动或无标记被动；“被认为”要说明谁认为并附引用。"),
    ("F5", "冗余量词", 1, [r"(?:一个|一种|一系列)(?:重要|有效|新型|关键|全新|优异|显著|系统)的?"],
     "删去不承载信息的量词。"),
    ("G1", "过度强化", 2, [
        r"充分(?:证明|说明|表明)", r"毋庸置疑", r"显而易见", r"必然(?:会|导致|带来)", r"无可争议",
    ], "按证据强度降低措辞。"),
    ("D6", "助手腔残留", 3, [
        r"以下(?:是|为)(?:为您|根据您|您|我为)", r"希望[^。！？\n]{0,10}对(?:您|你)有(?:所)?帮助",
        r"如(?:果)?(?:您|你)?(?:需要|有)[^。！？\n]{0,14}(?:请|欢迎|可以)(?:随时)?(?:告诉|告知|联系)",
        r"仅供参考", r"作为(?:一个|一名)?(?:AI|人工智能|大?语言模型)",
    ], "直接删除；粘贴任何模型输出后先查这一条。"),
    ("H1", "万能备选", 2, [
        r"(?:若|如果|倘若)[^。！？；\n]{0,30}?(?:不理想|不成功|不可行|未达|无法|不佳|失败)[^。！？；\n]{0,20}?(?:将|则|可)?(?:采用|改用|调整|更换|尝试)",
    ], "只在真正的高风险环节保留一条备选，并写明触发条件（指标和阈值）。"),
    ("H3", "预设失败", 2, [
        r"受限于", r"由于(?:条件|时间|经费|样本量?)(?:所)?限", r"难以(?:全面|完全|充分)", r"不可能涵盖",
    ], "改写为研究边界：说明适用范围和后续验证路径。"),
    ("H4", "责任外推", 2, [
        r"(?:根据|视)(?:实际情况|实验进展|具体情况|研究进展)(?:而定|确定|调整)",
        r"后续(?:将)?进一步(?:优化|完善|确定)", r"届时(?:再)?(?:确定|调整)",
    ], "现在就给出参数和判据，或写明依据什么、何时确定。"),
    ("H5", "引用挡箭牌", 1, [
        r"大量研究表明", r"众多学者(?:认为|指出)", r"普遍认为", r"\[\s*\d+(?:\s*[,，]\s*\d+){3,}\s*\]",
    ], "常识不引用；关键判断引用1–2篇最有代表性的。"),
    ("H9", "答复腔", 2, [
        r"(?:针对|根据|按照)(?:上一轮|上次|评审|专家|审稿)[^。！？\n]{0,12}(?:意见|建议|问题|要求)",
        r"(?:本版|本次修改|此次修改)(?:已|新增|补充|删除|调整)",
        r"(?:可能|或许)有(?:人|专家|读者)(?:会)?(?:质疑|认为|提出)", r"需要(?:特别)?说明的是",
    ], "把回应写成内容本身；修改说明只留在修改日志里。"),
    ("H7", "创新点自我降级", 2, [
        r"(?:具有|有)(?:一定的?)(?:创新性|新意|价值)", r"探索性地(?:开展|研究|尝试)",
        r"有望成为[^。！？；\n]{0,20}?(?:新的)?(?:方向|手段|工具)",
    ], "用陈述句写出可检验的差异；证据不足时写“本项目将检验……”。"),
]

EXTRA_ADVICE = {
    "B3": ("段尾口号", "删除，或换成这一段推出的具体结论。"),
    "C4": ("句长均匀", "短句下判断，长句承载机制与条件，让节奏有变化。"),
    "G2": ("证据与措辞错配", "预实验、单项研究的结论改为“初步观察到”“提示”，并写明样本量或来源。"),
    "G3": ("自我提及混乱", "研究计划用“本项目”，人用“申请人”或“课题组”，已完成工作用“前期研究”，全文一致。"),
    "H2": ("层层限定", "同一句中保留一个最准确的限定词；有证据的直接陈述。"),
    "H6": ("重复合规声明", "伦理、安全、合规各写一处，不要在全文重复。"),
}
EXTRA_WEIGHTS = {"B3": 2, "C4": 0, "G2": 2, "G3": 1, "H2": 2, "H6": 1}

HEDGES = ("可能", "或许", "也许", "初步", "提示", "推测", "有望", "似乎", "倾向于", "在一定程度上")
HEDGE_RE = re.compile("|".join(("可能", "或许", "也许", "大致", "有望", "似乎", "倾向于", "在一定程度上", "一定程度上")))
COMPLIANCE_RE = re.compile(r"严格遵守[^。！？；\n]{0,15}规定|已通过伦理审查|符合(?:相关)?伦理要求|保证(?:数据|材料)真实")
BOOSTERS = ("证实", "证明", "显然", "必然", "充分", "毋庸置疑", "无疑", "确证", "彻底")
SELF_MENTIONS = ("本项目", "本研究", "本课题", "我们", "申请人", "课题组")
WEAK_EVIDENCE_RE = re.compile(r"预实验|初步|小样本|少量样本")
STRONG_CLAIM_RE = re.compile(r"证实|证明|充分|确证|已经表明")
CITE_MARK_RE = re.compile(r"\[\s*\d+(?:\s*[,，\-–~]\s*\d+)*\s*\]")
NUMBER_RE = re.compile(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?\s*(?:%|‰)?")
PENDING_RE = re.compile(r"【待核[^】]*】")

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
    counts.update({k: 0 for k in EXTRA_ADVICE})
    examples: dict[str, str] = {}
    flagged = []
    for s in sentences:
        hits = find_hits(s)
        if WEAK_EVIDENCE_RE.search(s) and STRONG_CLAIM_RE.search(s):
            hits.append("G2")
        if len(HEDGE_RE.findall(s)) >= 2:
            hits.append("H2")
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

    # H6：重复合规声明（文档级）
    n_comp = len(COMPLIANCE_RE.findall(text))
    counts["H6"] = 1 if n_comp >= 2 else 0
    if counts["H6"]:
        examples["H6"] = f"全文出现 {n_comp} 处合规声明"

    # G3：自我提及混乱（文档级）
    used = [m for m in SELF_MENTIONS if m in text]
    counts["G3"] = 1 if len(used) >= 4 else 0
    if counts["G3"]:
        examples["G3"] = "、".join(used)

    hedges = sum(text.count(h) for h in HEDGES)
    boosters = sum(text.count(b) for b in BOOSTERS)

    weights = {pid: w for pid, _n, w, *_ in PATTERNS}
    weights.update(EXTRA_WEIGHTS)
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
        "calibration": {
            "hedges": hedges, "boosters": boosters,
            "hedges_per_1000": round(hedges / (chars / 1000), 2),
            "boosters_per_1000": round(boosters / (chars / 1000), 2),
            "self_mentions": used,
        },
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
        "## 防御性写作",
        "",
        defensive_text(r),
        "",
        "## 措辞校准",
        "",
        calibration_text(r["calibration"]),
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


def defensive_text(r: dict) -> str:
    keys = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H9")
    n = sum(r["counts"].get(k, 0) for k in keys)
    per_k = round(n / (r["chars"] / 1000), 2) if r["chars"] else 0.0
    if n == 0:
        return "未命中防御性写作模式。"
    note = "密度偏高，读起来会显得没有把握；请按 defensive-writing.md 第三节分级处理。" if per_k > 3 else "数量不多，逐条确认是否必要。"
    hit = "、".join(f"{k}×{r['counts'][k]}" for k in keys if r["counts"].get(k))
    return f"命中 {n} 处（每千字 {per_k}）：{hit}。{note}"


def calibration_text(c: dict) -> str:
    note = "限定语与强化语大体均衡。"
    if c["boosters_per_1000"] > 3 and c["boosters"] > 2 * max(c["hedges"], 1):
        note = "强化语偏多，请逐一核对是否有足够证据支撑。"
    elif c["hedges_per_1000"] > 12:
        note = "限定语偏多，论证可能显得犹豫；有证据的地方可以直接陈述。"
    mentions = "、".join(c["self_mentions"]) or "无"
    return (f"限定语 {c['hedges']} 处（每千字 {c['hedges_per_1000']}），"
            f"强化语 {c['boosters']} 处（每千字 {c['boosters_per_1000']}）。{note}"
            f"自我提及：{mentions}。")


def fidelity(before: str, after: str) -> dict:
    def nums(t: str) -> Counter:
        t = PENDING_RE.sub("", CITE_MARK_RE.sub("", t))
        return Counter(re.sub(r"\s", "", m.group()) for m in NUMBER_RE.finditer(t))

    def cites(t: str) -> Counter:
        return Counter(re.sub(r"\s", "", m.group()).replace("，", ",") for m in CITE_MARK_RE.finditer(t))

    na, nb, ca, cb = nums(before), nums(after), cites(before), cites(after)
    return {
        "numbers_removed": sorted((na - nb).elements()),
        "numbers_added": sorted((nb - na).elements()),
        "citations_removed": sorted((ca - cb).elements()),
        "citations_added": sorted((cb - ca).elements()),
        "pending_before": len(PENDING_RE.findall(before)),
        "pending_after": len(PENDING_RE.findall(after)),
    }


def fidelity_markdown(f: dict) -> str:
    def show(items: list) -> str:
        return "、".join(items) if items else "无"
    return "\n".join([
        "## 保真核对",
        "",
        "| 项目 | 结果 |",
        "|---|---|",
        f"| 仅在修改前出现的数字 | {show(f['numbers_removed'])} |",
        f"| 仅在修改后出现的数字 | {show(f['numbers_added'])} |",
        f"| 删除的引用标记 | {show(f['citations_removed'])} |",
        f"| 新增的引用标记 | {show(f['citations_added'])} |",
        f"| 【待核】标记 | 修改前 {f['pending_before']} 处，修改后 {f['pending_after']} 处 |",
        "",
        "说明：删除整句时，数字和引用随之消失是正常的；新出现的数字和引用必须来自申请人提供的材料，请逐项确认。",
    ])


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
    raws = [read_text(f) for f in args.files]
    results = [analyze(raw, args.top) for raw in raws]
    fid = fidelity(raws[0], raws[1]) if len(raws) == 2 else None

    if args.json:
        payload = results[0] if fid is None else {"before": results[0], "after": results[1], "fidelity": fid}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif fid is None:
        print(to_markdown(results[0], args.files[0]))
    else:
        print(compare_markdown(results[0], results[1], args.files[0], args.files[1]))
        print()
        print(fidelity_markdown(fid))


if __name__ == "__main__":
    main()
