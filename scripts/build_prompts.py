#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 skills/ 里的规则组装成可直接粘贴的 Prompt 和网页写作台。

数据来源
  skills/cn-grant-writer/references/funds/*.md          各“口”的规则（含 lite 标记）
  skills/cn-grant-writer/references/disciplines/*.md    学科档案
  scripts/prompt_parts/*.md                             公共模块（清洗、红线、流程等）
  scripts/web/tasks.json、template.html                 写作台的分节任务与页面模板
  prompts/cards/NN-*.md                                 单任务卡片（手写）
生成结果
  prompts/<口>.md、prompts/<口>/<学科>.md、prompts/00-universal.md、各索引
  index.html                                            网页写作台（单文件，可用 GitHub Pages 发布）
  README 等文件中的 Prompt 表格和数量标记；templates/、docs/ 中的同步文件
用法
  python scripts/build_prompts.py           生成全部文件
  python scripts/build_prompts.py --check   只检查是否最新（CI 使用）
仅依赖 Python 3.8+ 标准库。
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WRITER = ROOT / "skills" / "cn-grant-writer"
FUNDS_DIR = WRITER / "references" / "funds"
DISC_DIR = WRITER / "references" / "disciplines"
TEMPLATES_SRC = WRITER / "assets" / "templates"
COMPLIANCE = ROOT / "skills" / "cn-grant-compliance" / "references"
HUMANIZER = ROOT / "skills" / "cn-grant-humanizer"
PARTS_DIR = ROOT / "scripts" / "prompt_parts"
WEB_DIR = ROOT / "scripts" / "web"
PROMPTS = ROOT / "prompts"
CARDS = PROMPTS / "cards"
POLICY_FILES = ["policy-2027.md", "policy-2026.md", "quota-rules.md"]
COUNT_FILES = ["README.md", "README.en.md", "docs/faq.md", "docs/quickstart.md", "docs/platforms.md"]
LITE_LIMIT = 7500

ORDER = [
    "nsfc-qn-c", "nsfc-mianshang", "nsfc-diqu", "nsfc-qn-ab", "nsfc-zhongdian",
    "nsfc-lianhe", "nsfc-xuesheng", "nssfc", "moe-hss", "provincial-nsf",
    "postdoc", "most-nkrd", "miit-jbgs", "miit-industrial-base",
]
REQUIRED = ("slug", "title", "short", "emoji", "who", "structure", "focus", "version")

# 学科：slug -> (名称, 适用范围)
NSFC = {
    "medicine-basic": ("医学：疾病机制与基础", "肿瘤、免疫、神经、代谢等机制研究（H01—H29）"),
    "medicine-clinical": ("医学：临床与人群", "临床研究、流行病学、预防、康复、检验"),
    "medicine-tcm-pharm": ("医学：中医药与药学", "中医、中药、药物学、药理学（H31—H35）"),
    "life-molecular": ("生命：分子、细胞与遗传", "微生物、生化、细胞、遗传、发育、免疫、神经"),
    "life-agri": ("生命：农林牧渔与食品", "作物、园艺、植保、畜牧、兽医、水产、林草、食品"),
    "life-eco": ("生命：生态学", "生态过程、生物多样性（C03）"),
    "chemistry": ("化学", "合成、催化、理论、测量、环境化学、化学生物学、化工"),
    "materials": ("工材：材料", "金属、无机非金属、高分子、新概念材料"),
    "engineering": ("工材：工程", "机械、矿冶、能源、电气、土木、水利、环境、海洋、交通"),
    "info-ai": ("信息：计算机与人工智能", "计算机、自动化、机器学习"),
    "info-eecs": ("信息：电子、光学与通信", "电子信息、半导体、光电子、通信"),
    "math-physics": ("数理", "数学、力学、天文、物理"),
    "earth": ("地学", "地理、地质、地化、地物、大气、海洋、环境地球"),
    "management": ("管理科学部", "管理科学与工程、工商管理、经济科学、宏观管理（G01—G04）"),
}
CROSS = {"interdisciplinary": ("交叉科学部", "真正跨两个学部的问题（T01—T05）")}
SOCIAL = {
    "ss-marxism": ("马克思主义理论、党史党建", "马克思主义理论、中共党史党建学"),
    "ss-philosophy": ("哲学、宗教学、古典学", "哲学各方向、宗教学、古典学"),
    "ss-economics": ("经济学、统计学", "理论经济学、应用经济学、统计学"),
    "ss-law-politics": ("法学、政治学、国际问题", "法学、政治学、区域国别学和国际问题研究"),
    "ss-sociology": ("社会学、人口学、民族学", "社会学、人口学、民族学"),
    "ss-history": ("历史学、考古学", "中国历史、世界历史、考古学"),
    "ss-literature": ("文学、语言学", "中国文学、外国文学、语言学"),
    "ss-media-info": ("新闻传播、信息资源管理", "新闻学与传播学、信息资源管理与文献学、科学技术与社会"),
    "ss-management": ("管理学、体育学", "管理学、体育学与健康管理（国社科口径）"),
}
TECH = {
    "tech-manufacturing": ("材料与先进制造", "材料、工艺、装备、零部件"),
    "tech-energy": ("能源与动力", "储能、发电、氢能、动力系统"),
    "tech-ict": ("信息技术、人工智能与芯片", "软件、算法、大模型、芯片、网络"),
    "tech-bio": ("生物医药与健康", "药物、器械、诊断、临床与队列"),
    "tech-agri-env": ("农业食品与资源环境", "品种、农机、食品、污染治理、资源利用"),
}
DISCIPLINES = {**NSFC, **CROSS, **SOCIAL, **TECH}
FUND_DISC = {
    "nsfc-qn-c": [*NSFC, *CROSS], "nsfc-qn-ab": [*NSFC, *CROSS],
    "nsfc-mianshang": [*NSFC], "nsfc-diqu": [*NSFC], "nsfc-zhongdian": [*NSFC],
    "nsfc-lianhe": [*NSFC], "nsfc-xuesheng": [*NSFC], "provincial-nsf": [*NSFC],
    "postdoc": [*NSFC, *SOCIAL], "nssfc": [*SOCIAL], "moe-hss": [*SOCIAL],
    "most-nkrd": [*TECH],
    "miit-jbgs": ["tech-manufacturing", "tech-energy", "tech-ict", "tech-bio"],
    "miit-industrial-base": ["tech-manufacturing", "tech-energy", "tech-ict", "tech-bio"],
}
# 档案里的硬规则来自国自然或国社科，用在这些口时只作参考
REFERENCE_ONLY = {
    "provincial-nsf": "档案第一节的代码和不受理条目来自国家自然科学基金指南，**在省市基金中只作选题边界的参考**；能否申报、是否受理，以本省通知和指南为准。",
    "postdoc": "档案第一节的代码和硬规则来自国家自然科学基金或国家社科基金，**在博士后基金中只作参考**；申报要求以中国博士后科学基金会和设站单位通知为准。",
    "moe-hss": "档案第一节的学科代码来自国家社科基金代码表，**在教育部项目中只作参考**；学科分类以教育部当年申报系统为准。",
}

LITE_RE = re.compile(r"<!-- lite:start -->(.*?)<!-- lite:end -->", re.S)
TABLE_START, TABLE_END = "<!-- PROMPT_TABLE:START -->", "<!-- PROMPT_TABLE:END -->"
NOTE = "本文件由 scripts/build_prompts.py 自动生成，请修改源文件后重新运行脚本。"

FULL_ORDER = ["role", "redlines", "intake", "year-2027", "priority", "@FUND", "@DISC", "workflow",
              "worksheet", "frameworks", "sections", "humanizer", "output", "opening"]
LITE_ORDER = ["role-lite", "redlines-lite", "humanizer-lite", "@FUNDLITE", "workflow-lite", "output-lite", "opening"]
PART_NAMES = sorted({x for x in FULL_ORDER + LITE_ORDER if not x.startswith("@")} |
                    {"router", "opening-universal", "disciplines", "discipline-ask"})


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def cell(text: str) -> str:
    return str(text).replace("|", "｜")


def demote(md: str, levels: int = 1) -> str:
    out, fenced = [], False
    for line in md.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        if not fenced and re.match(r"^#{1,5} ", line):
            line = "#" * levels + line
        out.append(line)
    return "\n".join(out)


def load_funds() -> list[tuple[dict, str]]:
    funds = []
    for slug in ORDER:
        path = FUNDS_DIR / f"{slug}.md"
        if not path.exists():
            sys.exit(f"缺少口文件：{path.relative_to(ROOT)}")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", read(path), re.S)
        if not m:
            sys.exit(f"{path.name}：缺少 front matter")
        meta = dict((k.strip(), v.strip()) for k, v in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l))
        missing = [k for k in REQUIRED if not meta.get(k)]
        if missing or meta["slug"] != slug:
            sys.exit(f"{path.name}：front matter 有误（缺少 {missing} 或 slug 与文件名不一致）")
        if not LITE_RE.search(m.group(2)):
            sys.exit(f"{path.name}：缺少 lite 区块")
        funds.append((meta, m.group(2).strip()))
    extra = sorted(p.stem for p in FUNDS_DIR.glob("*.md") if p.stem not in ORDER)
    if extra:
        sys.exit(f"这些口文件没有加入 ORDER：{extra}")
    return funds


def lite_of(body: str) -> str:
    return "\n\n".join(s.strip() for s in LITE_RE.findall(body))


def clean(body: str) -> str:
    body = re.sub(r"<!-- lite:(?:start|end) -->\n?", "", body)
    return re.sub(r"^# .*\n+", "", body, count=1).strip()


def disc_id(fund: str, disc: str) -> str:
    return f"disc:{disc}" + (f"@{fund}" if fund in REFERENCE_ONLY else "")


def make_blocks(funds: list[tuple[dict, str]]) -> dict[str, str]:
    """所有积木块：id -> 文本。Markdown 页面和网页写作台都只从这里取内容。"""
    b: dict[str, str] = {}
    for name in PART_NAMES:
        path = PARTS_DIR / f"{name}.md"
        if not path.exists():
            sys.exit(f"缺少公共模块：{path.relative_to(ROOT)}")
        b[name] = read(path).strip()
    b["generic-disc"] = b["discipline-ask"] + "\n\n" + b["disciplines"]
    for meta, body in funds:
        head = f"## 本口要点：{meta['title']}（{meta['short']}）\n\n"
        b[f"fund:{meta['slug']}"] = head + demote(clean(body))
        b[f"fundlite:{meta['slug']}"] = head + demote(lite_of(body))
        for d in FUND_DISC[meta["slug"]]:
            path = DISC_DIR / f"{d}.md"
            if not path.exists():
                sys.exit(f"缺少学科档案：{path.relative_to(ROOT)}")
            name, scope = DISCIPLINES[d]
            body_d = re.sub(r"^# .*\n+", "", read(path), count=1).strip()
            warn = REFERENCE_ONLY.get(meta["slug"], "")
            b[disc_id(meta["slug"], d)] = (
                f"## 本学科写作规则：{name}\n\n本次申请属于{name}（{scope}）。**硬规则必须遵守**；其余是经验归纳，"
                "与申请人自己的成功经验冲突时，以申请人的经验为准。写作全程对照本节，输出前逐条检查。\n\n"
                + (f"> 注意：{warn}\n\n" if warn else "") + demote(body_d))
    return b


def ids_full(fund: str, disc: str | None = None) -> list[str]:
    swap = {"@FUND": f"fund:{fund}", "@DISC": disc_id(fund, disc) if disc else "generic-disc"}
    return [swap.get(x, x) for x in FULL_ORDER]


def ids_lite(fund: str) -> list[str]:
    return [f"fundlite:{fund}" if x == "@FUNDLITE" else x for x in LITE_ORDER]


def join(blocks: dict[str, str], ids: list[str]) -> str:
    return "\n\n".join(blocks[i] for i in ids)


def universal_prompt(blocks: dict[str, str], funds: list[tuple[dict, str]]) -> str:
    rows = ["| 类别 | 简称 | 适用对象 | 正文结构 | 评审重心 |", "|---|---|---|---|---|"]
    for meta, _ in funds:
        rows.append("| " + " | ".join(cell(meta[k]) for k in ("title", "short", "who", "structure", "focus")) + " |")
    details = [f"### {m['title']}（{m['short']}）\n\n" + re.sub(r"^#{1,6} 速览\s*\n", "", lite_of(body)).strip() for m, body in funds]
    return "\n\n".join([blocks[x] for x in ("role", "redlines", "intake", "year-2027", "priority")]
                       + [blocks["router"] + "\n\n" + "\n".join(rows), "## 各类别要点\n\n" + "\n\n".join(details)]
                       + [blocks[x] for x in ("workflow", "worksheet", "frameworks", "sections", "disciplines", "humanizer", "output", "opening-universal")])


# ---------------------------------------------------------------- 页面

HOWTO = "**怎么用**：点代码块右上角的复制按钮，粘贴成对话的第一条消息。可以把你的材料直接接在后面一起发，模型会先清洗再动手。"


def disc_rows(meta: dict) -> str:
    rows = ["| 学科 | 复制 | 适用范围 |", "|---|---|---|"]
    for d in FUND_DISC[meta["slug"]]:
        name, scope = DISCIPLINES[d]
        rows.append(f"| {cell(name)} | [打开]({meta['slug']}/{d}.md) | {cell(scope)} |")
    return "\n".join(rows)


def fund_page(meta: dict, full: str, lite: str) -> str:
    src = f"skills/cn-grant-writer/references/funds/{meta['slug']}.md"
    return f"""# {meta['emoji']} {meta['title']}

- **适用对象**：{meta['who']}
- **正文结构**：{meta['structure']}
- **评审重心**：{meta['focus']}
- **规则版本**：{meta['version']}；以当年官方通告、指南和系统内提纲为准

## 先选你的学科（推荐）

学科版写入了该学科的硬规则、好题目的样子、设计要点和常见扣分点，比通用版专业。

{disc_rows(meta)}

## 通用版（约 {len(full)} 字）

学科不在上表，或拿不准时用这份。{HOWTO}

~~~~text
{full}
~~~~

<details>
<summary><b>精简版</b>（约 {len(lite)} 字，给 GPTs、扣子等有字数上限的平台）</summary>

~~~~text
{lite}
~~~~

</details>

---

{NOTE}规则源文件：[`{src}`](../{src})。返回 [Prompt 索引](README.md)。
"""


def disc_page(meta: dict, disc: str, prompt: str) -> str:
    name, scope = DISCIPLINES[disc]
    src = f"skills/cn-grant-writer/references/disciplines/{disc}.md"
    return f"""# {meta['emoji']} {meta['short']}：{name}

- **资助类别**：{meta['title']}
- **学科范围**：{scope}
- **正文结构**：{meta['structure']}
- **规则版本**：{meta['version']}

{HOWTO}

## 专业版（约 {len(prompt)} 字）

~~~~text
{prompt}
~~~~

---

{NOTE}学科规则：[`{src}`](../../{src})。返回 [{meta['short']}](../{meta['slug']}.md)、[Prompt 索引](../README.md)。
"""


def universal_page(funds, prompt: str) -> str:
    return f"""# 🧭 通用入口：不确定申请哪一类时用这个

包含全部 {len(funds)} 个口的速查。模型会先帮你判断类别和学科，再按对应提纲写。它比单个口的 Prompt 长；平台有字数限制时，改用对应口的页面（见 [Prompt 索引](README.md)）。

{HOWTO}

## 通用版（约 {len(prompt)} 字）

~~~~text
{prompt}
~~~~

---

{NOTE}
"""


def prompt_table(funds, prefix: str) -> str:
    lines = ["| 资助类别 | 打开 | 可选学科版 |", "|---|---|---|",
             f"| 🧭 不确定选哪个 | [通用入口]({prefix}00-universal.md) | — |"]
    for meta, _ in funds:
        lines.append(f"| {meta['emoji']} {cell(meta['title'])} | [{cell(meta['short'])}]({prefix}{meta['slug']}.md) | {len(FUND_DISC[meta['slug']])} 个 |")
    return "\n".join(lines)


def matrix(funds, discs: dict, prefix: str = "") -> str:
    cols = [m for m, _ in funds if any(d in FUND_DISC[m["slug"]] for d in discs)]
    lines = ["| 学科 | " + " | ".join(cell(m["short"]) for m in cols) + " |", "|---|" + ":-:|" * len(cols)]
    for d, (name, _s) in discs.items():
        lines.append(f"| {cell(name)} | " + " | ".join(
            f"[打开]({prefix}{m['slug']}/{d}.md)" if d in FUND_DISC[m["slug"]] else "—" for m in cols) + " |")
    return "\n".join(lines)


def load_cards() -> list[tuple[str, str, str]]:
    cards = []
    for path in sorted(CARDS.glob("[0-9][0-9]-*.md")):
        text = read(path)
        t, u = re.search(r"^# (.+)$", text, re.M), re.search(r"^> 适用：(.+)$", text, re.M)
        cards.append((path.name, t.group(1).strip() if t else path.stem, u.group(1).strip() if u else ""))
    return cards


def cards_table(cards, prefix: str) -> str:
    return "\n".join(["| 卡片 | 什么时候用 |", "|---|---|"] + [f"| [{cell(t)}]({prefix}{n}) | {cell(u)} |" for n, t, u in cards])


def prompts_index(funds, cards) -> str:
    return "\n\n".join([
        "# Prompt 索引",
        "点开 → 复制 → 粘贴成对话的第一条消息。想边选边填，用网页写作台：下载仓库后双击根目录的 `index.html`，或打开发布后的 GitHub Pages 地址。",
        "## 自然科学、工程、医学和管理", matrix(funds, {**NSFC, **CROSS}),
        "## 人文社科", matrix(funds, SOCIAL),
        "## 任务型项目", matrix(funds, TECH),
        "## 按口浏览", prompt_table(funds, ""),
        "## 单任务卡片", "只处理某一步或某一节时用。", cards_table(cards, "cards/"),
        "---", NOTE])


def cards_index(cards) -> str:
    return "\n\n".join(["# 单任务卡片", "每张卡片只做一件事。把【】换成你的材料，粘贴到任意大模型。完整流程见 [Prompt 索引](../README.md)。",
                        cards_table(cards, ""), "---", NOTE])


def templates_index() -> str:
    lines = ["# 申请书骨架模板", "", f"> {NOTE}源文件位于 `skills/cn-grant-writer/assets/templates/`。", "", "| 文件 | 说明 |", "|---|---|"]
    for src in sorted(TEMPLATES_SRC.glob("*.md")):
        t = re.search(r"^# (.+)$", read(src), re.M)
        lines.append(f"| [{src.name}]({src.name}) | {cell(t.group(1)) if t else ''} |")
    return "\n".join(lines + ["", "用法：复制到 Word、WPS 或 LaTeX 中，按【】提示替换内容。系统内的提纲标题和括号说明以当年最新版模板为准，不可删改。"])


# ---------------------------------------------------------------- 网页写作台

def load_patterns() -> list[dict]:
    """自检规则直接取自 ai_tells_check.py，网页和脚本保持一致。"""
    spec = importlib.util.spec_from_file_location("ai_tells_check", HUMANIZER / "scripts" / "ai_tells_check.py")
    mod = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(mod)
    return [{"id": p[0], "name": p[1], "re": p[3], "tip": p[4]} for p in mod.PATTERNS]


def web_page(blocks: dict[str, str], funds, universal: str) -> str:
    tasks = json.loads(read(WEB_DIR / "tasks.json"))
    used = {i for m, _ in funds for i in ids_full(m["slug"]) + ids_lite(m["slug"])}
    used |= {disc_id(m["slug"], d) for m, _ in funds for d in FUND_DISC[m["slug"]]}
    data = {
        "blocks": {**{k: blocks[k] for k in sorted(used)}, "universal": universal}, "full": FULL_ORDER, "lite": LITE_ORDER,
        "funds": [{"slug": m["slug"], "title": m["title"], "short": m["short"],
                   "discs": [[d, disc_id(m["slug"], d)] for d in FUND_DISC[m["slug"]]]} for m, _ in funds],
        "discs": {k: list(v) for k, v in DISCIPLINES.items()}, "tasks": tasks, "patterns": load_patterns(),
    }
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = read(WEB_DIR / "template.html")
    if "/*__DATA__*/null" not in page:
        sys.exit("scripts/web/template.html 缺少数据占位符 /*__DATA__*/null")
    return page.replace("/*__DATA__*/null", payload, 1)


# ---------------------------------------------------------------- 汇总

def counts(n_disc: int, cards) -> dict[str, int]:
    return {
        "prompts": n_disc, "cards": len(cards), "disciplines": len(DISCIPLINES), "funds": len(ORDER),
        "patterns": len(re.findall(r"^### [A-Z]\d", read(HUMANIZER / "references" / "patterns.md"), re.M)),
        "skills": sum(1 for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").exists()),
    }


def build() -> tuple[dict[Path, str], list, dict]:
    funds = load_funds()
    blocks = make_blocks(funds)
    cards = load_cards()
    out: dict[Path, str] = {}
    stats, n_disc = [], 0
    for meta, _body in funds:
        slug = meta["slug"]
        full, lite = join(blocks, ids_full(slug)), join(blocks, ids_lite(slug))
        if len(lite) > LITE_LIMIT:
            sys.exit(f"{slug}：精简版 {len(lite)} 字，超过上限 {LITE_LIMIT}")
        out[PROMPTS / f"{slug}.md"] = fund_page(meta, full, lite)
        sizes = []
        for d in FUND_DISC[slug]:
            text = join(blocks, ids_full(slug, d))
            out[PROMPTS / slug / f"{d}.md"] = disc_page(meta, d, text)
            sizes.append(len(text)); n_disc += 1
        stats.append((slug, len(full), len(lite), len(sizes), f"{min(sizes)}–{max(sizes)}"))
    uni = universal_prompt(blocks, funds)
    out[PROMPTS / "00-universal.md"] = universal_page(funds, uni)
    stats.append(("00-universal", len(uni), 0, 0, "-"))
    out[PROMPTS / "README.md"] = prompts_index(funds, cards)
    out[CARDS / "README.md"] = cards_index(cards)
    for src in sorted(TEMPLATES_SRC.glob("*.md")):
        out[ROOT / "templates" / src.name] = read(src)
    out[ROOT / "templates" / "README.md"] = templates_index()
    for name in POLICY_FILES:
        text = re.sub(r"`python scripts/", "`python skills/cn-grant-compliance/scripts/", read(COMPLIANCE / name))
        out[ROOT / "docs" / name] = f"> {NOTE}源文件：`skills/cn-grant-compliance/references/{name}`。\n\n" + text
    out[ROOT / "index.html"] = web_page(blocks, funds, uni)
    c = counts(n_disc, cards)
    for rel in COUNT_FILES:
        path = ROOT / rel
        if not path.exists():
            continue
        text = read(path)
        if TABLE_START in text and TABLE_END in text:
            table = prompt_table(funds, "prompts/")
            text = re.sub(re.escape(TABLE_START) + r".*?" + re.escape(TABLE_END), lambda _m: f"{TABLE_START}\n{table}\n{TABLE_END}", text, count=1, flags=re.S)
        def fill(m):
            if m.group(1) not in c:
                sys.exit(f"{rel}：未知的数量标记 {m.group(1)}")
            return f"<!--N:{m.group(1)}-->{c[m.group(1)]}<!--/N-->"
        out[path] = re.sub(r"<!--N:(\w+)-->.*?<!--/N-->", fill, text)
    return {p: (t if t.endswith("\n") else t + "\n") for p, t in out.items()}, stats, c


def orphans(outputs: dict[Path, str]) -> list[Path]:
    """口目录下已不再生成的旧学科页。"""
    return [p for slug in ORDER for p in (PROMPTS / slug).glob("*.md") if p not in outputs]


def main() -> None:
    ap = argparse.ArgumentParser(description="生成 Prompt、网页写作台与同步文件")
    ap.add_argument("--check", action="store_true", help="只检查，不写入")
    args = ap.parse_args()
    outputs, stats, c = build()
    stale = [p for p, t in outputs.items() if not p.exists() or read(p) != t]
    old = orphans(outputs)
    if args.check:
        if stale or old:
            print("以下文件不是最新，请运行 python scripts/build_prompts.py：")
            for p in stale + old:
                print("  -", p.relative_to(ROOT))
            sys.exit(1)
        print(f"✔ {len(outputs)} 个生成文件均为最新")
        return
    for p in stale:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(outputs[p], encoding="utf-8")
    for p in old:
        p.unlink()
    print(f"✔ 更新 {len(stale)} 个文件，删除 {len(old)} 个旧文件（共 {len(outputs)} 个生成目标）")
    print("  数量：" + "，".join(f"{k}={v}" for k, v in c.items()))
    print("  口 | 通用版 | 精简版 | 学科版数 | 学科版字数")
    for row in stats:
        print("  " + " | ".join(str(x or "-") for x in row))


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.stderr.close()
